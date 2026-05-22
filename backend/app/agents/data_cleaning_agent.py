"""Data Cleaning Agent — removes duplicates, fixes nulls, normalizes dates, reports quality score."""
import time
from typing import Any, Dict
from loguru import logger
import pandas as pd
import numpy as np

from app.agents.base_agent import BaseAgent


class DataCleaningAgent(BaseAgent):
    """
    Cleans the raw DataFrame: deduplication, null handling, date parsing,
    type normalization. Computes and broadcasts a data quality score.
    """

    def __init__(self, ws_manager):
        super().__init__(
            name="Data Cleaning Agent",
            agent_id="data_cleaning_agent",
            ws_manager=ws_manager,
        )

    async def run(self, session_id: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Clean data and compute quality score, updating state['cleaned_df']."""
        self._start_time = time.time()
        logger.info(f"[{self.name}] Starting data cleaning")

        await self.broadcast("TASK_START", "Scanning data for quality issues: duplicates, nulls, format errors...", task_id="task_003")

        try:
            df = state["raw_df"].copy()
            schema = state["schema"]
            original_rows = len(df)

            # Step 1: Remove duplicate rows
            dupes = df.duplicated().sum()
            df = df.drop_duplicates()
            await self.think(0.4)

            # Step 2: Fix null values
            null_counts = df.isnull().sum()
            total_nulls = int(null_counts.sum())

            for col in df.select_dtypes(include=["number"]).columns:
                df[col] = df[col].fillna(df[col].median())

            for col in df.select_dtypes(include=["object"]).columns:
                df[col] = df[col].fillna("Unknown")

            await self.think(0.3)

            # Step 3: Parse date column
            date_col = schema.get("date_col", "")
            if date_col and date_col in df.columns:
                try:
                    df[date_col] = pd.to_datetime(df[date_col], infer_datetime_format=True, errors="coerce")
                    invalid_dates = df[date_col].isnull().sum()
                    if invalid_dates > 0:
                        df = df[df[date_col].notna()]
                        logger.warning(f"Dropped {invalid_dates} rows with unparseable dates.")
                except Exception as e:
                    logger.warning(f"Date parse failed for '{date_col}': {e}")

            await self.think(0.3)

            # Step 4: Normalize revenue column to float
            rev_col = schema.get("revenue_col", "")
            if rev_col and rev_col in df.columns:
                df[rev_col] = pd.to_numeric(df[rev_col], errors="coerce").fillna(0.0)

            # Step 5: Compute quality score
            final_rows = len(df)
            rows_removed = original_rows - final_rows
            completeness = 1.0 - (df.isnull().sum().sum() / max(df.size, 1))
            quality_score = round(min(100.0, completeness * 100 * (final_rows / max(original_rows, 1))), 1)

            summary = (
                f"Removed {dupes:,} duplicate rows. "
                f"Fixed {total_nulls:,} null values. "
                f"Removed {rows_removed - dupes:,} invalid-date rows. "
                f"Data quality score: {quality_score}%. "
                f"Clean dataset: {final_rows:,} rows ready for analysis."
            )

            logger.info(f"[{self.name}] Cleaning complete. Quality: {quality_score}%")
            await self.broadcast(
                "RESULT",
                summary,
                task_id="task_003",
                data={
                    "original_rows": original_rows,
                    "clean_rows": final_rows,
                    "duplicates_removed": int(dupes),
                    "nulls_fixed": total_nulls,
                    "quality_score": quality_score,
                },
            )
            await self.think(0.3)

            await self.ws_manager.broadcast_workflow_status(
                session_id=session_id,
                status="running",
                progress=25,
                current_agent="sql_agent",
            )

            state["cleaned_df"] = df
            state["current_agent"] = "sql_agent"

        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state["cleaned_df"] = state.get("raw_df", pd.DataFrame())
            state["error"] = str(e)
            await self.broadcast("ERROR", f"Cleaning encountered an error: {e}. Proceeding with raw data.", task_id="task_003")

        return state
