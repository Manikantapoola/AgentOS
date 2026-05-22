'use client'
import { motion, AnimatePresence } from 'framer-motion'
import { useAgentStore } from '@/store/useAgentStore'
import type { AgentInfo } from '@/types'

const WORKFLOW_STEPS = [
  'Supervisor', 'Data Collector', 'Data Cleaner', 'SQL Engine',
  'Statistical', 'Forecasting', 'Insight AI', 'Visualization',
  'Recommendations', 'Executive Report', 'Validation', 'Complete',
]

function StatusDot({ status }: { status: AgentInfo['status'] }) {
  return (
    <span className="relative flex h-2.5 w-2.5">
      {(status === 'thinking' || status === 'active') && (
        <span className={`animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 ${
          status === 'thinking' ? 'bg-amber-400' : 'bg-cyan-400'
        }`} />
      )}
      <span className={`relative inline-flex rounded-full h-2.5 w-2.5 ${
        status === 'idle' ? 'bg-white/20' :
        status === 'thinking' ? 'bg-amber-400' :
        status === 'active' ? 'bg-cyan-400' :
        status === 'done' ? 'bg-emerald-500' :
        'bg-red-500'
      }`} />
    </span>
  )
}

function AgentRow({ agent }: { agent: AgentInfo }) {
  return (
    <motion.div
      layout
      className="flex items-center gap-2.5 py-2 px-3 rounded-lg hover:bg-white/5 transition-colors"
    >
      <StatusDot status={agent.status} />
      <div
        className="w-6 h-6 rounded-md flex items-center justify-center text-[9px] font-black text-white flex-shrink-0"
        style={{ backgroundColor: agent.color + '33', borderColor: agent.color + '55', border: '1px solid' }}
      >
        {agent.initials}
      </div>
      <div className="flex-1 min-w-0">
        <div className="text-white/80 text-xs font-medium truncate">{agent.name}</div>
        <div className="text-white/30 text-[10px] truncate">{agent.currentTask}</div>
      </div>
      {agent.status === 'done' && (
        <span className="text-emerald-500 text-[10px]">✓</span>
      )}
    </motion.div>
  )
}

export default function LeftSidebar() {
  const { agents, workflowProgress, messages, workflowStatus } = useAgentStore()

  const currentStep = Math.floor(workflowProgress / (100 / WORKFLOW_STEPS.length))
  const recentEvents = messages.slice(-5).reverse()

  return (
    <aside className="w-[260px] flex-shrink-0 bg-dark-800/50 border-r border-white/5 flex flex-col overflow-hidden">
      {/* Agent Status */}
      <div className="flex-1 overflow-y-auto px-2 py-3">
        <div className="text-[10px] uppercase tracking-widest text-white/30 px-2 mb-2 font-semibold">
          Agent Status
        </div>
        <div className="space-y-0.5">
          {agents.map((agent) => (
            <AgentRow key={agent.id} agent={agent} />
          ))}
        </div>
      </div>

      {/* Workflow Progress */}
      <div className="border-t border-white/5 px-3 py-3">
        <div className="text-[10px] uppercase tracking-widest text-white/30 mb-3 font-semibold">
          Workflow Progress
        </div>
        <div className="space-y-1">
          {WORKFLOW_STEPS.map((step, idx) => {
            const isComplete = idx < currentStep
            const isActive = idx === currentStep && workflowStatus === 'running'
            return (
              <div key={step} className="flex items-center gap-2">
                <div className={`w-4 h-4 rounded-full flex items-center justify-center flex-shrink-0 text-[8px] font-bold border ${
                  isComplete ? 'bg-emerald-500/20 border-emerald-500 text-emerald-500' :
                  isActive ? 'bg-cyan-400/20 border-cyan-400 text-cyan-400 animate-pulse' :
                  'bg-white/5 border-white/10 text-white/20'
                }`}>
                  {isComplete ? '✓' : idx + 1}
                </div>
                <span className={`text-[10px] ${
                  isComplete ? 'text-emerald-500/70' :
                  isActive ? 'text-cyan-400' :
                  'text-white/25'
                }`}>{step}</span>
              </div>
            )
          })}
        </div>
      </div>

      {/* Activity Feed */}
      {recentEvents.length > 0 && (
        <div className="border-t border-white/5 px-3 py-3 max-h-40 overflow-hidden">
          <div className="text-[10px] uppercase tracking-widest text-white/30 mb-2 font-semibold">
            Activity Feed
          </div>
          <div className="space-y-1.5">
            <AnimatePresence mode="popLayout">
              {recentEvents.slice(0, 4).map((msg) => (
                <motion.div
                  key={msg.id}
                  initial={{ opacity: 0, x: -8 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0 }}
                  className="text-[9px] text-white/30 flex gap-1.5"
                >
                  <span className="text-white/15 flex-shrink-0">
                    {new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
                  </span>
                  <span className="truncate">{msg.content.slice(0, 45)}</span>
                </motion.div>
              ))}
            </AnimatePresence>
          </div>
        </div>
      )}
    </aside>
  )
}
