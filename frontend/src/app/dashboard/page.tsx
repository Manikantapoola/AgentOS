'use client'
import { useWebSocket } from '@/hooks/useWebSocket'
import Navbar from '@/components/layout/Navbar'
import LeftSidebar from '@/components/layout/LeftSidebar'
import AgentChatPanel from '@/components/agents/AgentChatPanel'
import RightPanel from '@/components/layout/RightPanel'

export default function DashboardPage() {
  // Initialize WebSocket connection for the entire app
  useWebSocket()

  return (
    <div className="flex flex-col h-screen bg-dark-900 overflow-hidden">
      {/* Top navbar */}
      <Navbar />

      {/* Three-column body */}
      <div className="flex flex-1 overflow-hidden">
        {/* Left: Agent status sidebar */}
        <LeftSidebar />

        {/* Center: Live agent chat feed */}
        <AgentChatPanel />

        {/* Right: Live analytics dashboard */}
        <div className="w-[520px] flex-shrink-0 flex flex-col overflow-hidden border-l border-white/5">
          <RightPanel />
        </div>
      </div>
    </div>
  )
}
