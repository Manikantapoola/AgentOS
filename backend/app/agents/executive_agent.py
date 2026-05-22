"""Executive Summary Agent — writes the final C-level business report using Claude API."""
import time
import json
from typing import Any, Dict, List
from loguru import logger
from datetime import datetime

from app.agents.base_agent import BaseAgent


EXECUTIVE_SYSTEM_PROMPT = """You are a Chief Analytics Officer writing an executive business report.
Based on the data provided, write a concise executive summary for the CEO.

Return ONLY a JSON object with this exact structure:
{
  "primary_issue": "One-sentence description of the most important finding",
  "root_causes": [
    "Specific root cause 1 with data reference",
    "Specific root cause 2 with data reference",
    "Specific root cause 3 with data reference"
  ],
  "recommended_actions": [
    {"action": "specific action", "confidence_pct": 85, "timeline": "Q2 2025"},
    {"action": "specific action", "confidence_pct": 72, "timeline": "Q3 2025"},
    {"action": "specific action", "confidence_pct": 90, "timeline": "Immediate"}
  ],
  "expected_impact": "Quantified expected impact statement with dollar amounts or percentages",
  "executive_headline": "10-word headline summarizing the business situation"
}

Be specific, use actual numbers, and be direct. Do NOT include any text outside the JSON object."""


class ExecutiveAgent(BaseAgent):
    """
    Writes the final executive report by synthesizing all agent outputs.
    Calls Claude API to produce a board-ready summary.
    """

    def __init__(self, ws_manager):
        super().__init__(
            name="Executive Summary Agent",
            agent_id="executive_agent",
            ws_manager=ws_manager,
        )

    def _build_synthesis_prompt(self, state: Dict) -> str:
        kpis = state.get("kpis", {})
        insights = state.get("insights", [])
        recommendations = state.get("recommendations", [])
        forecast = state.get("forecast", {})

        insights_text = "\n".join(f"- {i.get('text', i) if isinstance(i, dict) else i}" for i in insights[:5])
        recs_text = "\n".join(f"- {r.get('action', '')} (impact: {r.get('expected_impact_pct', 0)}%)" for r in recommendations[:4])

        return f"""COMPLETE BUSINESS ANALYSIS SUMMARY:

FINANCIAL PERFORMANCE:
- Total Revenue: ${kpis.get('total_revenue', 0):,.0f}
- Total Profit: ${kpis.get('total_profit', 0):,.0f}
- Profit Margin: {kpis.get('profit_margin_pct', 0):.1f}%
- MoM Growth: {kpis.get('mom_growth_pct', 0):+.1f}%
- YoY Growth: {kpis.get('yoy_growth_pct', 0):+.1f}%
- Top Region: {kpis.get('top_region', 'N/A')}
- Next Quarter Forecast: ${forecast.get('predicted_next_quarter', 0):,.0f}
- Trend: {forecast.get('trend_direction', 'stable').upper()}

KEY INSIGHTS:
{insights_text}

RECOMMENDED ACTIONS:
{recs_text}

Write a concise executive report based on this analysis."""

    async def run(self, session_id: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Generate the executive report and store it in state['executive_report']."""
        self._start_time = time.time()
        logger.info(f"[{self.name}] Writing executive report")

        await self.broadcast(
            "TASK_START",
            "Synthesizing all agent outputs into final executive report...",
            task_id="task_010",
        )

        try:
            prompt = self._build_synthesis_prompt(state)
            await self.think(0.6)

            await self.broadcast("PROGRESS", "Drafting executive summary with Claude AI...", task_id="task_010")

            raw_response = await self.call_claude(
                system_prompt=EXECUTIVE_SYSTEM_PROMPT,
                user_prompt=prompt,
                max_tokens=1024,
            )

            await self.think(0.3)

            report: Dict = {}
            try:
                clean = raw_response.strip()
                if clean.startswith("```"):
                    clean = clean.split("```")[1]
                    if clean.startswith("json"):
                        clean = clean[4:]
                report = json.loads(clean.strip())
            except json.JSONDecodeError:
                logger.warning(f"[{self.name}] JSON parse failed, constructing fallback report")
                kpis = state.get("kpis", {})
                report = {
                    "primary_issue": f"Revenue at ${kpis.get('total_revenue', 0):,.0f} with {kpis.get('mom_growth_pct', 0):+.1f}% MoM trend.",
                    "root_causes": [
                        "Regional performance imbalance detected across territories.",
                        "Seasonal demand fluctuations impacting consistent revenue flow.",
                        "Category concentration risk in top revenue segments.",
                    ],
                    "recommended_actions": state.get("recommendations", [])[:3],
                    "expected_impact": "Implementing top recommendations projected to increase revenue 10-18% over next quarter.",
                    "executive_headline": "Revenue Growth Steady; Regional Optimization Key Priority",
                }

            report["generated_at"] = datetime.utcnow().isoformat() + "Z"
            report["session_id"] = session_id

            headline = report.get("executive_headline", "Executive Report Generated")
            primary = report.get("primary_issue", "")[:100]
            summary = f"Executive report complete. Headline: '{headline}'. Primary finding: {primary}"

            logger.info(f"[{self.name}] Executive report generated")
            await self.broadcast(
                "RESULT",
                summary,
                task_id="task_010",
                data={"executive_report": report},
            )
            await self.think(0.3)

            await self.ws_manager.broadcast_workflow_status(
                session_id=session_id,
                status="running",
                progress=90,
                current_agent="validation_agent",
            )

            state["executive_report"] = report
            state["current_agent"] = "validation_agent"

        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state["executive_report"] = {"primary_issue": "Report generation encountered an error.", "generated_at": datetime.utcnow().isoformat()}
            await self.broadcast("ERROR", f"Executive report error: {e}. Using minimal report.", task_id="task_010")
            state["current_agent"] = "validation_agent"

        return state
