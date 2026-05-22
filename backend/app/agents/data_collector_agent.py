"""Data Collector Agent — reads uploaded Excel/CSV and auto-detects schema columns."""
import time
from typing import Any, Dict, List
from loguru import logger
import pandas as pd

from app.agents.base_agent import BaseAgent


COLUMN_KEYWORDS = {
    "date": ["date", "order", "time", "period", "month", "year", "day", "created", "timestamp"],
    "revenue": ["sales", "revenue", "amount", "total", "income", "price", "value", "turnover"],
    "profit": ["profit", "margin", "net", "earnings", "gain", "ebit"],
    "region": ["region", "state", "territory", "location", "area", "zone", "country", "city"],
    "category": ["category", "product", "type", "item", "segment", "department", "group", "sku"],
    "customer": ["customer", "client", "account", "buyer", "user", "member"],
    "quantity": ["quantity", "qty", "units", "count", "volume", "sold"],
}


def _detect_column(columns: List[str], col_type: str) -> str:
    """Find the most likely column name matching a given type by keyword scanning."""
    keywords = COLUMN_KEYWORDS.get(col_type, [])
    cols_lower = {c.lower(): c for c in columns}

    for kw in keywords:
        for col_lower, col_orig in cols_lower.items():
            if kw in col_lower:
                return col_orig
    return ""


class DataCollectorAgent(BaseAgent):
    """
    Reads the uploaded Excel or CSV file, detects column schema automatically,
    and populates the shared state with the raw DataFrame and detected schema.
    """

    def __init__(self, ws_manager):
        super().__init__(
            name="Data Collector Agent",
            agent_id="data_collector_agent",
            ws_manager=ws_manager,
        )

    async def run(self, session_id: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Read file, detect schema, populate state['raw_df'] and state['schema']."""
        self._start_time = time.time()
        logger.info(f"[{self.name}] Reading file: {state.get('file_path')}")

        await self.broadcast("TASK_START", "Reading uploaded file and detecting data schema...", task_id="task_002")

        try:
            file_path = state["file_path"]

            if file_path.endswith(".csv"):
                df = pd.read_csv(file_path)
            else:
                df = pd.read_excel(file_path, engine="openpyxl")

            await self.think(0.6)

            rows, cols = df.shape
            columns = list(df.columns)

            schema = {
                "date_col": _detect_column(columns, "date"),
                "revenue_col": _detect_column(columns, "revenue"),
                "profit_col": _detect_column(columns, "profit"),
                "region_col": _detect_column(columns, "region"),
                "category_col": _detect_column(columns, "category"),
                "customer_col": _detect_column(columns, "customer"),
                "quantity_col": _detect_column(columns, "quantity"),
                "all_columns": columns,
                "numeric_columns": list(df.select_dtypes(include=["number"]).columns),
                "row_count": rows,
                "col_count": cols,
            }

            # Fallback: use first numeric column as revenue if not detected
            if not schema["revenue_col"] and schema["numeric_columns"]:
                schema["revenue_col"] = schema["numeric_columns"][0]
                logger.warning(f"Revenue column not found by keyword. Using '{schema['revenue_col']}' as fallback.")

            # Fallback: find first date-like column
            if not schema["date_col"]:
                for col in df.columns:
                    try:
                        pd.to_datetime(df[col].dropna().head(5))
                        schema["date_col"] = col
                        break
                    except Exception:
                        continue

            detected_summary = (
                f"Detected {rows:,} rows × {cols} columns. "
                f"Found: date='{schema['date_col']}', "
                f"revenue='{schema['revenue_col']}', "
                f"region='{schema['region_col']}', "
                f"category='{schema['category_col']}'."
            )

            logger.info(f"[{self.name}] Schema detected: {schema}")
            await self.broadcast(
                "RESULT",
                detected_summary,
                task_id="task_002",
                data={"schema": schema, "rows": rows, "columns": cols},
            )
            await self.think(0.3)

            await self.ws_manager.broadcast_workflow_status(
                session_id=session_id,
                status="running",
                progress=15,
                current_agent="data_cleaning_agent",
            )

            state["raw_df"] = df
            state["schema"] = schema
            state["current_agent"] = "data_cleaning_agent"

        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state["error"] = str(e)
            await self.broadcast("ERROR", f"Failed to read file: {e}", task_id="task_002")

        return state
