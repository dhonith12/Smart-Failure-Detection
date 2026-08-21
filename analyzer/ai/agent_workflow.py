import json
import logging
from typing import TypedDict, List, Dict, Any, Optional, Annotated
from enum import Enum

try:
    from langgraph.graph import StateGraph, END
    from langgraph.graph.message import add_messages
    HAS_LANGGRAPH = True
except ImportError:
    HAS_LANGGRAPH = False

from .llm_client import get_llm_client, is_llm_available
from .recommendation_engine import AIRecommendationEngine, _build_project_context
from .mitigation_engine import MitigationEngine

logger = logging.getLogger(__name__)


class AnalysisPhase(str, Enum):
    INIT = "init"
    CONTEXT_GATHER = "context_gather"
    RISK_ANALYSIS = "risk_analysis"
    STRATEGIC_RECOMMENDATIONS = "strategic_recommendations"
    MITIGATION_PLANNING = "mitigation_planning"
    SYNTHESIS = "synthesis"
    COMPLETE = "complete"


class AgentState(TypedDict):
    project_id: int
    project_data: Optional[Dict[str, Any]]
    phase: str
    context: str
    risk_summary: Dict[str, Any]
    strategic_recommendations: Dict[str, Any]
    mitigation_plan: Dict[str, Any]
    final_output: Dict[str, Any]
    errors: List[str]
    is_complete: bool


def _gather_context(state: AgentState) -> AgentState:
    from analyzer.models import Project, MarketAnalysis, Competitor, RiskAssessment

    try:
        project = Project.objects.get(pk=state['project_id'])
        context = _build_project_context(project)

        risk = getattr(project, 'riskassessment', None)
        risk_summary = {}
        if risk:
            risk_summary = {
                'overall_score': float(risk.overall_score),
                'risk_level': risk.risk_level,
                'market_risk': float(risk.market_risk),
                'financial_risk': float(risk.financial_risk),
                'competitive_risk': float(risk.competitive_risk),
                'operational_risk': float(risk.operational_risk),
                'recommendations_count': len(risk.recommendations) if risk.recommendations else 0,
            }

        project_data = {
            'id': project.id,
            'name': project.name,
            'industry': project.industry,
            'business_model': project.business_model,
            'budget': str(project.budget),
            'currency': project.currency,
            'target_market': project.target_market,
            'description': project.description,
        }

        return {
            **state,
            'context': context,
            'project_data': project_data,
            'risk_summary': risk_summary,
            'phase': AnalysisPhase.CONTEXT_GATHER,
            'errors': state.get('errors', []),
        }
    except Exception as e:
        logger.error(f"Context gathering failed: {e}")
        return {
            **state,
            'errors': state.get('errors', []) + [f"Context gathering error: {str(e)}"],
            'phase': AnalysisPhase.CONTEXT_GATHER,
        }


def _analyze_risk(state: AgentState) -> AgentState:
    risk_summary = state.get('risk_summary', {})
    if not risk_summary:
        return {
            **state,
            'phase': AnalysisPhase.RISK_ANALYSIS,
            'errors': state.get('errors', []) + ["No risk data available"],
        }

    client = get_llm_client()
    if not is_llm_available():
        return {
            **state,
            'phase': AnalysisPhase.RISK_ANALYSIS,
        }

    try:
        prompt = (
            f"Analyze the following risk assessment data and provide a concise "
            f"risk analysis summary with key insights:\n\n"
            f"Risk Data: {json.dumps(risk_summary, indent=2)}\n"
            f"Project Context:\n{state['context']}\n\n"
            f"Provide a JSON response with:\n"
            f"- key_findings: list of 3-5 key findings\n"
            f"- risk_trajectory: Improving/Stable/Deterioring\n"
            f"- priority_areas: list of top 3 areas needing attention\n"
            f"- executive_insight: 2-3 sentence executive summary"
        )
        result = client.generate_json(prompt, temperature=0.4)
        return {
            **state,
            'risk_summary': {**risk_summary, 'ai_analysis': result},
            'phase': AnalysisPhase.RISK_ANALYSIS,
        }
    except Exception as e:
        logger.warning(f"AI risk analysis failed: {e}")
        return {
            **state,
            'phase': AnalysisPhase.RISK_ANALYSIS,
            'errors': state.get('errors', []) + [f"Risk analysis: {str(e)}"],
        }


def _generate_strategic_recs(state: AgentState) -> AgentState:
    from analyzer.models import Project

    try:
        project = Project.objects.get(pk=state['project_id'])
        engine = AIRecommendationEngine()
        result = engine.generate_strategic_recommendations(project)
        return {
            **state,
            'strategic_recommendations': result,
            'phase': AnalysisPhase.STRATEGIC_RECOMMENDATIONS,
        }
    except Exception as e:
        logger.error(f"Strategic recommendation generation failed: {e}")
        return {
            **state,
            'errors': state.get('errors', []) + [f"Strategic recs: {str(e)}"],
            'phase': AnalysisPhase.STRATEGIC_RECOMMENDATIONS,
        }


def _generate_mitigation(state: AgentState) -> AgentState:
    from analyzer.models import Project

    try:
        project = Project.objects.get(pk=state['project_id'])
        engine = MitigationEngine()
        result = engine.generate_comprehensive_plan(project)
        return {
            **state,
            'mitigation_plan': result,
            'phase': AnalysisPhase.MITIGATION_PLANNING,
        }
    except Exception as e:
        logger.error(f"Mitigation planning failed: {e}")
        return {
            **state,
            'errors': state.get('errors', []) + [f"Mitigation: {str(e)}"],
            'phase': AnalysisPhase.MITIGATION_PLANNING,
        }


def _synthesize_results(state: AgentState) -> AgentState:
    client = get_llm_client()
    project_data = state.get('project_data', {})
    risk_summary = state.get('risk_summary', {})
    strategic = state.get('strategic_recommendations', {})
    mitigation = state.get('mitigation_plan', {})

    if is_llm_available():
        try:
            prompt = (
                f"Synthesize the following analysis for project '{project_data.get('name', 'Unknown')}':\n\n"
                f"Risk Summary: {json.dumps(risk_summary, indent=2)}\n\n"
                f"Strategic Recommendations ({len(strategic.get('recommendations', []))} items):\n"
                f"{json.dumps(strategic.get('recommendations', [])[:3], indent=2)}\n\n"
                f"Mitigation Plan ({len(mitigation.get('mitigations', []))} areas):\n"
                f"{json.dumps(mitigation.get('mitigations', [])[:2], indent=2)}\n\n"
                f"Provide a comprehensive synthesis as JSON:\n"
                f"- overall_assessment: 2-3 sentences\n"
                f"- go_no_go_recommendation: One of ['Strong Go', 'Conditional Go', 'Proceed with Caution', 'Not Recommended']\n"
                f"- top_3_priorities: list of 3 most important actions\n"
                f"- expected_outcome: 1-2 sentences on expected outcome if recommendations are followed\n"
                f"- confidence_level: One of ['High', 'Medium', 'Low']"
            )
            synthesis = client.generate_json(prompt, temperature=0.3)
        except Exception as e:
            logger.warning(f"AI synthesis failed: {e}")
            synthesis = _rule_based_synthesis(project_data, risk_summary, strategic, mitigation)
    else:
        synthesis = _rule_based_synthesis(project_data, risk_summary, strategic, mitigation)

    final_output = {
        'project': project_data,
        'risk_summary': risk_summary,
        'strategic_recommendations': strategic,
        'mitigation_plan': mitigation,
        'synthesis': synthesis,
        'errors': state.get('errors', []),
        'analysis_phases_completed': [
            AnalysisPhase.CONTEXT_GATHER,
            AnalysisPhase.RISK_ANALYSIS,
            AnalysisPhase.STRATEGIC_RECOMMENDATIONS,
            AnalysisPhase.MITIGATION_PLANNING,
            AnalysisPhase.SYNTHESIS,
        ],
    }

    return {
        **state,
        'final_output': final_output,
        'phase': AnalysisPhase.COMPLETE,
        'is_complete': True,
    }


def _rule_based_synthesis(project_data, risk_summary, strategic, mitigation):
    overall_score = risk_summary.get('overall_score', 50)
    rec_count = len(strategic.get('recommendations', []))
    mitigation_count = len(mitigation.get('mitigations', []))

    if overall_score < 25:
        go_rec = 'Strong Go'
        outcome = 'With focused execution on the identified priorities, this project has strong fundamentals for success.'
    elif overall_score < 50:
        go_rec = 'Conditional Go'
        outcome = 'Success depends on addressing the key risk areas identified in the mitigation plan.'
    elif overall_score < 75:
        go_rec = 'Proceed with Caution'
        outcome = 'Significant risks need mitigation before scaling. Focus on validation and risk reduction first.'
    else:
        go_rec = 'Not Recommended'
        outcome = 'Critical risk factors suggest pivoting or significant restructuring before proceeding.'

    return {
        'overall_assessment': (
            f"Project '{project_data.get('name', 'Unknown')}' has been analyzed across "
            f"market, financial, competitive, and operational dimensions with an overall "
            f"risk score of {overall_score}/100. {rec_count} strategic recommendations "
            f"and {mitigation_count} mitigation strategies have been generated."
        ),
        'go_no_go_recommendation': go_rec,
        'top_3_priorities': [
            'Validate product-market fit through customer discovery',
            'Secure adequate funding for 18+ month runway',
            'Build competitive differentiation strategy',
        ],
        'expected_outcome': outcome,
        'confidence_level': 'Medium',
    }


def _route_after_context(state: AgentState) -> str:
    return "risk_analysis"


def _route_after_risk(state: AgentState) -> str:
    return "strategic_recommendations"


def _route_after_strategic(state: AgentState) -> str:
    return "mitigation_planning"


def _route_after_mitigation(state: AgentState) -> str:
    return "synthesis"


def build_agent_workflow():
    if not HAS_LANGGRAPH:
        return None

    workflow = StateGraph(AgentState)

    workflow.add_node("context_gather", _gather_context)
    workflow.add_node("risk_analysis", _analyze_risk)
    workflow.add_node("strategic_recommendations", _generate_strategic_recs)
    workflow.add_node("mitigation_planning", _generate_mitigation)
    workflow.add_node("synthesis", _synthesize_results)

    workflow.set_entry_point("context_gather")

    workflow.add_conditional_edges("context_gather", _route_after_context)
    workflow.add_conditional_edges("risk_analysis", _route_after_risk)
    workflow.add_conditional_edges("strategic_recommendations", _route_after_strategic)
    workflow.add_conditional_edges("mitigation_planning", _route_after_mitigation)

    workflow.add_edge("synthesis", END)

    return workflow.compile()


def run_agent_analysis(project_id: int) -> Dict[str, Any]:
    graph = build_agent_workflow()
    if graph is None:
        return _fallback_analysis(project_id)

    initial_state: AgentState = {
        'project_id': project_id,
        'project_data': None,
        'phase': AnalysisPhase.INIT,
        'context': '',
        'risk_summary': {},
        'strategic_recommendations': {},
        'mitigation_plan': {},
        'final_output': {},
        'errors': [],
        'is_complete': False,
    }

    try:
        result = graph.invoke(initial_state)
        return result.get('final_output', _fallback_analysis(project_id))
    except Exception as e:
        logger.error(f"LangGraph workflow failed: {e}")
        return _fallback_analysis(project_id)


def _fallback_analysis(project_id: int) -> Dict[str, Any]:
    from analyzer.models import Project

    try:
        project = Project.objects.get(pk=project_id)
    except Project.DoesNotExist:
        return {
            'error': f'Project {project_id} not found',
            'synthesis': {
                'overall_assessment': 'Project not found.',
                'go_no_go_recommendation': 'Not Recommended',
                'top_3_priorities': [],
                'expected_outcome': 'Unable to analyze.',
                'confidence_level': 'Low',
            },
        }

    context = _build_project_context(project)
    risk = getattr(project, 'riskassessment', None)
    risk_summary = {}
    if risk:
        risk_summary = {
            'overall_score': float(risk.overall_score),
            'risk_level': risk.risk_level,
            'market_risk': float(risk.market_risk),
            'financial_risk': float(risk.financial_risk),
            'competitive_risk': float(risk.competitive_risk),
            'operational_risk': float(risk.operational_risk),
        }

    rec_engine = AIRecommendationEngine()
    strategic = rec_engine.generate_strategic_recommendations(project)

    mit_engine = MitigationEngine()
    mitigation = mit_engine.generate_comprehensive_plan(project)

    project_data = {
        'id': project.id,
        'name': project.name,
        'industry': project.industry,
        'business_model': project.business_model,
        'budget': str(project.budget),
        'currency': project.currency,
        'target_market': project.target_market,
        'description': project.description,
    }

    synthesis = _rule_based_synthesis(project_data, risk_summary, strategic, mitigation)

    return {
        'project': project_data,
        'risk_summary': risk_summary,
        'strategic_recommendations': strategic,
        'mitigation_plan': mitigation,
        'synthesis': synthesis,
        'errors': [],
        'analysis_phases_completed': [
            AnalysisPhase.CONTEXT_GATHER,
            AnalysisPhase.RISK_ANALYSIS,
            AnalysisPhase.STRATEGIC_RECOMMENDATIONS,
            AnalysisPhase.MITIGATION_PLANNING,
            AnalysisPhase.SYNTHESIS,
        ],
    }
