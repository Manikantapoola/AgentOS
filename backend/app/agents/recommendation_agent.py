"""Recommendation Agent — uses Claude API to generate 3-5 specific business actions with ROI."""
import time
import json
from typing import Any, Dict, List
from loguru import logger

from app.agents.base_agent import BaseAgent


RECOMMENDATION_SYSTEM_PROMPT = """You are a senior management consultant generating specific business recommendations.
Based on the sales data and insights provided, generate exactly 4 specific, actionable recommendations.

Each recommendation must be concrete (not vague), reference actual numbers where possible, and include realistic estimates.

Return ONLY a JSON array with this exact structure:
[
  {
    "action": "specific action to take (1-2 sentences)",
    "expected_impact_pct": 12.5,
    "confidence_pct": 78.0,
    "priority": "High",
    "estimated_roi": "$X over Y months"
  },
  ...
]

Priority must be: "High", "Medium", or "Low".
Do NOT include any text outside the JSON array."""


class RecommendationAgent(BaseAgent):
    """
    Calls the Claude API with KPIs and insights to generate 3-5 specific
    business recommendations with expected impact percentages and ROI estimates.
    """

    def __init__(self, ws_manager):
        super().__init__(
            name="Recommendation Agent",
            agent_id="recommendation_agent",
            ws_manager=ws_manager,
        )

    def _build_prompt(self, kpis: Dict, insights: List) -> str:
        """Construct the Claude prompt with data context."""
        insights_text = "\n".join(f"- {i.get('text', i) if isinstance(i, dict) else i}" for i in insights[:5])
        by_region = kpis.get("revenue_by_region", [])
        bottom_regions = by_region[-2:] if len(by_region) >= 2 else by_region

        return f"""BUSINESS PERFORMANCE DATA:
- Total Revenue: ${kpis.get('total_revenue', 0):,.0f}
- Profit Margin: {kpis.get('profit_margin_pct', 0):.1f}%
- MoM Growth: {kpis.get('mom_growth_pct', 0):+.1f}%
- YoY Growth: {kpis.get('yoy_growth_pct', 0):+.1f}%
- Top Region: {kpis.get('top_region', 'N/A')} (${kpis.get('top_region_revenue', 0):,.0f})
- Underperforming Regions: {', '.join(r['name'] for r in bottom_regions)}
- Average Order Value: ${kpis.get('avg_order_value', 0):,.2f}
- Peak Month: {kpis.get('peak_month', 'N/A')}

KEY INSIGHTS FROM DATA:
{insights_text}

Generate 4 specific, high-impact recommendations based on this data."""

    async def run(self, session_id: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Call Claude API to generate data-driven business recommendations."""
        self._start_time = time.time()
        logger.info(f"[{self.name}] Generating recommendations via Claude API")

        await self.broadcast(
            "TASK_START",
            "Analyzing KPIs and insights. Generating 4 specific business recommendations with expected ROI...",
            task_id="task_009",
        )

        try:
            kpis = state.get("kpis", {})
            insights = state.get("insights", [])

            prompt = self._build_prompt(kpis, insights)
            await self.think(0.5)

            await self.broadcast("PROGRESS", "Consulting Claude AI for business strategy recommendations...", task_id="task_009")

            raw_response = await self.call_claude(
                system_prompt=RECOMMENDATION_SYSTEM_PROMPT,
                user_prompt=prompt,
                max_tokens=1024,
            )

            await self.think(0.3)

            # Parse JSON
            recommendations: List[Dict] = []
            try:
                clean = raw_response.strip()
                if clean.startswith("```"):
                    clean = clean.split("```")[1]
                    if clean.startswith("json"):
                        clean = clean[4:]
                recommendations = json.loads(clean.strip())
            except json.JSONDecodeError:
                logger.warning(f"[{self.name}] JSON parse failed, using fallback structure")
                recommendations = [
                    {
                        "action": "Expand sales efforts in underperforming regions with targeted campaigns.",
                        "expected_impact_pct": 12.0,
                        "confidence_pct": 72.0,
                        "priority": "High",
                        "estimated_roi": "15-20% revenue increase over 6 months",
                    },
                    {
                        "action": "Increase average order value through cross-selling top categories.",
                        "expected_impact_pct": 8.5,
                        "confidence_pct": 80.0,
                        "priority": "Medium",
                        "estimated_roi": "8-12% revenue increase over 3 months",
                    },
                ]

            # Validate structure
            validated = []
            for rec in recommendations[:5]:
                if isinstance(rec, dict) and "action" in rec:
                    validated.append({
                        "action": rec.get("action", ""),
                        "expected_impact_pct": float(rec.get("expected_impact_pct", 10.0)),
                        "confidence_pct": float(rec.get("confidence_pct", 70.0)),
                        "priority": rec.get("priority", "Medium"),
                        "estimated_roi": rec.get("estimated_roi", "TBD"),
                    })

            top_rec = validated[0]["action"][:80] + "..." if validated and len(validated[0]["action"]) > 80 else (validated[0]["action"] if validated else "")
            summary = (
                f"Generated {len(validated)} business recommendations. "
                f"Top priority: {validated[0]['priority'] if validated else 'N/A'} — {top_rec}"
            )

            logger.info(f"[{self.name}] Generated {len(validated)} recommendations")
            await self.broadcast(
                "RESULT",
                summary,
                task_id="task_009",
                data={"recommendations": validated},
            )
            await self.think(0.3)

            await self.ws_manager.broadcast_workflow_status(
                session_id=session_id,
                status="running",
                progress=82,
                current_agent="executive_agent",
            )

            state["recommendations"] = validated
            state["current_agent"] = "executive_agent"

        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state["recommendations"] = []
            await self.broadcast("ERROR", f"Recommendation generation error: {e}. Using fallback.", task_id="task_009")
            state["current_agent"] = "executive_agent"

        return state
