'use client'
import { useAgentStore } from '@/store/useAgentStore'
import KPICards from '@/components/dashboard/KPICards'
import RevenueChart from '@/components/dashboard/RevenueChart'
import ForecastChart from '@/components/dashboard/ForecastChart'
import InsightsPanel from '@/components/dashboard/InsightsPanel'
import ExecutiveReport from '@/components/dashboard/ExecutiveReport'
import CopilotChat from '@/components/copilot/CopilotChat'
import { motion } from 'framer-motion'

function IdleState() {
  return (
    <div className="flex-1 flex flex-col items-center justify-center text-center p-12">
      <motion.div
        animate={{ opacity: [0.4, 0.8, 0.4] }}
        transition={{ duration: 3, repeat: Infinity }}
        className="text-6xl mb-6"
      >
        📊
      </motion.div>
      <h2 className="text-white/50 text-lg font-bold mb-2">Dashboard Ready</h2>
      <p className="text-white/25 text-sm max-w-xs">
        Upload an Excel or CSV sales file to begin. 12 AI agents will analyze your data
        and populate this dashboard in real time.
      </p>
    </div>
  )
}

export default function RightPanel() {
  const { workflowStatus, kpis } = useAgentStore()
  const hasData = workflowStatus !== 'idle' || Object.keys(kpis).length > 0

  return (
    <div className="flex-1 flex flex-col min-h-0 overflow-hidden">
      {/* Scrollable content area */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {!hasData ? (
          <IdleState />
        ) : (
          <>
            <KPICards />
            <RevenueChart />
            <ForecastChart />
            <InsightsPanel />
            <ExecutiveReport />
          </>
        )}
      </div>

      {/* Copilot — always pinned at bottom */}
      <CopilotChat />
    </div>
  )
}
