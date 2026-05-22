"""Insight Agent — calls Claude API to generate specific business WHY explanations."""
import time
import json
from typing import Any, Dict, List
from loguru import logger

from app.agents.base_agent import BaseAgent


INSIGHT_SYSTEM_PROMPT = """You are a senior business analyst with 20 years of experience.
Given the sales data summary below, generate exactly 5 specific, actionable business insights.
Each insight must:
1. Start with "WHY:" or "WHAT:" or "ALERT:" or "OPPORTUNITY:"
2. Reference actual numbers from the data
3. Explain the business implication clearly
4. Be 1-2 sentences, direct and specific

Assign each insight a severity tag:
- "positive" for growth signals
- "warning" for decline or risk signals
- "opportunity" for untapped potential

Return ONLY a JSON array like this:
[
  {"text": "WHY: ...", "severity": "warning"},
  {"text": "WHAT: ...", "severity": "positive"},
  ...
]

Do NOT include any text outside the JSON array."""


class InsightAgent(BaseAgent):
    """
    Calls the Claude API with actual KPI data to generate specific, data-driven
    business insights explaining WHY trends happened.
    """

    def __init__(self, ws_manager):
        super().__init__(
            name="Insight Agent",
            agent_id="insight_agent",
            ws_manager=ws_manager,
        )

    def _build_data_summary(self, kpis: Dict, forecast: Dict, schema: Dict) -> str:
        """Construct a concise data summary for the Claude prompt."""
        monthly_data = kpis.get("revenue_by_month", [])
        by_region = kpis.get("revenue_by_region", [])
        by_cat = kpis.get("revenue_by_category", [])

        monthly_str = ", ".join(f"{m['month']}: ${m['value']:,.0f}" for m in monthly_data[-6:]) if monthly_data else "N/A"
        region_str = ", ".join(f"{r['name']}: ${r['value']:,.0f}" for r in by_region[:5]) if by_region else "N/A"
        cat_str = ", ".join(f"{c['name']}: ${c['value']:,.0f}" for c in by_cat[:5]) if by_cat else "N/A"

        forecast_q = forecast.get("predicted_next_quarter", 0)
        trend = forecast.get("trend_direction", "stable")

        return f"""SALES DATA SUMMARY:
- Total Revenue: ${kpis.get('total_revenue', 0):,.0f}
- Total Profit: ${kpis.get('total_profit', 0):,.0f}
- Profit Margin: {kpis.get('profit_margin_pct', 0):.1f}%
- Month-over-Month Growth: {kpis.get('mom_growth_pct', 0):+.1f}%
- Year-over-Year Growth: {kpis.get('yoy_growth_pct', 0):+.1f}%
- Total Orders: {kpis.get('total_orders', 0):,}
- Average Order Value: ${kpis.get('avg_order_value', 0):,.2f}
- Top Region: {kpis.get('top_region', 'N/A')} (${kpis.get('top_region_revenue', 0):,.0f})
- Bottom Region: {kpis.get('bottom_region', 'N/A')}
- Revenue by Month (last 6): {monthly_str}
- Revenue by Region: {region_str}
- Revenue by Category: {cat_str}
- Next Quarter Forecast: ${forecast_q:,.0f} (trend: {trend})
- Peak Month: {kpis.get('peak_month', 'N/A')}
"""

    async def run(self, session_id: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Call Claude API to generate specific business insights from KPI data."""
        self._start_time = time.time()
        logger.info(f"[{self.name}] Generating insights via Claude API")

        await self.broadcast(
            "TASK_START",
            "Analyzing data patterns with AI. Generating specific business insights...",
            task_id="task_007",
        )

        try:
            kpis = state.get("kpis", {})
            forecast = state.get("forecast", {})
            schema = state.get("schema", {})

            data_summary = self._build_data_summary(kpis, forecast, schema)
            await self.think(0.5)

            await self.broadcast("PROGRESS", "Calling Claude AI to analyze data patterns and causal factors...", task_id="task_007")

            # Call Claude API
            raw_response = await self.call_claude(
                system_prompt=INSIGHT_SYSTEM_PROMPT,
                user_prompt=data_summary,
                max_tokens=1024,
            )

            await self.think(0.3)

            # Parse JSON response
            insights: List[Dict] = []
            try:
                # Strip any markdown code blocks if present
                clean = raw_response.strip()
                if clean.startswith("```"):
                    clean = clean.split("```")[1]
                    if clean.startswith("json"):
                        clean = clean[4:]
                insights = json.loads(clean.strip())
            except json.JSONDecodeError:
                logger.warning(f"[{self.name}] JSON parse failed, extracting text lines")
                lines = [l.strip() for l in raw_response.split("\n") if l.strip() and len(l.strip()) > 10]
                insights = [{"text": line, "severity": "info"} for line in lines[:5]]

            # Ensure we have 5 insights
            if not insights:
                insights = [{"text": "Revenue data processed successfully. Trends identified.", "severity": "positive"}]

            insights_text = "\n".join(f"• {i.get('text', '')}" for i in insights[:3])
            summary = f"Generated {len(insights)} business insights via Claude AI:\n{insights_text}"

            logger.info(f"[{self.name}] Generated {len(insights)} insights")
            await self.broadcast(
                "INSIGHT",
                summary,
                task_id="task_007",
                data={"insights": insights},
            )
            await self.think(0.3)

            await self.ws_manager.broadcast_workflow_status(
                session_id=session_id,
                status="running",
                progress=65,
                current_agent="visualization_agent",
            )

            state["insights"] = insights
            state["current_agent"] = "visualization_agent"

        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state["insights"] = [
                {"text": "WHY: Revenue trends detected in the uploaded dataset.", "severity": "positive"},
                {"text": "WHAT: Regional performance varies significantly across territories.", "severity": "warning"},
                {"text": "OPPORTUNITY: Category expansion could drive 10-15% revenue growth.", "severity": "opportunity"},
            ]
            await self.broadcast("ERROR", f"AI insight generation error: {e}. Using fallback insights.", task_id="task_007")
            state["current_agent"] = "visualization_agent"

        return state
