from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_POST
from django.urls import reverse
import json
import time
from .models import Project, MarketAnalysis, Competitor, RiskAssessment, AIRecommendation
from .forms import ProjectForm

# Currency conversion rates to INR
CURRENCY_TO_INR = {
    'INR': 1.0,
    'USD': 83.50,
    'EUR': 90.80,
    'GBP': 105.50,
    'JPY': 0.56,
    'AUD': 54.80,
    'CAD': 61.80,
    'SGD': 62.50,
    'AED': 22.70,
}


def convert_to_inr(amount, currency):
    rate = CURRENCY_TO_INR.get(currency, 1.0)
    return float(amount) * rate


def dashboard(request):
    projects = Project.objects.all().order_by('-created_at')
    total_projects = projects.count()
    total_budget_inr = sum(convert_to_inr(p.budget, p.currency) for p in projects)
    risk_count = sum(1 for p in projects if hasattr(p, 'riskassessment'))
    return render(request, 'analyzer/dashboard.html', {
        'projects': projects,
        'total_projects': total_projects,
        'total_budget': total_budget_inr,
        'risk_count': risk_count,
    })


def _run_ml_predictions(project):
    from .ml.predict import predict_market_analysis, predict_competitors

    MarketAnalysis.objects.filter(project=project).delete()
    Competitor.objects.filter(project=project).delete()
    RiskAssessment.objects.filter(project=project).delete()

    market_data = predict_market_analysis(project)
    source = market_data.pop('source', 'dataset')
    MarketAnalysis.objects.create(project=project, **market_data)

    competitors_data = predict_competitors(project)
    for comp in competitors_data:
        comp.pop('source', None)
        Competitor.objects.create(project=project, **comp)

    _create_risk_assessment(project)

    return source == 'live'


def _create_risk_assessment(project):
    market_risk = _calc_market_risk(project)
    financial_risk = _calc_financial_risk(project)
    competitive_risk = _calc_competitive_risk(project)
    operational_risk = _calc_operational_risk(project)
    overall = round((market_risk + financial_risk + competitive_risk + operational_risk) / 4, 2)

    if overall < 25:
        level = 'low'
    elif overall < 50:
        level = 'medium'
    elif overall < 75:
        level = 'high'
    else:
        level = 'critical'

    recs = _generate_recommendations(project, overall, market_risk, financial_risk, competitive_risk, operational_risk)
    swot = _generate_swot(project, market_risk, financial_risk, competitive_risk, operational_risk)

    RiskAssessment.objects.update_or_create(
        project=project,
        defaults={
            'overall_score': overall,
            'market_risk': market_risk,
            'financial_risk': financial_risk,
            'competitive_risk': competitive_risk,
            'operational_risk': operational_risk,
            'risk_level': level,
            'recommendations': recs,
            'swot': swot,
        },
    )


def project_input(request, project_id=None):
    if project_id:
        explicit_project_id = project_id
    else:
        explicit_project_id = request.GET.get('project_id')
    if explicit_project_id:
        project_id = explicit_project_id
    else:
        project_id = request.session.get('current_project_id')
        if project_id and not request.POST:
            request.session.pop('current_project_id', None)
            project_id = None
    project = None

    if project_id:
        project = get_object_or_404(Project, pk=project_id)
        request.session['current_project_id'] = project.id

    if project and request.GET.get('regenerate'):
        try:
            live = _run_ml_predictions(project)
            if live:
                messages.success(request, 'Predictions regenerated with live web data!')
            else:
                messages.info(request, 'Predictions regenerated using dataset (offline mode).')
        except Exception as e:
            messages.error(request, f'Error regenerating predictions: {str(e)}')
        return redirect(f'{reverse("project_input")}?project_id={project.id}')

    if request.method == 'POST':
        if project:
            form = ProjectForm(request.POST, instance=project)
        else:
            form = ProjectForm(request.POST)

        if form.is_valid():
            project = form.save()
            request.session['current_project_id'] = project.id

            try:
                live = _run_ml_predictions(project)
                if live:
                    messages.success(request, f'"{project.name}" saved with live web data!')
                else:
                    messages.info(request, f'"{project.name}" saved using dataset (offline mode).')
            except Exception as e:
                messages.warning(request, f'Project saved but prediction failed: {str(e)}')

            return redirect(f'{reverse("project_input")}?project_id={project.id}')

    market_analysis = None
    competitors = []
    if project:
        try:
            market_analysis = project.marketanalysis
        except MarketAnalysis.DoesNotExist:
            pass
        competitors = project.competitors.all()

    return render(request, 'analyzer/project_input.html', {
        'project': project,
        'project_form': ProjectForm(instance=project) if project else ProjectForm(),
        'market_analysis': market_analysis,
        'competitors': competitors,
    })


def risk_assessment(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    request.session['current_project_id'] = project.id

    if request.GET.get('recalculate'):
        _create_risk_assessment(project)
        messages.success(request, 'Risk assessment recalculated!')

    risk = getattr(project, 'riskassessment', None)
    if not risk:
        _run_ml_predictions(project)
        return redirect('risk_assessment', project_id=project.id)

    return render(request, 'analyzer/risk_assessment.html', {
        'project': project,
        'risk': risk,
        'competitors': project.competitors.all(),
    })


def recommendations(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    request.session['current_project_id'] = project.id
    risk = getattr(project, 'riskassessment', None)
    high_priority_count = 0
    if risk and risk.recommendations:
        high_priority_count = sum(1 for r in risk.recommendations if r.get('priority') == 'High')
    return render(request, 'analyzer/recommendations.html', {
        'project': project,
        'risk': risk,
        'high_priority_count': high_priority_count,
    })


def _project_context(project):
    market_analysis = getattr(project, 'marketanalysis', None)
    competitors = project.competitors.all()
    risk = getattr(project, 'riskassessment', None)
    high_priority_count = 0
    if risk and risk.recommendations:
        high_priority_count = sum(1 for r in risk.recommendations if r.get('priority') == 'High')
    trend_items = []
    if market_analysis and market_analysis.trend_data:
        trend_items = list(market_analysis.trend_data.items())[-12:]

    trend_rows = []
    if trend_items:
        half = (len(trend_items) + 1) // 2
        left = trend_items[:half]
        right = trend_items[half:]
        for i in range(half):
            r = right[i] if i < len(right) else (None, None)
            trend_rows.append((left[i], r))

    return {
        'project': project,
        'market_analysis': market_analysis,
        'competitors': competitors,
        'risk': risk,
        'high_priority_count': high_priority_count,
        'trend_items': trend_items,
        'trend_rows': trend_rows,
    }


def project_detail(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    request.session['current_project_id'] = project.id
    return render(request, 'analyzer/project_detail.html', _project_context(project))


def project_pdf(request, project_id):
    from xhtml2pdf import pisa

    project = get_object_or_404(Project, pk=project_id)
    context = _project_context(project)

    html = render(request, 'analyzer/project_pdf.html', context).content.decode('utf-8')

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{project.name.replace(chr(32), "_")}_report.pdf"'

    status = pisa.CreatePDF(html, dest=response)
    if status.err:
        messages.error(request, 'Failed to generate the PDF report.')
        return redirect('project_detail', project_id=project.id)

    return response


@require_POST
def project_delete(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    name = project.name
    project.delete()
    messages.success(request, f'Project "{name}" deleted.')
    return redirect('dashboard')


def _calc_market_risk(project):
    try:
        ma = project.marketanalysis
        score = 0

        if ma.sam > 0 and ma.som > 0:
            som_ratio = float(ma.som) / float(ma.sam)
            if som_ratio < 0.01:
                score += 30
            elif som_ratio < 0.05:
                score += 22
            elif som_ratio < 0.1:
                score += 15
            elif som_ratio < 0.2:
                score += 8
        else:
            score += 25

        if float(ma.growth_rate) < 0:
            score += 25
        elif float(ma.growth_rate) < 3:
            score += 18
        elif float(ma.growth_rate) < 5:
            score += 12
        elif float(ma.growth_rate) > 25:
            score += 3

        if float(ma.tam) < 500_000:
            score += 20
        elif float(ma.tam) < 1_000_000:
            score += 15
        elif float(ma.tam) < 5_000_000:
            score += 10
        elif float(ma.tam) < 10_000_000:
            score += 5

        if float(ma.sam) > 0 and float(ma.tam) > 0:
            sam_ratio = float(ma.sam) / float(ma.tam)
            if sam_ratio < 0.05:
                score += 10
            elif sam_ratio > 0.5:
                score += 3

        return min(score, 100)
    except (MarketAnalysis.DoesNotExist, ZeroDivisionError):
        return 50


def _calc_financial_risk(project):
    score = 0
    if project.budget < 5000:
        score += 40
    elif project.budget < 10000:
        score += 30
    elif project.budget < 25000:
        score += 22
    elif project.budget < 50000:
        score += 15
    elif project.budget < 100000:
        score += 10
    elif project.budget < 500000:
        score += 5

    competitors = project.competitors.all()
    if competitors:
        avg_funding = sum(c.funding for c in competitors) / len(competitors)
        if avg_funding > 0:
            ratio = float(project.budget) / float(avg_funding)
            if ratio < 0.05:
                score += 30
            elif ratio < 0.1:
                score += 22
            elif ratio < 0.25:
                score += 15
            elif ratio < 0.5:
                score += 8
            elif ratio > 2:
                score += 3

        total_funding = sum(c.funding for c in competitors)
        if total_funding > 0:
            share = float(project.budget) / (float(total_funding) + float(project.budget))
            if share < 0.05:
                score += 10
    else:
        score += 10

    if float(project.budget) < 10000 and project.industry in ['ai_ml', 'healthtech', 'fintech', 'iot']:
        score += 10

    return min(score, 100)


def _calc_competitive_risk(project):
    competitors = project.competitors.all()
    if not competitors:
        return 35

    score = 0
    leader_count = competitors.filter(position='leader').count()
    challenger_count = competitors.filter(position='challenger').count()
    score += leader_count * 12
    score += challenger_count * 6

    total_market_share = sum(c.market_share for c in competitors)
    if total_market_share > 85:
        score += 25
    elif total_market_share > 70:
        score += 18
    elif total_market_share > 50:
        score += 12
    elif total_market_share > 30:
        score += 5

    if len(competitors) > 5:
        score += 8
    elif len(competitors) > 3:
        score += 4

    avg_funding = sum(c.funding for c in competitors) / len(competitors) if competitors else 0
    if avg_funding > 10_000_000:
        score += 15
    elif avg_funding > 5_000_000:
        score += 10
    elif avg_funding > 1_000_000:
        score += 5

    return min(score, 100)


def _calc_operational_risk(project):
    score = 0
    if not project.description or len(project.description) < 50:
        score += 25
    elif len(project.description) < 100:
        score += 15
    elif len(project.description) < 200:
        score += 8

    if not project.target_market:
        score += 20
    elif len(project.target_market) < 20:
        score += 10

    industry_risk = {
        'blockchain': 22, 'gaming': 18, 'iot': 16, 'space_tech': 20,
        'ai_ml': 12, 'fintech': 16, 'healthtech': 20, 'biotech': 22,
        'cybersecurity': 14, 'agritech': 10, 'insurtech': 14, 'proptech': 10,
        'legaltech': 10, 'martech': 8, 'hrtech': 8,
        'cleantech': 12, 'edtech': 8, 'saas': 6,
        'ecommerce': 8, 'other': 12,
    }
    score += industry_risk.get(project.industry, 10)

    model_risk = {
        'b2b': 5, 'b2c': 8, 'b2b2c': 7,
        'd2c': 10, 'marketplace': 12, 'two_sided': 12,
        'subscription': 4, 'freemium': 8, 'usage_based': 6,
        'api_saas': 5, 'advertising': 10, 'revenue_share': 8,
        'white_label': 5, 'franchise': 8, 'aggregator': 10,
        'on_demand': 8, 'other': 8,
    }
    score += model_risk.get(project.business_model, 8)

    competitors = project.competitors.all()
    if not competitors:
        score += 10
    elif len(competitors) == 1:
        score += 5

    return min(score, 100)


def _generate_recommendations(project, overall, m_risk, f_risk, c_risk, o_risk):
    recs = []

    if m_risk > 60:
        recs.append({
            'category': 'Market',
            'priority': 'High',
            'title': 'Validate Market Demand Urgently',
            'description': 'Conduct comprehensive market research with at least 100+ customer interviews. Validate product-market fit through MVP testing before committing significant resources. Survey target demographics to confirm willingness to pay.',
        })
    if m_risk > 40:
        recs.append({
            'category': 'Market',
            'priority': 'High',
            'title': 'Refine Market Sizing Strategy',
            'description': 'Your SOM/SAM ratio suggests limited market capture potential. Re-evaluate your go-to-market strategy and consider focusing on underserved sub-segments where competition is lighter.',
        })
    if m_risk > 25:
        recs.append({
            'category': 'Market',
            'priority': 'Medium',
            'title': 'Focus on Niche Segments',
            'description': 'Consider narrowing your target market to a specific niche where you can build defensibility. Identify 2-3 high-value customer personas and tailor your product features to their specific pain points.',
        })
    if m_risk > 15:
        recs.append({
            'category': 'Market',
            'priority': 'Low',
            'title': 'Monitor Market Growth Trends',
            'description': 'Set up quarterly market research reviews to track industry growth rates, emerging trends, and shifts in customer behavior. Subscribe to industry reports from Gartner, McKinsey, or CB Insights.',
        })

    if f_risk > 60:
        recs.append({
            'category': 'Financial',
            'priority': 'High',
            'title': 'Secure Additional Funding Immediately',
            'description': 'Your budget is critically low compared to competitors. Explore seed funding options, angel investors, government grants, or accelerator programs. Prepare a compelling pitch deck with financial projections.',
        })
    if f_risk > 40:
        recs.append({
            'category': 'Financial',
            'priority': 'High',
            'title': 'Develop Conservative Financial Model',
            'description': 'Create a detailed 3-year financial model with best-case, base-case, and worst-case scenarios. Include monthly burn rate projections, runway calculations, and break-even analysis.',
        })
    if f_risk > 25:
        recs.append({
            'category': 'Financial',
            'priority': 'Medium',
            'title': 'Optimize Burn Rate',
            'description': 'Focus on lean operations and prioritize high-impact spending to extend runway. Implement OKR-based budgeting, negotiate vendor contracts, and consider remote-first operations to reduce overhead.',
        })
    if f_risk > 15:
        recs.append({
            'category': 'Financial',
            'priority': 'Low',
            'title': 'Explore Revenue Diversification',
            'description': 'Identify 2-3 potential revenue streams beyond your primary model. Consider partnerships, licensing, consulting services, or premium tiers to create multiple income sources.',
        })

    if c_risk > 60:
        recs.append({
            'category': 'Competitive',
            'priority': 'High',
            'title': 'Develop Strong Differentiation Strategy',
            'description': 'Multiple strong competitors detected. Conduct a thorough SWOT analysis against each major competitor. Identify your unique value proposition and build product features that create switching costs.',
        })
    if c_risk > 40:
        recs.append({
            'category': 'Competitive',
            'priority': 'High',
            'title': 'Build Competitive Moats',
            'description': 'Focus on building sustainable competitive advantages through network effects, proprietary data, exclusive partnerships, or deep domain expertise that competitors cannot easily replicate.',
        })
    if c_risk > 25:
        recs.append({
            'category': 'Competitive',
            'priority': 'Medium',
            'title': 'Monitor Competitor Moves',
            'description': 'Set up automated competitor monitoring using tools like Crayon or Klue. Track their product launches, pricing changes, hiring patterns, and funding rounds. Create a monthly competitive intelligence report.',
        })
    if c_risk > 15:
        recs.append({
            'category': 'Competitive',
            'priority': 'Low',
            'title': 'Explore Strategic Partnerships',
            'description': 'Identify potential complementary businesses for partnerships or integrations. Consider co-marketing arrangements, technology partnerships, or distribution agreements to expand your reach.',
        })

    if o_risk > 60:
        recs.append({
            'category': 'Operational',
            'priority': 'High',
            'title': 'Create Comprehensive Business Plan',
            'description': 'Develop a detailed business plan with clear milestones, KPIs, and operational roadmap. Include hiring plans, technology stack decisions, and go-to-market timeline with specific deliverables.',
        })
    if o_risk > 40:
        recs.append({
            'category': 'Operational',
            'priority': 'High',
            'title': 'Strengthen Team and Processes',
            'description': 'Assess critical skill gaps in your team. Prioritize hiring for key technical and business roles. Implement agile development processes, CI/CD pipelines, and regular retrospectives.',
        })
    if o_risk > 25:
        recs.append({
            'category': 'Operational',
            'priority': 'Medium',
            'title': 'Define Clear Milestones',
            'description': 'Break down your roadmap into 90-day sprints with specific, measurable milestones. Set up weekly progress reviews and establish clear accountability for each deliverable.',
        })
    if o_risk > 15:
        recs.append({
            'category': 'Operational',
            'priority': 'Low',
            'title': 'Implement Quality Assurance',
            'description': 'Establish quality metrics and monitoring from day one. Implement automated testing, user feedback loops, and continuous improvement processes to maintain product quality.',
        })

    if overall > 60:
        recs.append({
            'category': 'General',
            'priority': 'High',
            'title': 'Conduct Full Risk Mitigation Review',
            'description': 'Your overall risk score is elevated. Schedule a comprehensive review session with advisors or mentors. Create a risk mitigation plan addressing each high-risk area with specific action items.',
        })
    elif overall > 40:
        recs.append({
            'category': 'General',
            'priority': 'Medium',
            'title': 'Establish Advisory Board',
            'description': 'Form an advisory board with 3-5 industry experts who can provide guidance on market strategy, fundraising, and operational scaling. Meet monthly to review progress and address challenges.',
        })
    elif overall < 25:
        recs.append({
            'category': 'General',
            'priority': 'Low',
            'title': 'Strong Foundation - Focus on Execution',
            'description': 'Your project shows healthy fundamentals across all dimensions. Focus on flawless execution, maintaining momentum, and scaling strategies. Consider exploring adjacent markets.',
        })

    if project.industry == 'ai_ml':
        recs.append({
            'category': 'Technology',
            'priority': 'Medium' if o_risk > 30 else 'Low',
            'title': 'AI/ML Specific: Data Strategy',
            'description': 'Develop a robust data collection and management strategy. Ensure compliance with AI regulations, implement model monitoring, and plan for continuous training infrastructure.',
        })
    elif project.industry == 'fintech':
        recs.append({
            'category': 'Compliance',
            'priority': 'High',
            'title': 'FinTech Specific: Regulatory Compliance',
            'description': 'Engage legal counsel early to navigate financial regulations. Plan for PCI DSS compliance, AML/KYC requirements, and state-by-state licensing needs.',
        })
    elif project.industry == 'healthtech':
        recs.append({
            'category': 'Compliance',
            'priority': 'High',
            'title': 'HealthTech Specific: HIPAA Compliance',
            'description': 'Ensure HIPAA compliance from architecture design stage. Implement end-to-end encryption, access controls, and audit logging. Plan for FDA approval if applicable.',
        })

    if not recs:
        recs.append({
            'category': 'General',
            'priority': 'Medium',
            'title': 'Complete Your Profile for Better Insights',
            'description': 'Add more details including a comprehensive project description for more accurate risk assessment and personalized recommendations.',
        })

    return recs


def _generate_swot(project, m_risk, f_risk, c_risk, o_risk):
    strengths = []
    weaknesses = []
    opportunities = []
    threats = []

    industry_labels = dict(Project.INDUSTRY_CHOICES)
    model_labels = dict(Project.BUSINESS_MODEL_CHOICES)
    industry = industry_labels.get(project.industry, project.industry)
    business_model = model_labels.get(project.business_model, project.business_model)
    symbol = project.get_currency_symbol()

    # ---- Strengths (internal, positive) ----
    if float(project.budget) >= 500000:
        strengths.append({
            'title': 'Strong Financial Backing',
            'detail': f'Budget of {symbol}{project.budget:,.2f} provides a solid runway to execute the business plan and outlast early-stage competition.',
        })
    if float(project.budget) >= 100000:
        strengths.append({
            'title': 'Adequate Capital for MVP',
            'detail': f'With {symbol}{project.budget:,.2f}, the project can fund an MVP build and early go-to-market activities without immediate capital pressure.',
        })

    if m_risk <= 25:
        strengths.append({
            'title': 'Favorable Market Conditions',
            'detail': 'Market sizing and growth indicators point to a healthy demand environment with a realistic path to capture share.',
        })

    if c_risk <= 25:
        strengths.append({
            'title': 'Limited Competitive Pressure',
            'detail': 'Competitive landscape is relatively open with few well-funded players, giving room to establish a differentiated position.',
        })

    if o_risk <= 25:
        strengths.append({
            'title': 'Strong Operational Foundations',
            'detail': 'Project scope and description are well defined, reducing execution ambiguity and improving investor confidence.',
        })

    if project.industry in ['saas', 'subscription', 'usage_based', 'api_saas'] or project.business_model in ['subscription', 'usage_based', 'api_saas']:
        strengths.append({
            'title': 'Scalable Business Model',
            'detail': f'The {business_model} model offers recurring or usage-based revenue, which scales efficiently and is attractive to investors.',
        })

    # ---- Weaknesses (internal, negative) ----
    if float(project.budget) < 25000:
        weaknesses.append({
            'title': 'Limited Budget',
            'detail': f'A budget of only {symbol}{project.budget:,.2f} may constrain hiring, marketing, and product development pace versus better-funded rivals.',
        })
    if float(project.budget) < 10000:
        weaknesses.append({
            'title': 'Funding Gap vs Competitors',
            'detail': 'Budget is well below typical seed-stage requirements for this space, limiting the ability to respond quickly to market moves.',
        })

    if o_risk > 50:
        weaknesses.append({
            'title': 'Execution Complexity',
            'detail': 'High operational risk indicates gaps in planning, team, or process readiness that could delay milestone delivery.',
        })

    if project.description and len(project.description) < 100:
        weaknesses.append({
            'title': 'Thin Project Definition',
            'detail': 'The project description is brief; a stronger articulation of problem, solution, and roadmap would improve stakeholder clarity.',
        })

    if not project.target_market or len(project.target_market) < 20:
        weaknesses.append({
            'title': 'Undefined Target Market',
            'detail': 'Target market is not clearly specified, which can lead to scattered go-to-market efforts and slower traction.',
        })

    try:
        ma = project.marketanalysis
        if float(ma.growth_rate) <= 3:
            weaknesses.append({
                'title': 'Low Market Growth',
                'detail': 'The addressable market is growing slowly, making revenue scaling harder and requiring share gains from incumbents.',
            })
        if ma.sam > 0 and ma.som > 0 and (float(ma.som) / float(ma.sam)) < 0.05:
            weaknesses.append({
                'title': 'Low Capture Potential',
                'detail': 'Projected obtainable market is a small fraction of the serviceable market, signalling weak go-to-market reach.',
            })
    except (MarketAnalysis.DoesNotExist, ZeroDivisionError, AttributeError):
        weaknesses.append({
            'title': 'Missing Market Data',
            'detail': 'No market analysis is available yet; without validated TAM/SAM/SOM the plan remains unproven.',
        })

    # ---- Opportunities (external, positive) ----
    try:
        ma = project.marketanalysis
        if float(ma.growth_rate) >= 15:
            opportunities.append({
                'title': 'High-Growth Market',
                'detail': f'With annual growth of {ma.growth_rate}%, the market is expanding fast; early positioning now can capture outsized share.',
            })
        if float(ma.growth_rate) >= 5:
            opportunities.append({
                'title': 'Growth Momentum to Leverage',
                'detail': 'Healthy market growth provides a tailwind for customer acquisition and revenue scaling in the near term.',
            })
        if ma.sam > 0 and ma.tam > 0 and (float(ma.sam) / float(ma.tam)) < 0.5:
            opportunities.append({
                'title': 'Expandable Serviceable Market',
                'detail': 'The serviceable market covers only part of the total market, leaving room to expand product scope and geography over time.',
            })
    except (MarketAnalysis.DoesNotExist, ZeroDivisionError, AttributeError):
        pass

    if c_risk > 25:
        opportunities.append({
            'title': 'Niche Gap in the Market',
            'detail': 'Competition exists but concentrated players often leave underserved sub-segments; targeting a niche can build defensible share.',
        })

    if project.industry in ['ai_ml', 'cleantech', 'space_tech', 'biotech']:
        opportunities.append({
            'title': 'Sector Tailwinds',
            'detail': f'The {industry} sector is attracting strong investor and customer interest, easing fundraising and early adoption.',
        })

    if len(project.competitors.all()) <= 3:
        opportunities.append({
            'title': 'Consolidation Opportunity',
            'detail': 'A fragmented competitive field means no dominant player; aggressive positioning can establish category leadership early.',
        })

    # ---- Threats (external, negative) ----
    competitors = project.competitors.all()
    if competitors:
        leader_count = competitors.filter(position='leader').count()
        total_share = sum(c.market_share for c in competitors)
        if leader_count >= 1:
            threats.append({
                'title': 'Entrenched Market Leaders',
                'detail': 'Established leaders hold strong positions with brand equity and resources; displacing them requires a clear differentiator.',
            })
        if total_share > 70:
            threats.append({
                'title': 'Highly Concentrated Market',
                'detail': f'Top competitors control {total_share:.0f}% of the market, leaving limited room for new entrants without displacement.',
            })
        avg_funding = sum(c.funding for c in competitors) / len(competitors)
        if avg_funding > 1000000:
            threats.append({
                'title': 'Well-Funded Rivals',
                'detail': 'Competitors are backed by significant capital, which can fund aggressive marketing and pricing that is hard to match.',
            })
    else:
        threats.append({
            'title': 'Unknown Competitive Landscape',
            'detail': 'No competitor data is tracked yet; new well-funded entrants could appear with little warning.',
        })

    if project.industry in ['fintech', 'healthtech', 'biotech', 'space_tech']:
        threats.append({
            'title': 'Regulatory & Compliance Burden',
            'detail': f'The {industry} sector faces heavy regulatory oversight; compliance costs and approval delays are material risks.',
        })

    if project.industry in ['blockchain', 'gaming', 'iot']:
        threats.append({
            'title': 'Industry Volatility',
            'detail': 'The sector experiences rapid shifts in technology and consumer sentiment, requiring constant adaptation.',
        })

    if not strengths:
        strengths.append({
            'title': 'Early-Stage Flexibility',
            'detail': 'As a new venture the project can pivot quickly, iterate on product-market fit, and adopt best practices without legacy constraints.',
        })
    if not opportunities:
        opportunities.append({
            'title': 'First-Mover Advantage',
            'detail': 'Early entry into the target space creates a window to define standards, build brand, and lock in initial customers.',
        })

    return {
        'strengths': strengths,
        'weaknesses': weaknesses,
        'opportunities': opportunities,
        'threats': threats,
    }


def ai_analysis(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    request.session['current_project_id'] = project.id

    risk = getattr(project, 'riskassessment', None)
    if not risk:
        _run_ml_predictions(project)
        return redirect('ai_analysis', project_id=project.id)

    ai_rec = None
    existing_recs = project.ai_recommendations.filter(status__in=['generated', 'reviewed'])
    if existing_recs.exists():
        ai_rec = existing_recs.first()

    return render(request, 'analyzer/ai_analysis.html', {
        'project': project,
        'risk': risk,
        'ai_rec': ai_rec,
        'competitors': project.competitors.all(),
    })


def run_ai_analysis(request, project_id):
    if request.method != 'POST':
        return redirect('ai_analysis', project_id=project_id)

    project = get_object_or_404(Project, pk=project_id)
    risk = getattr(project, 'riskassessment', None)
    if not risk:
        messages.warning(request, 'Complete risk assessment first.')
        return redirect('risk_assessment', project_id=project.id)

    start_time = time.time()

    try:
        from .ai.agent_workflow import run_agent_analysis
        result = run_agent_analysis(project.id)
    except Exception as e:
        messages.error(request, f'AI analysis failed: {str(e)}')
        return redirect('ai_analysis', project_id=project.id)

    processing_time = int((time.time() - start_time) * 1000)

    source = result.get('strategic_recommendations', {}).get('source', 'rule_based')
    provider = result.get('strategic_recommendations', {}).get('provider', 'Rule-Based')

    synthesis = result.get('synthesis', {})
    exec_summary = synthesis.get('overall_assessment', '')

    ai_rec = AIRecommendation.objects.create(
        project=project,
        source=source,
        provider=provider,
        strategic_recommendations=result.get('strategic_recommendations', {}),
        mitigation_plan=result.get('mitigation_plan', {}),
        synthesis=synthesis,
        risk_analysis=result.get('risk_summary', {}),
        executive_summary=exec_summary,
        confidence_level=synthesis.get('confidence_level', 'medium'),
        processing_time_ms=processing_time,
    )

    messages.success(request, f'AI analysis completed using {provider} in {processing_time}ms')
    return redirect('ai_analysis', project_id=project.id)


def api_ai_analysis(request, project_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)

    project = get_object_or_404(Project, pk=project_id)
    risk = getattr(project, 'riskassessment', None)
    if not risk:
        return JsonResponse({'error': 'Risk assessment required first'}, status=400)

    start_time = time.time()

    try:
        from .ai.agent_workflow import run_agent_analysis
        result = run_agent_analysis(project.id)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

    processing_time = int((time.time() - start_time) * 1000)

    synthesis = result.get('synthesis', {})

    ai_rec = AIRecommendation.objects.create(
        project=project,
        source=result.get('strategic_recommendations', {}).get('source', 'rule_based'),
        provider=result.get('strategic_recommendations', {}).get('provider', 'Rule-Based'),
        strategic_recommendations=result.get('strategic_recommendations', {}),
        mitigation_plan=result.get('mitigation_plan', {}),
        synthesis=synthesis,
        risk_analysis=result.get('risk_summary', {}),
        executive_summary=synthesis.get('overall_assessment', ''),
        confidence_level=synthesis.get('confidence_level', 'medium'),
        processing_time_ms=processing_time,
    )

    return JsonResponse({
        'id': ai_rec.id,
        'source': ai_rec.source,
        'provider': ai_rec.provider,
        'processing_time_ms': processing_time,
        'synthesis': synthesis,
        'strategic_recommendations': result.get('strategic_recommendations', {}).get('recommendations', []),
        'mitigation_plan': result.get('mitigation_plan', {}),
    })
