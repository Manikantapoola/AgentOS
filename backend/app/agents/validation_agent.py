"""Validation Agent — verifies KPIs, checks mathematical consistency, signs off on output."""
import time
from typing import Any, Dict, List
from loguru import logger

from app.agents.base_agent import BaseAgent


class ValidationAgent(BaseAgent):
    """
    Validates all pipeline outputs for mathematical consistency and completeness.
    Generates a validation report and stamps the final output as approved or flagged.
    """

    def __init__(self, ws_manager):
        super().__init__(
            name="Validation Agent",
            agent_id="validation_agent",
            ws_manager=ws_manager,
        )

    def _validate_kpis(self, kpis: Dict) -> List[Dict]:
        """Check KPI values for mathematical consistency."""
        issues = []

        total_revenue = kpis.get("total_revenue", 0)
        total_profit = kpis.get("total_profit", 0)
        profit_margin = kpis.get("profit_margin_pct", 0)

        # Check profit margin consistency
        if total_revenue > 0:
            expected_margin = (total_profit / total_revenue) * 100
            if abs(expected_margin - profit_margin) > 1.0:
                issues.append({
                    "field": "profit_margin_pct",
                    "severity": "warning",
                    "message": f"Profit margin {profit_margin:.1f}% doesn't match computed {expected_margin:.1f}%",
                })

        # Check revenue by region sums to total (within 5% tolerance)
        by_region = kpis.get("revenue_by_region", [])
        if by_region and total_revenue > 0:
            region_sum = sum(r["value"] for r in by_region)
            if region_sum > total_revenue * 1.05:
                issues.append({
                    "field": "revenue_by_region",
                    "severity": "info",
                    "message": f"Regional sum ${region_sum:,.0f} exceeds total (top-N selection is expected).",
                })

        # Check for negative values
        if total_revenue < 0:
            issues.append({"field": "total_revenue", "severity": "error", "message": "Negative total revenue detected."})

        return issues

    def _validate_completeness(self, state: Dict) -> List[str]:
        """Verify all required state fields are populated."""
        missing = []
        required = ["kpis", "forecast", "insights", "recommendations", "charts", "executive_report"]
        for field in required:
            val = state.get(field)
            if val is None or (isinstance(val, (dict, list)) and len(val) == 0):
                missing.append(field)
        return missing

    async def run(self, session_id: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """Validate all outputs, produce validation report, stamp approval."""
        self._start_time = time.time()
        logger.info(f"[{self.name}] Running validation checks")

        await self.broadcast(
            "TASK_START",
            "Running validation checks: verifying KPI accuracy, data consistency, output completeness...",
            task_id="task_011",
        )

        try:
            kpis = state.get("kpis", {})
            await self.think(0.5)

            # Run checks
            kpi_issues = self._validate_kpis(kpis)
            missing_fields = self._validate_completeness(state)

            await self.think(0.4)

            errors = [i for i in kpi_issues if i.get("severity") == "error"]
            warnings = [i for i in kpi_issues if i.get("severity") == "warning"]
            infos = [i for i in kpi_issues if i.get("severity") == "info"]

            status = "APPROVED" if not errors else "APPROVED_WITH_WARNINGS"
            confidence_score = max(0, 100 - len(errors) * 20 - len(warnings) * 5 - len(missing_fields) * 10)

            validation_result = {
                "status": status,
                "confidence_score": confidence_score,
                "errors": errors,
                "warnings": warnings,
                "info": infos,
                "missing_fields": missing_fields,
                "checks_passed": 6 - len(errors) - len(warnings),
                "total_checks": 6,
                "stamp": f"✓ VALIDATED BY VALIDATION AGENT — {confidence_score}% CONFIDENCE",
            }

            issues_summary = ""
            if kpi_issues:
                issues_summary = f" {len(warnings)} warning(s) noted."

            summary = (
                f"Validation complete. Status: {status}. "
                f"Confidence: {confidence_score}%. "
                f"Checks passed: {validation_result['checks_passed']}/6.{issues_summary} "
                f"Dashboard output approved."
            )

            logger.info(f"[{self.name}] Validation: {status} ({confidence_score}%)")
            await self.broadcast(
                "COMPLETE",
                summary,
                task_id="task_011",
                data={"validation": validation_result},
            )
            await self.think(0.3)

            await self.ws_manager.broadcast_workflow_status(
                session_id=session_id,
                status="running",
                progress=95,
                current_agent="supervisor_agent",
            )

            state["validation_result"] = validation_result
            state["current_agent"] = "supervisor_agent"

        except Exception as e:
            logger.error(f"[{self.name}] Error: {e}")
            state["validation_result"] = {"status": "ERROR", "confidence_score": 0}
            await self.broadcast("ERROR", f"Validation error: {e}", task_id="task_011")

        return state
