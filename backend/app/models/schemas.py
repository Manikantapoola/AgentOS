"""Pydantic models for request/response validation."""
from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional
from datetime import datetime


class AgentMessageSchema(BaseModel):
    type: str = "agent_message"
    agent_id: str
    agent_name: str
    message_type: str
    content: str
    timestamp: str
    task_id: str = ""
    duration_ms: int = 0
    data: Optional[Dict[str, Any]] = None


class WorkflowStatusResponse(BaseModel):
    session_id: str
    status: str
    current_agent: str
    progress: int  # 0-100
    messages: List[Dict[str, Any]] = []


class KPIData(BaseModel):
    total_revenue: float = 0.0
    total_profit: float = 0.0
    growth_pct: float = 0.0
    top_region: str = ""
    total_orders: int = 0
    avg_order_value: float = 0.0
    revenue_by_month: List[Dict] = []
    revenue_by_region: List[Dict] = []
    revenue_by_category: List[Dict] = []
    top_products: List[Dict] = []


class ForecastData(BaseModel):
    historical: List[Dict] = []
    forecast: List[Dict] = []
    confidence_upper: List[Dict] = []
    confidence_lower: List[Dict] = []
    trend_direction: str = "up"
    predicted_next_quarter: float = 0.0


class InsightItem(BaseModel):
    text: str
    severity: str = "info"  # positive / warning / opportunity


class RecommendationItem(BaseModel):
    action: str
    expected_impact_pct: float
    confidence_pct: float
    priority: str  # High / Medium / Low
    estimated_roi: str = ""


class ExecutiveReport(BaseModel):
    primary_issue: str = ""
    root_causes: List[str] = []
    recommended_actions: List[Dict] = []
    expected_impact: str = ""
    validation_stamp: str = ""
    generated_at: str = ""


class FullResultsResponse(BaseModel):
    session_id: str
    kpis: Dict[str, Any] = {}
    forecast: Dict[str, Any] = {}
    insights: List[Dict] = []
    recommendations: List[Dict] = []
    charts: List[Dict] = []
    executive_report: Dict[str, Any] = {}
    status: str = "complete"


class CopilotRequest(BaseModel):
    session_id: str
    message: str


class CopilotResponse(BaseModel):
    response: str
    session_id: str
    timestamp: str


class UploadResponse(BaseModel):
    session_id: str
    filename: str
    rows: int
    columns: int
    message: str


class WorkflowState(BaseModel):
    session_id: str = ""
    file_path: str = ""
    raw_df: Any = None
    cleaned_df: Any = None
    schema: Dict[str, Any] = Field(default_factory=dict)
    kpis: Dict[str, Any] = Field(default_factory=dict)
    forecast: Dict[str, Any] = Field(default_factory=dict)
    insights: List[str] = Field(default_factory=list)
    recommendations: List[Dict] = Field(default_factory=list)
    charts: List[Dict] = Field(default_factory=list)
    executive_report: Dict[str, Any] = Field(default_factory=dict)
    validation_result: Dict[str, Any] = Field(default_factory=dict)
    messages: List[Dict] = Field(default_factory=list)
    current_agent: str = "none"
    status: str = "idle"
    error: Optional[str] = None

    class Config:
        arbitrary_types_allowed = True
