import { create } from 'zustand'
import type {
  AgentInfo,
  AgentMessage,
  KPIData,
  ForecastData,
  InsightItem,
  RecommendationItem,
  ExecutiveReport,
  ValidationResult,
  ChartConfig,
} from '@/types'

// All 12 agents with metadata
const AGENT_REGISTRY: AgentInfo[] = [
  { id: 'supervisor_agent', name: 'Supervisor Agent', role: 'Orchestrator', status: 'idle', currentTask: 'Standby', progress: 0, initials: 'SA', color: '#7C3AED' },
  { id: 'data_collector_agent', name: 'Data Collector', role: 'Schema Detection', status: 'idle', currentTask: 'Standby', progress: 0, initials: 'DC', color: '#00D4FF' },
  { id: 'data_cleaning_agent', name: 'Data Cleaner', role: 'Quality Assurance', status: 'idle', currentTask: 'Standby', progress: 0, initials: 'CL', color: '#10B981' },
  { id: 'sql_agent', name: 'SQL Agent', role: 'Query Engine', status: 'idle', currentTask: 'Standby', progress: 0, initials: 'SQ', color: '#F59E0B' },
  { id: 'statistical_agent', name: 'Statistical Agent', role: 'KPI Analysis', status: 'idle', currentTask: 'Standby', progress: 0, initials: 'ST', color: '#EF4444' },
  { id: 'forecasting_agent', name: 'Forecasting Agent', role: 'Trend Prediction', status: 'idle', currentTask: 'Standby', progress: 0, initials: 'FC', color: '#8B5CF6' },
  { id: 'insight_agent', name: 'Insight Agent', role: 'AI Analysis', status: 'idle', currentTask: 'Standby', progress: 0, initials: 'IN', color: '#EC4899' },
  { id: 'visualization_agent', name: 'Visualization Agent', role: 'Chart Builder', status: 'idle', currentTask: 'Standby', progress: 0, initials: 'VZ', color: '#06B6D4' },
  { id: 'recommendation_agent', name: 'Recommendation Agent', role: 'Strategy', status: 'idle', currentTask: 'Standby', progress: 0, initials: 'RC', color: '#84CC16' },
  { id: 'executive_agent', name: 'Executive Agent', role: 'Report Writing', status: 'idle', currentTask: 'Standby', progress: 0, initials: 'EX', color: '#F97316' },
  { id: 'validation_agent', name: 'Validation Agent', role: 'QA & Sign-off', status: 'idle', currentTask: 'Standby', progress: 0, initials: 'VL', color: '#14B8A6' },
  { id: 'copilot_agent', name: 'Copilot Agent', role: 'Q&A Assistant', status: 'idle', currentTask: 'Locked until analysis complete', progress: 0, initials: 'CP', color: '#A78BFA' },
]

interface AgentStore {
  // Session
  sessionId: string | null
  filename: string | null
  workflowStatus: 'idle' | 'running' | 'complete' | 'error'
  workflowProgress: number
  currentAgent: string

  // Agents
  agents: AgentInfo[]

  // Messages
  messages: AgentMessage[]

  // Dashboard data
  kpis: KPIData
  forecast: ForecastData
  insights: InsightItem[]
  recommendations: RecommendationItem[]
  charts: ChartConfig[]
  executiveReport: ExecutiveReport
  validationResult: ValidationResult | null

  // Copilot
  copilotEnabled: boolean
  copilotMessages: Array<{ role: 'user' | 'assistant'; content: string; timestamp: string }>

  // Actions
  setSession: (sessionId: string, filename: string) => void
  addMessage: (msg: AgentMessage) => void
  updateAgentStatus: (agentId: string, status: AgentInfo['status'], task?: string) => void
  setWorkflowStatus: (status: 'idle' | 'running' | 'complete' | 'error', progress: number, currentAgent: string) => void
  updateKPIs: (kpis: KPIData) => void
  addChart: (chart: ChartConfig) => void
  setInsights: (insights: InsightItem[]) => void
  setRecommendations: (recs: RecommendationItem[]) => void
  setForecast: (forecast: ForecastData) => void
  setExecutiveReport: (report: ExecutiveReport) => void
  setValidationResult: (result: ValidationResult) => void
  enableCopilot: () => void
  addCopilotMessage: (role: 'user' | 'assistant', content: string) => void
  reset: () => void
}

const initialState = {
  sessionId: null,
  filename: null,
  workflowStatus: 'idle' as const,
  workflowProgress: 0,
  currentAgent: 'none',
  agents: AGENT_REGISTRY.map(a => ({ ...a })),
  messages: [],
  kpis: {},
  forecast: {},
  insights: [],
  recommendations: [],
  charts: [],
  executiveReport: {},
  validationResult: null,
  copilotEnabled: false,
  copilotMessages: [],
}

export const useAgentStore = create<AgentStore>((set, get) => ({
  ...initialState,

  setSession: (sessionId, filename) => set({ sessionId, filename }),

  addMessage: (msg) =>
    set((state) => ({
      messages: [...state.messages, msg].slice(-200), // keep last 200
    })),

  updateAgentStatus: (agentId, status, task) =>
    set((state) => ({
      agents: state.agents.map((a) =>
        a.id === agentId
          ? { ...a, status, currentTask: task ?? a.currentTask, progress: status === 'done' ? 100 : status === 'active' ? 60 : a.progress }
          : a
      ),
    })),

  setWorkflowStatus: (status, progress, currentAgent) => {
    set({ workflowStatus: status, workflowProgress: progress, currentAgent })
    // Update agent statuses based on current agent
    const { agents } = get()
    const updatedAgents = agents.map((a) => {
      if (a.id === currentAgent && status === 'running') {
        return { ...a, status: 'thinking' as const, currentTask: 'Processing...' }
      }
      return a
    })
    set({ agents: updatedAgents })
  },

  updateKPIs: (kpis) =>
    set((state) => ({ kpis: { ...state.kpis, ...kpis } })),

  addChart: (chart) =>
    set((state) => {
      const existing = state.charts.findIndex((c) => c.id === chart.id)
      if (existing >= 0) {
        const updated = [...state.charts]
        updated[existing] = chart
        return { charts: updated }
      }
      return { charts: [...state.charts, chart] }
    }),

  setInsights: (insights) => set({ insights }),
  setRecommendations: (recommendations) => set({ recommendations }),
  setForecast: (forecast) => set({ forecast }),
  setExecutiveReport: (executiveReport) => set({ executiveReport }),
  setValidationResult: (validationResult) => set({ validationResult }),

  enableCopilot: () =>
    set((state) => ({
      copilotEnabled: true,
      agents: state.agents.map((a) =>
        a.id === 'copilot_agent'
          ? { ...a, status: 'active', currentTask: 'Ready for questions' }
          : a
      ),
    })),

  addCopilotMessage: (role, content) =>
    set((state) => ({
      copilotMessages: [
        ...state.copilotMessages,
        { role, content, timestamp: new Date().toISOString() },
      ],
    })),

  reset: () => set({ ...initialState, agents: AGENT_REGISTRY.map(a => ({ ...a })) }),
}))
