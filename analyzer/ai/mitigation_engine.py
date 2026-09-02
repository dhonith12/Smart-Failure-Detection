import json
import logging
from typing import List, Dict, Any

from .llm_client import get_llm_client, is_llm_available

logger = logging.getLogger(__name__)


MITIGATION_PLAN_PROMPT = """You are a senior risk mitigation consultant. Generate a comprehensive mitigation and improvement plan for a business venture.

Based on the project context, risk scores, and existing recommendations, create an actionable improvement plan.

For each mitigation item, provide:
- area: Risk dimension (Market/Financial/Competitive/Operational)
- strategy_name: Concise strategy name
- action_items: List of 3-5 specific, numbered action items
- resources_needed: What resources are required
- timeline_days: Estimated days to implement
- success_criteria: How to measure success
- cost_estimate: Rough cost estimate
- risk_reduction: Expected risk score reduction (1-20 points)

Also provide:
- executive_summary: 2-3 sentence overview
- quick_wins: List of 3-5 things that can be done in the first 2 weeks
- long_term_initiatives: List of 2-3 strategic initiatives for 3-6 month horizon
- dependencies: Key dependencies between strategies

Respond with a JSON object with the schema above."""


class MitigationEngine:
    def __init__(self):
        self.client = get_llm_client()
        self.llm_available = is_llm_available()

    def generate_comprehensive_plan(self, project) -> Dict[str, Any]:
        if not self.llm_available:
            return self._generate_rule_based_plan(project)

        try:
            from .recommendation_engine import _build_project_context
            project_context = _build_project_context(project)
            prompt = f"{MITIGATION_PLAN_PROMPT}\n\nProject Context:\n{project_context}"
            result = self.client.generate_json(prompt, temperature=0.4)
            result = self._normalize_schema(result)
            if isinstance(result, dict) and result.get('mitigations'):
                result['source'] = 'ai'
                result['provider'] = self._get_provider_name()
                return result
            return self._generate_rule_based_plan(project)
        except Exception as e:
            logger.warning(f"AI mitigation plan failed: {e}, using fallback")
            return self._generate_rule_based_plan(project)

    def _normalize_schema(self, result: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(result, dict):
            return {}
        for alt_key in ('mitigation_plan', 'mitigation_items', 'plans', 'strategies'):
            if not result.get('mitigations') and isinstance(result.get(alt_key), list):
                result['mitigations'] = result.pop(alt_key)
                break
        return result

    def _get_provider_name(self) -> str:
        from .llm_client import GeminiClient, OpenAIClient
        if isinstance(self.client, GeminiClient):
            return 'Gemini'
        elif isinstance(self.client, OpenAIClient):
            return 'OpenAI'
        return 'Rule-Based'

    def _generate_rule_based_plan(self, project) -> Dict[str, Any]:
        risk = getattr(project, 'riskassessment', None)
        if not risk:
            return {
                'source': 'rule_based',
                'provider': 'Rule-Based Engine',
                'executive_summary': 'Complete risk assessment first to generate mitigation plan.',
                'quick_wins': [],
                'long_term_initiatives': [],
                'dependencies': [],
                'mitigations': [],
            }

        mitigations = []
        quick_wins = [
            'Complete and publish a detailed project roadmap with milestones',
            'Set up weekly progress tracking dashboard',
            'Schedule first round of customer discovery interviews',
        ]
        long_term_initiatives = [
            'Build strategic advisory board with 3-5 industry experts',
            'Develop comprehensive financial model with scenario planning',
            'Establish brand identity and go-to-market messaging',
        ]
        dependencies = [
            'Financial mitigation depends on market validation completion',
            'Operational improvements require team capacity planning',
        ]

        if float(risk.market_risk) > 25:
            mitigations.append({
                'area': 'Market',
                'strategy_name': 'Market Validation & Positioning',
                'action_items': [
                    'Design and launch customer discovery survey targeting 200+ respondents',
                    'Conduct 50+ in-depth interviews with potential customers',
                    'Analyze competitor positioning and identify gaps',
                    'Create and test landing page with value proposition',
                    'Iterate on positioning based on feedback data',
                ],
                'resources_needed': 'Marketing researcher, survey tools, interview scheduling',
                'timeline_days': 60,
                'success_criteria': '>40% of interviewees say they would be "very disappointed" without the product',
                'cost_estimate': f'{project.currency} 5,000-15,000',
                'risk_reduction': min(15, float(risk.market_risk) * 0.3),
            })

        if float(risk.financial_risk) > 25:
            mitigations.append({
                'area': 'Financial',
                'strategy_name': 'Financial Stabilization & Growth',
                'action_items': [
                    'Build detailed 36-month financial model with best/base/worst scenarios',
                    'Identify and apply to 5 relevant accelerator programs',
                    'Prepare and circulate pitch deck to 10 angel investors',
                    'Implement weekly burn rate monitoring and reporting',
                    'Establish revenue targets for first 3 product features',
                ],
                'resources_needed': 'Financial advisor, pitch deck designer, accounting tools',
                'timeline_days': 45,
                'success_criteria': 'Secure 12+ months runway through funding or revenue',
                'cost_estimate': f'{project.currency} 10,000-50,000',
                'risk_reduction': min(15, float(risk.financial_risk) * 0.25),
            })

        if float(risk.competitive_risk) > 25:
            mitigations.append({
                'area': 'Competitive',
                'strategy_name': 'Competitive Positioning & Differentiation',
                'action_items': [
                    'Map complete competitive landscape with feature comparison matrix',
                    'Identify top 3 underserved niches in the market',
                    'Develop unique value proposition framework',
                    'Build proprietary technology or data assets for defensibility',
                    'Establish 2+ strategic partnerships for distribution',
                ],
                'resources_needed': 'Competitive intelligence tools, partnership outreach',
                'timeline_days': 90,
                'success_criteria': 'Clear differentiation demonstrated in customer feedback',
                'cost_estimate': f'{project.currency} 3,000-10,000',
                'risk_reduction': min(12, float(risk.competitive_risk) * 0.2),
            })

        if float(risk.operational_risk) > 25:
            mitigations.append({
                'area': 'Operational',
                'strategy_name': 'Operational Excellence & Process Setup',
                'action_items': [
                    'Implement agile methodology with 2-week sprint cycles',
                    'Set up CI/CD pipeline with automated testing',
                    'Create team handbook documenting all key processes',
                    'Define and track engineering KPIs (velocity, lead time, defect rate)',
                    'Hire or contract critical roles (CTO/tech lead, product manager)',
                ],
                'resources_needed': 'Project management tools, DevOps infrastructure, HR support',
                'timeline_days': 30,
                'success_criteria': 'Stable sprint velocity and <24hr deployment cycle',
                'cost_estimate': f'{project.currency} 8,000-25,000',
                'risk_reduction': min(10, float(risk.operational_risk) * 0.2),
            })

        overall = float(risk.overall_score)
        trajectory = 'Improving' if overall < 30 else 'Deteriorating' if overall > 60 else 'Stable'

        return {
            'source': 'rule_based',
            'provider': 'Rule-Based Engine',
            'executive_summary': (
                f"Project '{project.name}' has a {risk.risk_level} overall risk level "
                f"(score: {overall}/100). The primary risk dimensions requiring attention are "
                f"{', '.join(m['area'] for m in mitigations if m['risk_reduction'] > 5)}. "
                f"A total of {len(quick_wins)} quick wins and {len(long_term_initiatives)} "
                f"long-term initiatives have been identified."
            ),
            'quick_wins': quick_wins,
            'long_term_initiatives': long_term_initiatives,
            'dependencies': dependencies,
            'mitigations': mitigations,
            'overall_risk_trajectory': trajectory,
        }
