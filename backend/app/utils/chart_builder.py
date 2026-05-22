"""Chart configuration builder utilities for generating Recharts-compatible JSON."""
from typing import Dict, List, Any


def build_line_chart(data: List[Dict], x_key: str, y_key: str, title: str, color: str = "#00D4FF") -> Dict:
    """Build a Recharts line chart configuration."""
    return {
        "type": "line",
        "title": title,
        "data": data,
        "config": {
            "xKey": x_key,
            "yKey": y_key,
            "color": color,
            "gradient": True,
            "smooth": True,
        },
    }


def build_bar_chart(data: List[Dict], x_key: str, y_key: str, title: str, colors: List[str] = None) -> Dict:
    """Build a Recharts bar chart configuration."""
    return {
        "type": "bar",
        "title": title,
        "data": data,
        "config": {
            "xKey": x_key,
            "yKey": y_key,
            "colors": colors or ["#7C3AED", "#00D4FF", "#10B981", "#F59E0B", "#EF4444"],
        },
    }


def build_donut_chart(data: List[Dict], name_key: str, value_key: str, title: str) -> Dict:
    """Build a Recharts pie/donut chart configuration."""
    return {
        "type": "donut",
        "title": title,
        "data": data,
        "config": {
            "nameKey": name_key,
            "valueKey": value_key,
            "colors": ["#00D4FF", "#7C3AED", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6"],
            "innerRadius": "60%",
        },
    }


def build_forecast_chart(historical: List[Dict], forecast: List[Dict],
                          upper: List[Dict], lower: List[Dict], title: str = "Revenue Forecast") -> Dict:
    """Build a combined historical + forecast chart with confidence bands."""
    combined = []
    for h in historical[-12:]:
        combined.append({"month": h.get("month"), "actual": h.get("value"), "forecast": None, "upper": None, "lower": None})
    for i, f in enumerate(forecast):
        combined.append({
            "month": f.get("month"),
            "actual": None,
            "forecast": f.get("value"),
            "upper": upper[i]["value"] if i < len(upper) else None,
            "lower": lower[i]["value"] if i < len(lower) else None,
        })
    return {
        "type": "forecast_line",
        "title": title,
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
