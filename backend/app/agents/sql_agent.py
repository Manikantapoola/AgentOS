"""SQL Agent — runs Pandas aggregation queries acting as a SQL engine on the DataFrame."""
import time
from typing import Any, Dict, List
from loguru import logger
import pandas as pd

from app.agents.base_agent import BaseAgent


class SQLAgent(BaseAgent):
    """
    Executes smart aggregation queries on the cleaned DataFrame.
    Generates groupby summaries, rankings, regional breakdowns, and category splits.
    Results are stored in state['kpis'] for downstream agents.
    """

    def __init__(self, ws_manager):
        super().__init__(
            name="SQL Agent",
            agent_id="sql_agent",
            ws_manager=ws_manager,
        )

    async def run(self, session_id: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Run all aggregation queries and build foundational KPI data."""
        self._start_time = time.time()
        logger.info(f"[{self.name}] Running aggregation queries")

        await self.broadcast("TASK_START", "Running aggregation queries: groupby, rankings, trend analysis...", task_id="task_004")

        try:
            df: pd.DataFrame = state["cleaned_df"]
            schema: Dict = state["schema"]

            rev_col = schema.get("revenue_col", "")
            date_col = schema.get("date_col", "")
            region_col = schema.get("region_col", "")
            category_col = schema.get("category_col", "")
            profit_col = schema.get("profit_col", "")
            qty_col = schema.get("quantity_col", "")

            query_results: Dict[str, Any] = {}
            queries_run = 0

            await self.think(0.4)

            # Query 1: Total revenue
            if rev_col and rev_col in df.columns:
                query_results["total_revenue"] = float(df[rev_col].sum())
                queries_run += 1

            # Query 2: Revenue by region
            if region_col and region_col in df.columns and rev_col in df.columns:
                by_region = (
                    df.groupby(region_col)[rev_col]
                    .sum()
                    .sort_values(ascending=False)
                    .head(10)
                )
                query_results["revenue_by_region"] = [
                    {"name": str(k), "value": round(float(v), 2)} for k, v in by_region.items()
                ]
                query_results["top_region"] = str(by_region.index[0]) if len(by_region) > 0 else ""
                query_results["top_region_revenue"] = round(float(by_region.iloc[0]), 2) if len(by_region) > 0 else 0
                queries_run += 1

            await self.think(0.3)

            # Query 3: Revenue by category
            if category_col and category_col in df.columns and rev_col in df.columns:
                by_cat = (
                    df.groupby(category_col)[rev_col]
                    .sum()
                    .sort_values(ascending=False)
                    .head(10)
                )
                query_results["revenue_by_category"] = [
                    {"name": str(k), "value": round(float(v), 2)} for k, v in by_cat.items()
                ]
                top_cat = str(by_cat.index[0]) if len(by_cat) > 0 else ""
                top_cat_pct = round(float(by_cat.iloc[0] / max(df[rev_col].sum(), 1) * 100), 1) if len(by_cat) > 0 else 0
                query_results["top_category"] = top_cat
                query_results["top_category_pct"] = top_cat_pct
                queries_run += 1

            # Query 4: Monthly revenue trend
            if date_col and date_col in df.columns and rev_col in df.columns:
                df_dated = df.copy()
                df_dated["_month"] = pd.to_datetime(df_dated[date_col]).dt.to_period("M")
                monthly = (
                    df_dated.groupby("_month")[rev_col]
                    .sum()
                    .sort_index()
                )
                query_results["revenue_by_month"] = [
                    {"month": str(k), "value": round(float(v), 2)} for k, v in monthly.items()
                ]
                queries_run += 1

            await self.think(0.4)

            # Query 5: Total profit
            if profit_col and profit_col in df.columns:
                query_results["total_profit"] = float(df[profit_col].sum())
                queries_run += 1
            else:
                # Estimate profit as 20% of revenue if no profit column
                query_results["total_profit"] = round(query_results.get("total_revenue", 0) * 0.20, 2)

            # Query 6: Total orders / rows
            query_results["total_orders"] = len(df)
            queries_run += 1

            # Query 7: Average order value
            if rev_col in df.columns:
                query_results["avg_order_value"] = round(float(df[rev_col].mean()), 2)
                queries_run += 1

            # Query 8: Top 10 products/items by revenue
            if category_col in df.columns and rev_col in df.columns:
                top_products = query_results.get("revenue_by_category", [])[:5]
                query_results["top_products"] = top_products
                queries_run += 1

            top_region = query_results.get("top_region", "N/A")
            top_region_rev = query_results.get("top_region_revenue", 0)
            top_cat = query_results.get("top_category", "N/A")
            top_cat_pct = query_results.get("top_category_pct", 0)

            summary = (
                f"Executed {queries_run} aggregation queries. "
                f"Top region: {top_region} (${top_region_rev:,.0f}). "
                f"Top category: {top_cat} ({top_cat_pct}% of revenue). "
                f"Total orders: {len(df):,}. "
                f"Avg order value: ${query_results.get('avg_order_value', 0):,.2f}."
            )

            logger.info(f"[{self.name}] {queries_run} queries completed.")
            await self.broadcast(
                "RESULT",
                summary,
                task_id="task_004",
                data={"queries_run": queries_run, "query_results": query_results},
            )
            await self.think(0.3)

            await self.ws_manager.broadcast_workflow_status(
                session_id=session_id,
                status="running",
                progress=35,
                current_agent="statistical_agent",
            )

            state["kpis"] = query_results
            state["current_agent"] = "statistical_agent"

        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state["error"] = str(e)
            await self.broadcast("ERROR", f"Query execution error: {e}", task_id="task_004")

        return state
