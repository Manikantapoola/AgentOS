// Core TypeScript types for AgentOS frontend

export type AgentStatus = 'idle' | 'thinking' | 'active' | 'done' | 'error'

export type MessageType =
  | 'TASK_START'
  | 'PROGRESS'
  | 'RESULT'
  | 'DELEGATION'
  | 'ERROR'
  | 'INSIGHT'
  | 'COMPLETE'

export interface AgentInfo {
  id: string
  name: string
  role: string
  status: AgentStatus
  currentTask: string
  progress: number
  initials: string
  color: string
}

export interface AgentMessage {
  id: string
  type: 'agent_message'
  agent_id: string
  agent_name: string
  message_type: MessageType
  content: string
  timestamp: string
  task_id: string
  duration_ms: number
  data?: Record<string, unknown>
}

export interface WorkflowStatus {
  type: 'workflow_status'
  session_id: string
  status: 'idle' | 'running' | 'complete' | 'error'
  progress: number
  current_agent: string
  timestamp: string
}

export interface KPIUpdate {
  type: 'kpi_update'
  session_id: string
  kpis: KPIData
  timestamp: string
}

export interface ChartUpdate {
  type: 'chart_update'
  session_id: string
  chart: ChartConfig
  timestamp: string
}

export type WSMessage = AgentMessage | WorkflowStatus | KPIUpdate | ChartUpdate

export interface KPIData {
  total_revenue?: number
  total_profit?: number
  profit_margin_pct?: number
  mom_growth_pct?: number
  yoy_growth_pct?: number
  growth_pct?: number
  total_orders?: number
  avg_order_value?: number
  top_region?: string
  top_region_revenue?: number
  bottom_region?: string
  top_category?: string
  top_category_pct?: number
  peak_month?: string
  avg_monthly_revenue?: number
  revenue_by_month?: Array<{ month: string; value: number }>
  revenue_by_region?: Array<{ name: string; value: number }>
  revenue_by_category?: Array<{ name: string; value: number }>
  top_products?: Array<{ name: string; value: number }>
}

export interface ForecastData {
  historical?: Array<{ month: string; value: number }>
  forecast?: Array<{ month: string; value: number }>
  confidence_upper?: Array<{ month: string; value: number }>
  confidence_lower?: Array<{ month: string; value: number }>
  trend_direction?: 'up' | 'down' | 'stable'
  predicted_next_quarter?: number
  seasonality?: {
    peak_month_index: number
    seasonal_factor: number
  }
}

export interface InsightItem {
  text: string
  severity: 'positive' | 'warning' | 'opportunity' | 'info'
}

export interface RecommendationItem {
  action: string
  expected_impact_pct: number
  confidence_pct: number
  priority: 'High' | 'Medium' | 'Low'
  estimated_roi: string
}

export interface ExecutiveReport {
  primary_issue?: string
  root_causes?: string[]
  recommended_actions?: Array<{
    action: string
    confidence_pct: number
    timeline: string
  }>
  expected_impact?: string
  executive_headline?: string
  validation_stamp?: string
  generated_at?: string
}

export interface ValidationResult {
  status: 'APPROVED' | 'APPROVED_WITH_WARNINGS' | 'ERROR'
  confidence_score: number
  stamp: string
}

export interface ChartConfig {
  id: string
  title: string
  type: 'line' | 'bar' | 'donut' | 'forecast_line' | 'horizontal_bar'
  data: unknown[]
  config: Record<string, unknown>
}

export interface UploadResponse {
  session_id: string
  filename: string
  rows: number
  columns: number
  message: string
}
