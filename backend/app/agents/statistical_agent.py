"""Statistical Agent — computes full KPI suite: growth %, MoM trends, YoY comparisons."""
import time
from typing import Any, Dict, List
from loguru import logger
import pandas as pd
import numpy as np

from app.agents.base_agent import BaseAgent


class StatisticalAgent(BaseAgent):
    """
    Computes all business KPIs from the cleaned data and SQL query results.
    Calculates MoM growth, YoY trends, regional performance, and key metrics.
    """

    def __init__(self, ws_manager):
        super().__init__(
            name="Statistical Agent",
            agent_id="statistical_agent",
            ws_manager=ws_manager,
        )

    async def run(self, session_id: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate statistical KPIs and enrich the kpis dict in state."""
        self._start_time = time.time()
        logger.info(f"[{self.name}] Computing KPIs")

        await self.broadcast("TASK_START", "Calculating KPIs: MoM growth, YoY trends, profit margins, regional performance...", task_id="task_005")

        try:
            df: pd.DataFrame = state["cleaned_df"]
            schema: Dict = state["schema"]
            kpis: Dict = state.get("kpis", {})

            rev_col = schema.get("revenue_col", "")
            date_col = schema.get("date_col", "")
            region_col = schema.get("region_col", "")

            await self.think(0.5)

            # Month-over-Month growth
            monthly_data = kpis.get("revenue_by_month", [])
            mom_growth = 0.0
            yoy_growth = 0.0

            if len(monthly_data) >= 2:
                last = monthly_data[-1]["value"]
                prev = monthly_data[-2]["value"]
                mom_growth = round(((last - prev) / max(prev, 1)) * 100, 1) if prev > 0 else 0.0
                kpis["mom_growth_pct"] = mom_growth

            # Year-over-Year growth (compare last 12 months vs prior 12 months)
            if len(monthly_data) >= 24:
                last_12 = sum(m["value"] for m in monthly_data[-12:])
                prior_12 = sum(m["value"] for m in monthly_data[-24:-12])
                yoy_growth = round(((last_12 - prior_12) / max(prior_12, 1)) * 100, 1)
                kpis["yoy_growth_pct"] = yoy_growth
            elif len(monthly_data) >= 2:
                first_half = sum(m["value"] for m in monthly_data[: len(monthly_data) // 2])
                second_half = sum(m["value"] for m in monthly_data[len(monthly_data) // 2 :])
                yoy_growth = round(((second_half - first_half) / max(first_half, 1)) * 100, 1)
                kpis["yoy_growth_pct"] = yoy_growth

            await self.think(0.4)

            # Profit margin
            total_rev = kpis.get("total_revenue", 0)
            total_profit = kpis.get("total_profit", total_rev * 0.20)
            profit_margin = round((total_profit / max(total_rev, 1)) * 100, 1)
            kpis["profit_margin_pct"] = profit_margin

            # Revenue growth rate (compound)
            if len(monthly_data) >= 3:
                values = [m["value"] for m in monthly_data if m["value"] > 0]
                if len(values) >= 2:
                    cagr = ((values[-1] / values[0]) ** (1 / max(len(values) - 1, 1)) - 1) * 100
                    kpis["revenue_cagr"] = round(cagr, 2)

            # Performance vs average
            if monthly_data:
                avg_monthly = np.mean([m["value"] for m in monthly_data])
                kpis["avg_monthly_revenue"] = round(float(avg_monthly), 2)
                kpis["peak_month"] = max(monthly_data, key=lambda x: x["value"])["month"] if monthly_data else ""
                kpis["lowest_month"] = min(monthly_data, key=lambda x: x["value"])["month"] if monthly_data else ""

            # Regional spread
            by_region = kpis.get("revenue_by_region", [])
            if len(by_region) >= 2:
                vals = [r["value"] for r in by_region]
                kpis["regional_std_dev"] = round(float(np.std(vals)), 2)
                kpis["bottom_region"] = by_region[-1]["name"] if by_region else ""

            # Use primary growth stat
            growth_pct = mom_growth if mom_growth != 0 else yoy_growth
            kpis["growth_pct"] = growth_pct

            kpis_computed = len([k for k in kpis if k not in ["revenue_by_month", "revenue_by_region", "revenue_by_category", "top_products"]])

            summary = (
                f"Computed {kpis_computed} KPIs. "
                f"Total Revenue: ${total_rev:,.0f}. "
                f"Profit Margin: {profit_margin}%. "
                f"MoM Growth: {mom_growth:+.1f}%. "
                f"YoY Growth: {yoy_growth:+.1f}%."
            )

            logger.info(f"[{self.name}] KPI computation complete: {kpis_computed} metrics")
            await self.broadcast(
                "RESULT",
                summary,
                task_id="task_005",
                data={"kpis_count": kpis_computed, "kpis": kpis},
            )

            await self.ws_manager.broadcast_kpi_update(session_id=session_id, kpis=kpis)
            await self.think(0.3)

            await self.ws_manager.broadcast_workflow_status(
                session_id=session_id,
                status="running",
                progress=45,
                current_agent="forecasting_agent",
            )

            state["kpis"] = kpis
            state["current_agent"] = "forecasting_agent"

        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state["error"] = str(e)
            await self.broadcast("ERROR", f"Statistical analysis error: {e}", task_id="task_005")

        return state
