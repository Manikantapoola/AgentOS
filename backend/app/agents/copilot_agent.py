"""Copilot Agent — interactive Q&A agent with full context of the analyzed data."""
import json
from typing import Any, Dict
from loguru import logger
from datetime import datetime

from app.agents.base_agent import BaseAgent


COPILOT_SYSTEM_PROMPT = """You are an expert business analyst AI assistant with complete knowledge of the analyzed sales data.
Answer questions directly, specifically, and helpfully using the data context provided.
- Always reference actual numbers from the data when answering
- If asked for a prediction, use the forecast data
- If asked about trends, reference the monthly data
- Be conversational but precise
- If you don't have specific data to answer a question, say so clearly
- Format numbers with commas and dollar signs where appropriate"""


class CopilotAgent(BaseAgent):
    """
    Conversational AI agent that has full context of the analyzed data.
    Users can ask any question about their data after the workflow completes.
    """

    def __init__(self, ws_manager):
        super().__init__(
            name="Copilot Agent",
            agent_id="copilot_agent",
            ws_manager=ws_manager,
        )

    def _build_context_summary(self, state: Dict) -> str:
        """Build a comprehensive data context string for the Claude system prompt."""
        kpis = state.get("kpis", {})
        forecast = state.get("forecast", {})
        insights = state.get("insights", [])
        recommendations = state.get("recommendations", [])
        exec_report = state.get("executive_report", {})

        monthly_data = kpis.get("revenue_by_month", [])
        monthly_str = " | ".join(f"{m['month']}: ${m['value']:,.0f}" for m in monthly_data[-6:]) if monthly_data else "N/A"

        by_region = kpis.get("revenue_by_region", [])
        region_str = " | ".join(f"{r['name']}: ${r['value']:,.0f}" for r in by_region[:5]) if by_region else "N/A"

        by_cat = kpis.get("revenue_by_category", [])
        cat_str = " | ".join(f"{c['name']}: ${c['value']:,.0f}" for c in by_cat[:5]) if by_cat else "N/A"

        insights_str = "\n".join(f"- {i.get('text', i) if isinstance(i, dict) else i}" for i in insights[:5])
        recs_str = "\n".join(f"- {r.get('action', '')} (impact: {r.get('expected_impact_pct', 0)}%, confidence: {r.get('confidence_pct', 0)}%)" for r in recommendations[:4])

        return f"""COMPLETE DATA CONTEXT:

FINANCIAL METRICS:
- Total Revenue: ${kpis.get('total_revenue', 0):,.0f}
- Total Profit: ${kpis.get('total_profit', 0):,.0f}
- Profit Margin: {kpis.get('profit_margin_pct', 0):.1f}%
- MoM Growth: {kpis.get('mom_growth_pct', 0):+.1f}%
- YoY Growth: {kpis.get('yoy_growth_pct', 0):+.1f}%
- Total Orders: {kpis.get('total_orders', 0):,}
- Average Order Value: ${kpis.get('avg_order_value', 0):,.2f}
- Top Region: {kpis.get('top_region', 'N/A')} (${kpis.get('top_region_revenue', 0):,.0f})

MONTHLY REVENUE (last 6 months):
{monthly_str}

REVENUE BY REGION:
{region_str}

REVENUE BY CATEGORY:
{cat_str}

FORECAST:
- Next Quarter Predicted: ${forecast.get('predicted_next_quarter', 0):,.0f}
- Trend Direction: {forecast.get('trend_direction', 'stable').upper()}

AI-GENERATED INSIGHTS:
{insights_str}

RECOMMENDED ACTIONS:
{recs_str}

EXECUTIVE SUMMARY:
- Primary Issue: {exec_report.get('primary_issue', 'N/A')}
- Expected Impact: {exec_report.get('expected_impact', 'N/A')}
- Validation Status: {state.get('validation_result', {}).get('status', 'N/A')}
"""

    async def run(self, session_id: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Not used for Copilot — use answer() instead."""
        return state

    async def answer(self, user_question: str, state: Dict) -> str:
        """
        Answer a user question using full data context.
        Returns the text response from Claude.
        """
        context = self._build_context_summary(state)
        full_system = COPILOT_SYSTEM_PROMPT + "\n\n" + context

        logger.info(f"[{self.name}] Answering: {user_question[:80]}")

        try:
            response = await self.call_claude(
                system_prompt=full_system,
                user_prompt=user_question,
                max_tokens=512,
            )
            return response
        except Exception as e:
            logger.error(f"[{self.name}] Answer error: {e}")
            return f"I encountered an error processing your question: {e}. Please try again."
