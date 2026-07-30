import random
from decimal import Decimal
from django.core.management.base import BaseCommand
from analyzer.models import Project, MarketAnalysis, Competitor, RiskAssessment


DEMO_PROJECTS = [
    # === LOW RISK ===
    {
        'name': 'CloudDeploy',
        'industry': 'saas',
        'business_model': 'subscription',
        'currency': 'INR',
        'target_market': 'Small to mid-size software development teams managing cloud infrastructure across AWS, Azure, and GCP',
        'budget': 800000,
        'description': 'CloudDeploy is a developer-friendly platform that simplifies cloud infrastructure management and deployment workflows. The platform provides one-click deployments, auto-scaling, cost optimization, and monitoring dashboards across AWS, Azure, and GCP. Features include CI/CD pipeline integration, environment management, and infrastructure-as-code templates. Our pay-per-use pricing model and developer-first approach differentiate us from enterprise-focused competitors. We have strong recurring revenue with 92% gross margins and a rapidly growing customer base of over 500 teams.',
    },
    {
        'name': 'SkillBridge',
        'industry': 'edtech',
        'business_model': 'subscription',
        'currency': 'INR',
        'target_market': 'Working professionals and corporate clients looking to upskill in technology and business domains through structured programs with mentorship and certification',
        'budget': 2000000,
        'description': 'SkillBridge is an online learning platform that connects industry experts with professionals seeking career advancement. The platform offers live workshops, mentorship programs, and project-based courses in data science, product management, and digital marketing. Our unique matching algorithm pairs learners with mentors based on career goals and industry background. Companies use SkillBridge for employee development programs with built-in progress tracking and ROI analytics. We have 200+ enterprise clients and a 94% course completion rate with strong recurring revenue from corporate subscriptions.',
    },
    # === MEDIUM RISK ===
    {
        'name': 'NeuralAssist Pro',
        'industry': 'ai_ml',
        'business_model': 'b2b',
        'currency': 'INR',
        'target_market': 'Enterprise companies seeking AI-powered document processing and workflow automation solutions',
        'budget': 150000,
        'description': 'NeuralAssist Pro is an enterprise AI platform that leverages advanced natural language processing and computer vision to automate document-heavy business processes. Our solution reduces manual data entry by 95% and processing time by 80%. The platform integrates with existing ERP and CRM systems, offering custom model training for industry-specific documents. We serve legal firms, insurance companies, and financial institutions looking to digitize their document workflows.',
    },
    {
        'name': 'PayVault',
        'industry': 'fintech',
        'business_model': 'b2c',
        'currency': 'INR',
        'target_market': 'Young professionals aged 25-40 seeking smart savings and micro-investment tools',
        'budget': 200000,
        'description': 'PayVault is a personal finance app that combines automated savings with micro-investing capabilities. Users set savings goals and our AI rounds up transactions to invest the spare change in diversified portfolios. Features include budget tracking, bill splitting, cashback rewards, and financial literacy content. The app uses bank-level encryption and is insured up to ₹2,00,00,000. We target millennials and Gen Z users who want to build wealth without complex financial knowledge.',
    },
    {
        'name': 'GreenLoop',
        'industry': 'cleantech',
        'business_model': 'b2b',
        'currency': 'INR',
        'target_market': 'Manufacturing companies and municipalities seeking waste reduction and sustainability solutions',
        'budget': 250000,
        'description': 'GreenLoop provides AI-powered waste management and circular economy solutions for industrial clients. Our IoT sensors monitor waste streams in real-time, while machine learning algorithms optimize sorting, recycling, and disposal processes. The platform helps clients reduce waste costs by 35% and increase recycling rates by 50%. We offer SaaS subscriptions with hardware leasing for sensor deployment. Government regulations and corporate sustainability goals drive demand for our solutions.',
    },
    {
        'name': 'MediTrack360',
        'industry': 'healthtech',
        'business_model': 'b2b2c',
        'currency': 'INR',
        'target_market': 'Hospitals, clinics, and healthcare providers managing patient data and treatment plans',
        'budget': 300000,
        'description': 'MediTrack360 is a comprehensive healthcare management platform that connects patients, providers, and insurers in a unified ecosystem. The platform offers electronic health records, telemedicine scheduling, prescription management, and AI-powered diagnostic assistance. It supports HL7 FHIR interoperability standards and integrates with major EHR systems. Our solution reduces administrative overhead by 40% and improves patient outcomes through predictive analytics and personalized care plans.',
    },
    # === HIGH RISK ===
    {
        'name': 'CryptoVault',
        'industry': 'blockchain',
        'business_model': 'b2c',
        'currency': 'INR',
        'target_market': 'Crypto',
        'budget': 3000,
        'description': '',
    },
    {
        'name': 'ShopSphere',
        'industry': 'ecommerce',
        'business_model': 'd2c',
        'currency': 'INR',
        'target_market': 'Shoppers',
        'budget': 5000,
        'description': 'A D2C marketplace.',
    },
]


class Command(BaseCommand):
    help = 'Load demo data with projects, market analysis, competitors, and risk assessments'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear', action='store_true',
            help='Clear existing data before loading demo data',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing data...')
            RiskAssessment.objects.all().delete()
            Competitor.objects.all().delete()
            MarketAnalysis.objects.all().delete()
            Project.objects.all().delete()
            self.stdout.write(self.style.WARNING('All existing data cleared.'))

        self.stdout.write('Loading demo data...\n')

        created_projects = 0
        for data in DEMO_PROJECTS:
            project = Project.objects.create(**data)
            created_projects += 1
            self.stdout.write(f'  Created project: {project.name}')

            self._run_ml_predictions(project)
            self._run_risk_assessment(project)

        self.stdout.write(self.style.SUCCESS(
            f'\nDone! Created {created_projects} demo projects with full analysis.'
        ))

    def _run_ml_predictions(self, project):
        from analyzer.ml.predict import predict_market_analysis, predict_competitors

        try:
            market_data = predict_market_analysis(project)
            market_data.pop('source', None)
            MarketAnalysis.objects.create(project=project, **market_data)
            self.stdout.write(f'    -> Market analysis created')

            competitors_data = predict_competitors(project)
            for comp in competitors_data:
                comp.pop('source', None)
                Competitor.objects.create(project=project, **comp)
            self.stdout.write(f'    -> {len(competitors_data)} competitors created')
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'    -> ML prediction failed: {e}'))
            self._create_fallback_market(project)
            self._create_fallback_competitors(project)

    def _run_risk_assessment(self, project):
        try:
            ma = project.marketanalysis
            competitors = project.competitors.all()

            market_risk = self._calc_market_risk(ma)
            financial_risk = self._calc_financial_risk(project, competitors)
            competitive_risk = self._calc_competitive_risk(competitors)
            operational_risk = self._calc_operational_risk(project, competitors)

            overall = round((market_risk + financial_risk + competitive_risk + operational_risk) / 4, 2)

            if overall < 25:
                level = 'low'
            elif overall < 50:
                level = 'medium'
            elif overall < 75:
                level = 'high'
            else:
                level = 'critical'

            recs = self._generate_recommendations(project, overall, market_risk, financial_risk, competitive_risk, operational_risk)

            RiskAssessment.objects.create(
                project=project,
                overall_score=overall,
                market_risk=market_risk,
                financial_risk=financial_risk,
                competitive_risk=competitive_risk,
                operational_risk=operational_risk,
                risk_level=level,
                recommendations=recs,
            )
            self.stdout.write(f'    -> Risk assessment created (score: {overall}, level: {level})')
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'    -> Risk assessment failed: {e}'))

    def _calc_market_risk(self, ma):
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

    def _calc_financial_risk(self, project, competitors):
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

    def _calc_competitive_risk(self, competitors):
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

    def _calc_operational_risk(self, project, competitors):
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
            'blockchain': 22, 'gaming': 18, 'iot': 16,
            'ai_ml': 12, 'fintech': 16, 'healthtech': 20,
            'cleantech': 12, 'edtech': 8, 'saas': 6,
            'ecommerce': 8, 'other': 12,
        }
        score += industry_risk.get(project.industry, 10)

        model_risk = {
            'b2b': 5, 'b2c': 8, 'b2b2c': 7,
            'd2c': 10, 'marketplace': 12, 'subscription': 4,
            'freemium': 8, 'advertising': 10, 'other': 8,
        }
        score += model_risk.get(project.business_model, 8)

        if not competitors:
            score += 10
        elif len(competitors) == 1:
            score += 5

        return min(score, 100)

    def _generate_recommendations(self, project, overall, m_risk, f_risk, c_risk, o_risk):
        recs = []

        if m_risk > 60:
            recs.append({'category': 'Market', 'priority': 'High', 'title': 'Validate Market Demand Urgently', 'description': 'Conduct comprehensive market research with at least 100+ customer interviews. Validate product-market fit through MVP testing before committing significant resources.'})
        if m_risk > 40:
            recs.append({'category': 'Market', 'priority': 'High', 'title': 'Refine Market Sizing Strategy', 'description': 'Your SOM/SAM ratio suggests limited market capture potential. Re-evaluate your go-to-market strategy and consider focusing on underserved sub-segments.'})
        if m_risk > 25:
            recs.append({'category': 'Market', 'priority': 'Medium', 'title': 'Focus on Niche Segments', 'description': 'Consider narrowing your target market to a specific niche where you can build defensibility. Identify 2-3 high-value customer personas.'})
        if m_risk > 15:
            recs.append({'category': 'Market', 'priority': 'Low', 'title': 'Monitor Market Growth Trends', 'description': 'Set up quarterly market research reviews to track industry growth rates, emerging trends, and shifts in customer behavior.'})

        if f_risk > 60:
            recs.append({'category': 'Financial', 'priority': 'High', 'title': 'Secure Additional Funding Immediately', 'description': 'Your budget is critically low compared to competitors. Explore seed funding options, angel investors, government grants, or accelerator programs.'})
        if f_risk > 40:
            recs.append({'category': 'Financial', 'priority': 'High', 'title': 'Develop Conservative Financial Model', 'description': 'Create a detailed 3-year financial model with best-case, base-case, and worst-case scenarios.'})
        if f_risk > 25:
            recs.append({'category': 'Financial', 'priority': 'Medium', 'title': 'Optimize Burn Rate', 'description': 'Focus on lean operations and prioritize high-impact spending to extend runway.'})
        if f_risk > 15:
            recs.append({'category': 'Financial', 'priority': 'Low', 'title': 'Explore Revenue Diversification', 'description': 'Identify 2-3 potential revenue streams beyond your primary model.'})

        if c_risk > 60:
            recs.append({'category': 'Competitive', 'priority': 'High', 'title': 'Develop Strong Differentiation Strategy', 'description': 'Multiple strong competitors detected. Conduct a thorough SWOT analysis against each major competitor.'})
        if c_risk > 40:
            recs.append({'category': 'Competitive', 'priority': 'High', 'title': 'Build Competitive Moats', 'description': 'Focus on building sustainable competitive advantages through network effects, proprietary data, or exclusive partnerships.'})
        if c_risk > 25:
            recs.append({'category': 'Competitive', 'priority': 'Medium', 'title': 'Monitor Competitor Moves', 'description': 'Set up automated competitor monitoring. Track their product launches, pricing changes, and funding rounds.'})
        if c_risk > 15:
            recs.append({'category': 'Competitive', 'priority': 'Low', 'title': 'Explore Strategic Partnerships', 'description': 'Identify potential complementary businesses for partnerships or integrations.'})

        if o_risk > 60:
            recs.append({'category': 'Operational', 'priority': 'High', 'title': 'Create Comprehensive Business Plan', 'description': 'Develop a detailed business plan with clear milestones, KPIs, and operational roadmap.'})
        if o_risk > 40:
            recs.append({'category': 'Operational', 'priority': 'High', 'title': 'Strengthen Team and Processes', 'description': 'Assess critical skill gaps in your team. Prioritize hiring for key technical and business roles.'})
        if o_risk > 25:
            recs.append({'category': 'Operational', 'priority': 'Medium', 'title': 'Define Clear Milestones', 'description': 'Break down your roadmap into 90-day sprints with specific, measurable milestones.'})
        if o_risk > 15:
            recs.append({'category': 'Operational', 'priority': 'Low', 'title': 'Implement Quality Assurance', 'description': 'Establish quality metrics and monitoring from day one.'})

        if overall > 60:
            recs.append({'category': 'General', 'priority': 'High', 'title': 'Conduct Full Risk Mitigation Review', 'description': 'Your overall risk score is elevated. Schedule a comprehensive review session with advisors or mentors.'})
        elif overall > 40:
            recs.append({'category': 'General', 'priority': 'Medium', 'title': 'Establish Advisory Board', 'description': 'Form an advisory board with 3-5 industry experts who can provide guidance.'})
        elif overall < 25:
            recs.append({'category': 'General', 'priority': 'Low', 'title': 'Strong Foundation - Focus on Execution', 'description': 'Your project shows healthy fundamentals across all dimensions. Focus on flawless execution.'})

        industry_recs = {
            'ai_ml': {'category': 'Technology', 'priority': 'Medium', 'title': 'AI/ML Specific: Data Strategy', 'description': 'Develop a robust data collection and management strategy. Ensure compliance with AI regulations.'},
            'fintech': {'category': 'Compliance', 'priority': 'High', 'title': 'FinTech Specific: Regulatory Compliance', 'description': 'Engage legal counsel early to navigate financial regulations. Plan for PCI DSS compliance.'},
            'healthtech': {'category': 'Compliance', 'priority': 'High', 'title': 'HealthTech Specific: HIPAA Compliance', 'description': 'Ensure HIPAA compliance from architecture design stage. Implement end-to-end encryption.'},
        }
        if project.industry in industry_recs:
            recs.append(industry_recs[project.industry])

        if not recs:
            recs.append({'category': 'General', 'priority': 'Medium', 'title': 'Complete Your Profile for Better Insights', 'description': 'Add more details for more accurate risk assessment.'})

        return recs

    def _create_fallback_market(self, project):
        budget = float(project.budget)
        industry_mult = {
            'ai_ml': 500, 'fintech': 800, 'healthtech': 400,
            'edtech': 150, 'ecommerce': 300, 'saas': 250,
            'iot': 350, 'blockchain': 120, 'cleantech': 400,
            'gaming': 200, 'other': 150,
        }
        mult = industry_mult.get(project.industry, 200)
        tam = budget * mult * random.uniform(0.8, 1.5)
        sam = tam * random.uniform(0.05, 0.20)
        som = sam * random.uniform(0.02, 0.15)
        growth = random.uniform(5, 25)

        from analyzer.ml.predict import _generate_trend
        trend = _generate_trend(sam, growth)

        MarketAnalysis.objects.create(
            project=project,
            tam=Decimal(str(round(tam, 2))),
            sam=Decimal(str(round(sam, 2))),
            som=Decimal(str(round(som, 2))),
            growth_rate=Decimal(str(round(growth, 2))),
            trend_data=trend,
        )
        self.stdout.write(f'    -> Fallback market analysis created')

    def _create_fallback_competitors(self, project):
        from analyzer.ml.predict import COMPETITOR_NAMES, STRENGTH_TEMPLATES, WEAKNESS_TEMPLATES, _build_competitor_list

        n = random.randint(3, 6)
        competitors = _build_competitor_list(
            project.industry, n, random.uniform(1_000_000, 10_000_000),
            random.randint(0, 1), random.randint(0, 2)
        )
        for comp in competitors:
            Competitor.objects.create(project=project, **comp)
        self.stdout.write(f'    -> {len(competitors)} fallback competitors created')
