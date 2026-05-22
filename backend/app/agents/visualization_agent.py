"""Visualization Agent — builds chart configurations for all dashboard panels."""
import time
from typing import Any, Dict, List
from loguru import logger

from app.agents.base_agent import BaseAgent


class VisualizationAgent(BaseAgent):
    """
    Decides which charts to render and generates JSON chart configurations
    for Recharts on the frontend. Each chart config is broadcast via WebSocket
    so charts appear progressively as the workflow completes.
    """

    def __init__(self, ws_manager):
        super().__init__(
            name="Visualization Agent",
            agent_id="visualization_agent",
            ws_manager=ws_manager,
        )

    def _build_revenue_trend_chart(self, kpis: Dict) -> Dict:
        """Line chart of monthly revenue over time."""
        data = kpis.get("revenue_by_month", [])
        return {
            "id": "revenue_trend",
            "title": "Revenue Trend",
            "type": "line",
            "data": data,
            "config": {
                "xKey": "month",
                "yKey": "value",
                "color": "#00D4FF",
                "gradient": True,
                "smooth": True,
            },
        }

    def _build_regional_chart(self, kpis: Dict) -> Dict:
        """Bar chart of revenue by region."""
        data = kpis.get("revenue_by_region", [])
        return {
            "id": "revenue_by_region",
            "title": "Revenue by Region",
            "type": "bar",
            "data": data,
            "config": {
                "xKey": "name",
                "yKey": "value",
                "colors": ["#7C3AED", "#00D4FF", "#10B981", "#F59E0B", "#EF4444"],
            },
        }

    def _build_category_donut_chart(self, kpis: Dict) -> Dict:
        """Donut chart of revenue by product category."""
        data = kpis.get("revenue_by_category", [])
        return {
            "id": "revenue_by_category",
            "title": "Revenue by Category",
            "type": "donut",
            "data": data,
            "config": {
                "nameKey": "name",
                "valueKey": "value",
                "colors": ["#00D4FF", "#7C3AED", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6"],
            },
        }

    def _build_forecast_chart(self, kpis: Dict, forecast: Dict) -> Dict:
        """Line chart with historical data + forecast + confidence bands."""
        historical = forecast.get("historical", [])[-12:]
        forecast_pts = forecast.get("forecast", [])
        upper = forecast.get("confidence_upper", [])
        lower = forecast.get("confidence_lower", [])

        combined = []
        for h in historical:
            combined.append({"month": h["month"], "actual": h["value"], "forecast": None, "upper": None, "lower": None})
        for i, f in enumerate(forecast_pts):
            combined.append({
                "month": f["month"],
                "actual": None,
                "forecast": f["value"],
                "upper": upper[i]["value"] if i < len(upper) else None,
                "lower": lower[i]["value"] if i < len(lower) else None,
            })

        return {
            "id": "forecast",
            "title": "Revenue Forecast",
            "type": "forecast_line",
            "data": combined,
            "config": {
                "xKey": "month",
                "actualKey": "actual",
                "forecastKey": "forecast",
                "upperKey": "upper",
                "lowerKey": "lower",
                "actualColor": "#00D4FF",
                "forecastColor": "#7C3AED",
                "bandColor": "#7C3AED22",
            },
        }

    def _build_top_products_chart(self, kpis: Dict) -> Dict:
        """Horizontal bar chart of top products/categories by revenue."""
        data = kpis.get("top_products", kpis.get("revenue_by_category", []))[:8]
        return {
            "id": "top_products",
            "title": "Top Products / Categories",
            "type": "horizontal_bar",
            "data": data,
            "config": {
                "xKey": "value",
                "yKey": "name",
                "color": "#10B981",
            },
        }

    async def run(self, session_id: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Build all chart configs and broadcast each one as it's ready."""
        self._start_time = time.time()
        logger.info(f"[{self.name}] Building chart configurations")

        await self.broadcast("TASK_START", "Designing dashboard visualizations — 5 charts queued for rendering...", task_id="task_008")

        try:
            kpis = state.get("kpis", {})
            forecast = state.get("forecast", {})

            charts = []
            await self.think(0.3)

            # Chart 1: Revenue Trend
            chart1 = self._build_revenue_trend_chart(kpis)
            charts.append(chart1)
            await self.ws_manager.broadcast_chart_update(session_id=session_id, chart=chart1)
            await self.broadcast("PROGRESS", "Revenue trend chart ready.", task_id="task_008")
            await self.think(0.3)

            # Chart 2: Regional Bar Chart
            if kpis.get("revenue_by_region"):
                chart2 = self._build_regional_chart(kpis)
                charts.append(chart2)
                await self.ws_manager.broadcast_chart_update(session_id=session_id, chart=chart2)
                await self.broadcast("PROGRESS", "Regional revenue chart ready.", task_id="task_008")
                await self.think(0.3)

            # Chart 3: Category Donut
            if kpis.get("revenue_by_category"):
                chart3 = self._build_category_donut_chart(kpis)
                charts.append(chart3)
                await self.ws_manager.broadcast_chart_update(session_id=session_id, chart=chart3)
                await self.broadcast("PROGRESS", "Category distribution chart ready.", task_id="task_008")
                await self.think(0.3)

            # Chart 4: Forecast
            if forecast:
                chart4 = self._build_forecast_chart(kpis, forecast)
                charts.append(chart4)
                await self.ws_manager.broadcast_chart_update(session_id=session_id, chart=chart4)
                await self.broadcast("PROGRESS", "Forecast chart with confidence bands ready.", task_id="task_008")
                await self.think(0.3)

            # Chart 5: Top Products
            chart5 = self._build_top_products_chart(kpis)
            charts.append(chart5)
            await self.ws_manager.broadcast_chart_update(session_id=session_id, chart=chart5)

            summary = f"Generated {len(charts)} dashboard charts: Revenue Trend, Regional, Category Distribution, Forecast, Top Products."

            logger.info(f"[{self.name}] {len(charts)} charts built and broadcast")
            await self.broadcast(
                "RESULT",
                summary,
                task_id="task_008",
                data={"chart_count": len(charts)},
            )
            await self.think(0.3)

            await self.ws_manager.broadcast_workflow_status(
                session_id=session_id,
                status="running",
                progress=75,
                current_agent="recommendation_agent",
            )

            state["charts"] = charts
            state["current_agent"] = "recommendation_agent"

        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state["charts"] = []
            await self.broadcast("ERROR", f"Visualization error: {e}", task_id="task_008")
            state["current_agent"] = "recommendation_agent"

        return state
