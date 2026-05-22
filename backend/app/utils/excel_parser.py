"""Excel/CSV parsing utilities with automatic column detection."""
from typing import Dict, List, Optional, Tuple
import pandas as pd
from loguru import logger


def load_dataframe(file_path: str) -> pd.DataFrame:
    """Load Excel or CSV file into a pandas DataFrame."""
    if file_path.endswith(".csv"):
        return pd.read_csv(file_path)
    return pd.read_excel(file_path, engine="openpyxl")


def detect_schema(df: pd.DataFrame) -> Dict[str, str]:
    """
    Auto-detect column roles by scanning column names against keyword lists.
    Returns a dict mapping role names to actual column names.
    """
    from app.agents.data_collector_agent import COLUMN_KEYWORDS, _detect_column

    columns = list(df.columns)
    schema = {}
    for role in COLUMN_KEYWORDS:
        schema[f"{role}_col"] = _detect_column(columns, role)

    schema["all_columns"] = columns
    schema["numeric_columns"] = list(df.select_dtypes(include=["number"]).columns)
    schema["row_count"] = len(df)
    schema["col_count"] = len(df.columns)
    return schema


def get_date_range(df: pd.DataFrame, date_col: str) -> Tuple[Optional[str], Optional[str]]:
    """Return the earliest and latest date in a date column."""
    if not date_col or date_col not in df.columns:
        return None, None
    try:
        dates = pd.to_datetime(df[date_col], errors="coerce").dropna()
        return str(dates.min().date()), str(dates.max().date())
    except Exception:
        return None, None


def get_summary_stats(df: pd.DataFrame, numeric_cols: List[str]) -> Dict:
    """Return descriptive statistics for numeric columns."""
    stats = {}
    for col in numeric_cols:
        if col in df.columns:
            s = df[col].describe()
            stats[col] = {
                "mean": round(float(s["mean"]), 2),
                "median": round(float(df[col].median()), 2),
                "std": round(float(s["std"]), 2),
                "min": round(float(s["min"]), 2),
                "max": round(float(s["max"]), 2),
                "sum": round(float(df[col].sum()), 2),
            }
    return stats
