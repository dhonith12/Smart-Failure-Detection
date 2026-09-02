import json
import logging
from typing import List, Dict, Any

from .llm_client import get_llm_client, is_llm_available

logger = logging.getLogger(__name__)

INDUSTRY_LABELS = {
    'ai_ml': 'AI & Machine Learning', 'fintech': 'FinTech', 'healthtech': 'HealthTech',
    'biotech': 'BioTech', 'edtech': 'EdTech', 'cybersecurity': 'Cybersecurity',
    'space_tech': 'Space Tech', 'agritech': 'AgriTech', 'insurtech': 'InsurTech',
    'proptech': 'PropTech', 'legaltech': 'LegalTech', 'martech': 'MarTech',
    'hrtech': 'HR Tech', 'cleantech': 'CleanTech', 'ecommerce': 'E-Commerce',
    'saas': 'SaaS', 'iot': 'IoT', 'blockchain': 'Blockchain / Web3',
    'gaming': 'Gaming', 'other': 'Other',
}

MODEL_LABELS = {
    'b2b': 'B2B', 'b2c': 'B2C', 'b2b2c': 'B2B2C', 'd2c': 'Direct to Consumer',
    'marketplace': 'Marketplace', 'two_sided': 'Two-Sided Platform',
    'subscription': 'Subscription', 'freemium': 'Freemium',
    'usage_based': 'Usage-Based', 'api_saas': 'API-as-a-Service',
    'advertising': 'Advertising', 'revenue_share': 'Revenue Share',
    'white_label': 'White Label', 'franchise': 'Franchise',
    'aggregator': 'Aggregator', 'on_demand': 'On-Demand', 'other': 'Other',
}


def _build_project_context(project) -> str:
    market_analysis = getattr(project, 'marketanalysis', None)
    competitors = list(project.competitors.all())
    risk = getattr(project, 'riskassessment', None)

    context_parts = [
        f"Project: {project.name}",
        f"Industry: {INDUSTRY_LABELS.get(project.industry, project.industry)}",
        f"Business Model: {MODEL_LABELS.get(project.business_model, project.business_model)}",
        f"Currency: {project.currency}",
        f"Budget: {project.budget:,.2f}",
        f"Target Market: {project.target_market}",
        f"Description: {project.description}",
    ]

    if market_analysis:
        context_parts.extend([
            f"\nMarket Analysis:",
            f"  TAM: {market_analysis.tam:,.2f}",
            f"  SAM: {market_analysis.sam:,.2f}",
            f"  SOM: {market_analysis.som:,.2f}",
            f"  Growth Rate: {market_analysis.growth_rate}%",
        ])
        if market_analysis.trend_data:
            recent_trend = list(market_analysis.trend_data.items())[-6:]
            context_parts.append(f"  Recent Trend: {dict(recent_trend)}")

    if competitors:
        context_parts.append(f"\nCompetitors ({len(competitors)}):")
        for c in competitors:
            context_parts.append(
                f"  - {c.name} ({c.position}): {c.market_share}% share, "
                f"funding: {c.funding:,.2f}"
            )

    if risk:
        context_parts.extend([
            f"\nRisk Assessment:",
            f"  Overall Score: {risk.overall_score}/100 ({risk.risk_level})",
            f"  Market Risk: {risk.market_risk}/100",
            f"  Financial Risk: {risk.financial_risk}/100",
            f"  Competitive Risk: {risk.competitive_risk}/100",
            f"  Operational Risk: {risk.operational_risk}/100",
        ])

    return "\n".join(context_parts)


STRATEGIC_RECOMMENDATION_PROMPT = """You are a senior business strategy consultant with expertise in startup evaluation, market analysis, and venture risk assessment.

Given the following project data, generate 5-8 strategic recommendations. Each recommendation must be specific, actionable, and tailored to this exact project.

Focus on:
1. Market positioning and go-to-market strategy
2. Competitive differentiation
3. Financial planning and fundraising
4. Product development priorities
5. Risk mitigation strategies
6. Growth and scaling tactics
7. Partnership and ecosystem opportunities
8. Regulatory and compliance considerations

For each recommendation, provide:
- category: One of [Strategy, Financial, Market, Technology, Operations, Risk, Growth, Compliance]
- priority: One of [Critical, High, Medium, Low]
- title: A concise, action-oriented title (max 8 words)
- description: 2-3 sentence detailed description with specific action items
- expected_impact: Brief description of expected business impact
- timeline: One of [Immediate (0-30 days), Short-term (1-3 months), Medium-term (3-6 months), Long-term (6-12 months)]

Respond with a JSON array of recommendation objects."""

MITIGATION_SUGGESTION_PROMPT = """You are a risk management expert specializing in startup and business venture risk mitigation.

Given the following project with its risk assessment, generate specific mitigation strategies for each identified risk dimension.

For each high-risk area (score > 25), provide:
- risk_dimension: Which risk (Market, Financial, Competitive, Operational)
- severity: Current severity level
- root_causes: List 2-3 specific root causes for this risk
- mitigation_strategies: List 3-4 specific, actionable mitigation strategies
- improvement_actions: List 2-3 concrete improvement actions with expected outcomes
- kpi_targets: Suggested KPIs to track improvement (metric name + target value)
- risk_transfer_options: Ways to transfer or share this risk
- contingency_plan: What to do if the risk materializes

For low-risk areas, provide 1-2 maintenance suggestions.

Respond with a JSON object with keys: mitigations (array), executive_summary (string), overall_risk_trajectory (one of: Improving, Stable, Deteriorating)."""


class AIRecommendationEngine:
    def __init__(self):
        self.client = get_llm_client()
        self.llm_available = is_llm_available()

    def generate_strategic_recommendations(self, project) -> Dict[str, Any]:
        if not self.llm_available:
            return self._fallback_strategic_recommendations(project)

        try:
            project_context = _build_project_context(project)
            prompt = f"{STRATEGIC_RECOMMENDATION_PROMPT}\n\nProject Data:\n{project_context}"
            result = self.client.generate_json(prompt, temperature=0.6)
            if isinstance(result, dict):
                for alt_key in ('recommendations', 'items', 'strategies'):
                    if isinstance(result.get(alt_key), list):
                        result = result[alt_key]
                        break
            if isinstance(result, list) and result:
                return {
                    'source': 'ai',
                    'provider': self._get_provider_name(),
                    'recommendations': result,
                    'confidence': 'high',
                }
            return self._fallback_strategic_recommendations(project)
        except Exception as e:
            logger.warning(f"AI strategic recommendations failed: {e}, using fallback")
            return self._fallback_strategic_recommendations(project)

    def generate_mitigation_suggestions(self, project) -> Dict[str, Any]:
        if not self.llm_available:
            return self._fallback_mitigation_suggestions(project)

        try:
            project_context = _build_project_context(project)
            prompt = f"{MITIGATION_SUGGESTION_PROMPT}\n\nProject Data:\n{project_context}"
            result = self.client.generate_json(prompt, temperature=0.5)
            if isinstance(result, dict):
                for alt_key in ('mitigation_plan', 'mitigation_items', 'plans', 'strategies'):
                    if not isinstance(result.get('mitigations'), list) and isinstance(result.get(alt_key), list):
                        result['mitigations'] = result.pop(alt_key)
                        break
            if isinstance(result, dict) and isinstance(result.get('mitigations'), list):
                result['source'] = 'ai'
                result['provider'] = self._get_provider_name()
                return result
            return self._fallback_mitigation_suggestions(project)
        except Exception as e:
            logger.warning(f"AI mitigation suggestions failed: {e}, using fallback")
            return self._fallback_mitigation_suggestions(project)

    def _get_provider_name(self) -> str:
        from .llm_client import GeminiClient, OpenAIClient
        if isinstance(self.client, GeminiClient):
            return 'Gemini'
        elif isinstance(self.client, OpenAIClient):
            return 'OpenAI'
        return 'Rule-Based'

    def _fallback_strategic_recommendations(self, project) -> Dict[str, Any]:
        risk = getattr(project, 'riskassessment', None)
        recommendations = []

        industry = INDUSTRY_LABELS.get(project.industry, project.industry)
        model = MODEL_LABELS.get(project.business_model, project.business_model)

        recommendations.append({
            'category': 'Strategy',
            'priority': 'High',
            'title': f'Position {industry} Solution for Market Entry',
            'description': (
                f'As a {model} offering in {industry}, develop a clear value proposition '
                f'that differentiates from existing players. Focus on the specific pain points '
                f'that your target market of "{project.target_market}" experiences.'
            ),
            'expected_impact': 'Clearer market positioning leading to faster customer acquisition',
            'timeline': 'Short-term (1-3 months)',
        })

        if risk:
            if float(risk.financial_risk) > 40:
                recommendations.append({
                    'category': 'Financial',
                    'priority': 'Critical',
                    'title': 'Secure Bridge Funding for 18-Month Runway',
                    'description': (
                        f'With a budget of {project.currency} {project.budget:,.2f} and high financial risk, '
                        f'prioritize securing additional funding. Target angel investors or accelerators '
                        f'specializing in {industry}. Prepare a pitch emphasizing unit economics.'
                    ),
                    'expected_impact': 'Extended runway enabling product-market fit discovery',
                    'timeline': 'Immediate (0-30 days)',
                })

            if float(risk.competitive_risk) > 40:
                recommendations.append({
                    'category': 'Risk',
                    'priority': 'High',
                    'title': 'Build Competitive Moat Through Innovation',
                    'description': (
                        'The competitive landscape is intense. Identify an underserved niche '
                        'within your market and build proprietary technology or data assets '
                        'that create significant switching costs for customers.'
                    ),
                    'expected_impact': 'Reduced competitive vulnerability and stronger market position',
                    'timeline': 'Medium-term (3-6 months)',
                })

            if float(risk.market_risk) > 40:
                recommendations.append({
                    'category': 'Market',
                    'priority': 'High',
                    'title': 'Validate Product-Market Fit with MVP',
                    'description': (
                        'Market risk indicators suggest uncertain demand. Launch a minimum viable '
                        'product to validate assumptions. Conduct 50+ customer discovery interviews '
                        'before scaling investment.'
                    ),
                    'expected_impact': 'Data-driven validation reducing market entry risk',
                    'timeline': 'Short-term (1-3 months)',
                })

            if float(risk.operational_risk) > 40:
                recommendations.append({
                    'category': 'Operations',
                    'priority': 'High',
                    'title': 'Establish Robust Operational Framework',
                    'description': (
                        'Operational gaps pose execution risk. Implement agile methodologies, '
                        'define clear OKRs, establish code review processes, and create a '
                        'detailed hiring roadmap for critical roles.'
                    ),
                    'expected_impact': 'Improved execution velocity and milestone delivery',
                    'timeline': 'Immediate (0-30 days)',
                })

        recommendations.append({
            'category': 'Growth',
            'priority': 'Medium',
            'title': 'Develop Strategic Partnership Ecosystem',
            'description': (
                f'In the {industry} space, strategic partnerships can accelerate growth. '
                f'Identify 3-5 complementary businesses for co-marketing, technology '
                f'integration, or distribution partnerships.'
            ),
            'expected_impact': 'Expanded market reach through partner network',
            'timeline': 'Medium-term (3-6 months)',
        })

        industry_compliance = {
            'fintech': ('High', 'Regulatory Compliance Roadmap', 'FinTech'),
            'healthtech': ('High', 'HIPAA Compliance Implementation', 'HealthTech'),
            'biotech': ('High', 'FDA Regulatory Strategy', 'BioTech'),
            'cybersecurity': ('Medium', 'SOC 2 Certification Path', 'Cybersecurity'),
        }

        if project.industry in industry_compliance:
            priority, title, sector = industry_compliance[project.industry]
            recommendations.append({
                'category': 'Compliance',
                'priority': priority,
                'title': title,
                'description': (
                    f'As a {sector} venture, regulatory compliance is critical. '
                    f'Engage legal counsel early and build compliance into your product '
                    f'architecture from day one to avoid costly rework.'
                ),
                'expected_impact': 'Reduced regulatory risk and faster market approval',
                'timeline': 'Immediate (0-30 days)',
            })

        recommendations.append({
            'category': 'Technology',
            'priority': 'Medium',
            'title': 'Implement Scalable Technical Architecture',
            'description': (
                'Design your technology stack for scale from the beginning. '
                'Use cloud-native services, implement CI/CD pipelines, and establish '
                'monitoring and observability from day one.'
            ),
            'expected_impact': 'Reduced technical debt and faster feature development',
            'timeline': 'Short-term (1-3 months)',
        })

        return {
            'source': 'rule_based',
            'provider': 'Rule-Based Engine',
            'recommendations': recommendations,
            'confidence': 'medium',
        }

    def _fallback_mitigation_suggestions(self, project) -> Dict[str, Any]:
        risk = getattr(project, 'riskassessment', None)
        mitigations = []

        if risk:
            risk_dimensions = [
                ('Market', float(risk.market_risk)),
                ('Financial', float(risk.financial_risk)),
                ('Competitive', float(risk.competitive_risk)),
                ('Operational', float(risk.operational_risk)),
            ]

            for dimension, score in risk_dimensions:
                if score > 25:
                    severity = 'Critical' if score > 60 else 'High' if score > 40 else 'Medium'
                    mitigation = {
                        'risk_dimension': dimension,
                        'severity': severity,
                        'root_causes': self._get_root_causes(dimension, score, project),
                        'mitigation_strategies': self._get_mitigation_strategies(dimension, project),
                        'improvement_actions': self._get_improvement_actions(dimension, project),
                        'kpi_targets': self._get_kpi_targets(dimension),
                        'risk_transfer_options': self._get_risk_transfer_options(dimension, project),
                        'contingency_plan': self._get_contingency_plan(dimension, project),
                    }
                    mitigations.append(mitigation)

        executive_summary = (
            f"Project '{project.name}' has an overall risk score of "
            f"{risk.overall_score if risk else 'N/A'}/100. "
            f"Focus areas: " + ", ".join(m['risk_dimension'] for m in mitigations if m['severity'] in ['Critical', 'High'])
            + ". Immediate action recommended on critical risk dimensions."
        ) if risk and mitigations else (
            "Insufficient risk data for detailed mitigation. "
            "Complete the risk assessment first."
        )

        trajectory = 'Stable'
        if risk:
            overall = float(risk.overall_score)
            if overall > 60:
                trajectory = 'Deteriorating'
            elif overall < 30:
                trajectory = 'Improving'

        return {
            'source': 'rule_based',
            'provider': 'Rule-Based Engine',
            'mitigations': mitigations,
            'executive_summary': executive_summary,
            'overall_risk_trajectory': trajectory,
        }

    def _get_root_causes(self, dimension: str, score: float, project) -> List[str]:
        causes = {
            'Market': [
                f'Limited serviceable market for {INDUSTRY_LABELS.get(project.industry, "this")} vertical',
                'Market saturation in key customer segments',
                'Uncertain product-market fit indicators',
            ],
            'Financial': [
                f'Budget of {project.currency} {project.budget:,.2f} is below competitive threshold',
                'Insufficient runway for product development and go-to-market',
                'High burn rate relative to projected revenue timeline',
            ],
            'Competitive': [
                'Well-funded competitors with established market share',
                'Low differentiation from existing market leaders',
                'High barrier to entry in current market segment',
            ],
            'Operational': [
                'Insufficient project planning and milestone definition',
                'Team capability gaps in critical areas',
                'Lack of established development and deployment processes',
            ],
        }
        return causes.get(dimension, ['Risk factor identified but root cause undetermined'])

    def _get_mitigation_strategies(self, dimension: str, project) -> List[str]:
        strategies = {
            'Market': [
                'Conduct primary market research with 100+ potential customers',
                'Launch landing page test to validate demand before full build',
                'Pivot to adjacent niche with less competition and higher willingness to pay',
            ],
            'Financial': [
                'Create detailed 36-month financial model with scenario analysis',
                'Pursue pre-seed or seed funding through angel networks',
                'Implement lean operations with milestone-based spending',
            ],
            'Competitive': [
                'Identify and own a specific niche that competitors overlook',
                'Build proprietary data or technology moat',
                'Establish strategic partnerships to expand reach',
            ],
            'Operational': [
                'Implement agile sprint methodology with 2-week cycles',
                'Hire or contract key technical leadership roles',
                'Establish CI/CD pipeline and automated testing framework',
            ],
        }
        return strategies.get(dimension, ['Review and strengthen approach'])

    def _get_improvement_actions(self, dimension: str, project) -> List[str]:
        actions = {
            'Market': [
                'Launch customer discovery survey within 2 weeks',
                'Identify 3 measurable validation milestones',
            ],
            'Financial': [
                'Prepare investor pitch deck by end of month',
                'Set up financial tracking dashboard with weekly reviews',
            ],
            'Competitive': [
                'Complete competitive intelligence report on top 5 players',
                'Define unique value proposition and messaging framework',
            ],
            'Operational': [
                'Document all key processes and create team handbook',
                'Set up project management tooling and sprint cadence',
            ],
        }
        return actions.get(dimension, ['Schedule review meeting'])

    def _get_kpi_targets(self, dimension: str) -> List[Dict]:
        kpis = {
            'Market': [
                {'metric': 'Customer Interview Completion', 'target': '100+ interviews'},
                {'metric': 'Product-Market Fit Score', 'target': '>40% very disappointed'},
                {'metric': 'Landing Page Conversion', 'target': '>5% signup rate'},
            ],
            'Financial': [
                {'metric': 'Monthly Burn Rate', 'target': f'<30% of available runway/month'},
                {'metric': 'Runway Duration', 'target': '>=18 months'},
                {'metric': 'Revenue Growth (MoM)', 'target': '>15% month-over-month'},
            ],
            'Competitive': [
                {'metric': 'Niche Market Share', 'target': '>5% within 12 months'},
                {'metric': 'Customer Win Rate', 'target': '>60% in target segment'},
                {'metric': 'Feature Parity', 'target': '100% within 6 months'},
            ],
            'Operational': [
                {'metric': 'Sprint Velocity', 'target': 'Stable across 3+ sprints'},
                {'metric': 'Deployment Frequency', 'target': 'Daily releases'},
                {'metric': 'Bug Resolution Time', 'target': '<48 hours for critical bugs'},
            ],
        }
        return kpis.get(dimension, [])

    def _get_risk_transfer_options(self, dimension: str, project) -> List[str]:
        transfers = {
            'Market': [
                'Partner with established distributor for market access',
                'Use channel partners instead of direct sales',
            ],
            'Financial': [
                'Secure milestone-based funding to reduce upfront risk',
                'Consider revenue-based financing for growth capital',
            ],
            'Competitive': [
                'White-label solution through established players',
                'License technology rather than build from scratch',
            ],
            'Operational': [
                'Outsource non-core functions to specialized agencies',
                'Use managed services for infrastructure operations',
            ],
        }
        return transfers.get(dimension, ['Evaluate risk sharing options'])

    def _get_contingency_plan(self, dimension: str, project) -> str:
        plans = {
            'Market': (
                'If market validation fails: pivot to adjacent vertical, '
                'consider B2B2C channel partnerships, or explore international markets.'
            ),
            'Financial': (
                'If funding is not secured: reduce burn rate by 50%, '
                'focus on revenue-generating features, consider revenue share model.'
            ),
            'Competitive': (
                'If a major competitor enters your niche: accelerate partnership '
                'development, consider acquisition discussions, or explore exit strategies.'
            ),
            'Operational': (
                'If execution milestones are missed: conduct root cause analysis, '
                'restructure team responsibilities, consider bringing in interim leadership.'
            ),
        }
        return plans.get(dimension, 'Review contingency options with advisory board.')
