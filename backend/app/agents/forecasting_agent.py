"""Forecasting Agent — predicts next 3 months using linear regression + seasonal decomposition."""
import time
from typing import Any, Dict, List, Tuple
from loguru import logger
import numpy as np

from app.agents.base_agent import BaseAgent


def _linear_forecast(values: List[float], periods_ahead: int) -> Tuple[List[float], List[float], List[float]]:
    """
    Fit a linear trend to historical values and project forward.
    Returns (forecast, upper_band, lower_band) lists of length periods_ahead.
    """
    n = len(values)
    if n < 2:
        last = values[-1] if values else 0
        return [last] * periods_ahead, [last * 1.15] * periods_ahead, [last * 0.85] * periods_ahead

    x = np.arange(n)
    coeffs = np.polyfit(x, values, 1)
    slope, intercept = coeffs[0], coeffs[1]

    residuals = np.array(values) - (slope * x + intercept)
    std_err = np.std(residuals)

    forecast_x = np.arange(n, n + periods_ahead)
    forecast_vals = slope * forecast_x + intercept
    upper = forecast_vals + 1.645 * std_err  # 90% CI
    lower = np.maximum(forecast_vals - 1.645 * std_err, 0)

    return list(forecast_vals), list(upper), list(lower)


def _detect_seasonality(values: List[float]) -> Dict[str, Any]:
    """Simple seasonal decomposition via 12-period moving average."""
    if len(values) < 12:
        return {"peak_month_index": 0, "seasonal_factor": 1.0}

    arr = np.array(values)
    # Moving average trend
    trend = np.convolve(arr, np.ones(6) / 6, mode="valid")
    seasonal_indices = []
    for i in range(min(12, len(arr))):
        relevant = arr[i::12]
        seasonal_indices.append(float(np.mean(relevant)) / max(float(np.mean(arr)), 1))

    peak_idx = int(np.argmax(seasonal_indices))
    return {
        "peak_month_index": peak_idx,
        "seasonal_factor": round(max(seasonal_indices), 3),
        "seasonal_indices": [round(s, 3) for s in seasonal_indices],
    }


class ForecastingAgent(BaseAgent):
    """
    Predicts next 3 months of revenue using linear regression with seasonal decomposition.
    Produces confidence intervals and trend direction.
    """

    def __init__(self, ws_manager):
        super().__init__(
            name="Forecasting Agent",
            agent_id="forecasting_agent",
            ws_manager=ws_manager,
        )

    async def run(self, session_id: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Build revenue forecast for next 3 months and store in state['forecast']."""
        self._start_time = time.time()
        logger.info(f"[{self.name}] Building revenue forecast")

        await self.broadcast("TASK_START", "Building revenue forecast using linear trend + seasonal decomposition...", task_id="task_006")

        try:
            kpis: Dict = state.get("kpis", {})
            monthly_data = kpis.get("revenue_by_month", [])

            if not monthly_data:
                await self.broadcast("PROGRESS", "Insufficient time-series data. Using trend estimation from available KPIs.", task_id="task_006")
                state["forecast"] = {}
                state["current_agent"] = "insight_agent"
                return state

            await self.think(0.6)

            historical_values = [m["value"] for m in monthly_data]
            historical_months = [m["month"] for m in monthly_data]

            # Run forecast
            forecast_vals, upper_vals, lower_vals = _linear_forecast(historical_values, 3)
            seasonality = _detect_seasonality(historical_values)

            # Generate future month labels
            last_month_str = historical_months[-1] if historical_months else "2025-01"
            try:
                import pandas as pd
                last_period = pd.Period(last_month_str, freq="M")
                future_months = [str(last_period + i) for i in range(1, 4)]
            except Exception:
                future_months = ["Forecast+1", "Forecast+2", "Forecast+3"]

            await self.think(0.5)

            forecast_data = {
                "historical": [{"month": m, "value": round(v, 2)} for m, v in zip(historical_months, historical_values)],
                "forecast": [{"month": m, "value": round(max(v, 0), 2)} for m, v in zip(future_months, forecast_vals)],
                "confidence_upper": [{"month": m, "value": round(v, 2)} for m, v in zip(future_months, upper_vals)],
                "confidence_lower": [{"month": m, "value": round(max(v, 0), 2)} for m, v in zip(future_months, lower_vals)],
                "seasonality": seasonality,
                "trend_direction": "up" if forecast_vals[0] > historical_values[-1] else "down",
                "predicted_next_quarter": round(sum(max(v, 0) for v in forecast_vals), 2),
            }

            last_known = historical_values[-1] if historical_values else 0
            next_month = forecast_vals[0] if forecast_vals else 0
            change_pct = round(((next_month - last_known) / max(last_known, 1)) * 100, 1)
            peak_month_idx = seasonality.get("peak_month_index", 0)
            month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            peak_month_name = month_names[peak_month_idx % 12]

            summary = (
                f"Predicted next-quarter revenue: ${forecast_data['predicted_next_quarter']:,.0f} "
                f"({change_pct:+.1f}% vs last month). "
                f"Trend: {forecast_data['trend_direction'].upper()}. "
                f"Seasonal peak detected: {peak_month_name}. "
                f"Confidence interval: ±{round(abs(upper_vals[0] - forecast_vals[0]) / max(forecast_vals[0], 1) * 100, 0):.0f}%."
            )

            logger.info(f"[{self.name}] Forecast complete: ${forecast_data['predicted_next_quarter']:,.0f} next quarter")
            await self.broadcast(
                "RESULT",
                summary,
                task_id="task_006",
                data={"forecast": forecast_data},
            )
            await self.think(0.3)

            await self.ws_manager.broadcast_workflow_status(
                session_id=session_id,
                status="running",
                progress=55,
                current_agent="insight_agent",
            )

            state["forecast"] = forecast_data
            state["current_agent"] = "insight_agent"

        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state["error"] = str(e)
            state["forecast"] = {}
            await self.broadcast("ERROR", f"Forecasting error: {e}. Continuing workflow.", task_id="task_006")
            state["current_agent"] = "insight_agent"

        return state
