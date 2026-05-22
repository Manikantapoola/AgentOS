'use client'
import { motion } from 'framer-motion'
import { useAgentStore } from '@/store/useAgentStore'
import FileUpload from '@/components/upload/FileUpload'

export default function Navbar() {
  const { workflowStatus, workflowProgress, currentAgent, agents, filename } = useAgentStore()

  const activeCount = agents.filter(a => a.status === 'active' || a.status === 'thinking').length
  const doneCount = agents.filter(a => a.status === 'done').length

  const stageName = {
    idle: 'Ready to Analyze',
    running: `Processing — ${currentAgent.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}`,
    complete: 'Analysis Complete',
    error: 'Error Occurred',
  }[workflowStatus] ?? 'Ready'

  return (
    <nav className="h-14 bg-dark-800/80 border-b border-white/5 backdrop-blur-sm flex items-center px-4 gap-4 z-50">
      {/* Logo */}
      <div className="flex items-center gap-2 min-w-[160px]">
        <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-cyan-400 to-purple-600 flex items-center justify-center">
          <span className="text-white text-xs font-black">AI</span>
        </div>
        <span className="text-white font-bold text-sm tracking-wider">AgentOS</span>
        <span className="text-white/30 text-xs">v1.0</span>
      </div>

      {/* Stage badge */}
      <div className="flex-1 flex justify-center">
        <motion.div
          key={stageName}
          initial={{ opacity: 0, y: -4 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex items-center gap-2 bg-white/5 rounded-full px-4 py-1 border border-white/10"
        >
          <div className={`w-2 h-2 rounded-full ${
            workflowStatus === 'running' ? 'bg-cyan-400 animate-pulse' :
            workflowStatus === 'complete' ? 'bg-emerald-500' :
            workflowStatus === 'error' ? 'bg-red-500' :
            'bg-white/30'
          }`} />
          <span className="text-white/70 text-xs">{stageName}</span>
        </motion.div>
      </div>

      {/* Stats */}
      <div className="flex items-center gap-3 text-xs">
        {workflowStatus === 'running' && (
          <div className="flex items-center gap-1.5 text-white/50">
            <span className="text-cyan-400 font-mono">{activeCount}</span>
            <span>/ 12 Active</span>
          </div>
        )}
        {workflowStatus === 'complete' && (
          <div className="flex items-center gap-1.5">
            <span className="text-emerald-500 font-mono">12</span>
            <span className="text-white/50">/ 12 Done</span>
          </div>
        )}
        {workflowProgress > 0 && (
          <div className="flex items-center gap-2 text-white/40">
            <div className="w-20 h-1 bg-white/10 rounded-full overflow-hidden">
              <motion.div
                className="h-full bg-gradient-to-r from-cyan-400 to-purple-600 rounded-full"
                initial={{ width: 0 }}
                animate={{ width: `${workflowProgress}%` }}
                transition={{ duration: 0.5 }}
              />
            </div>
            <span className="font-mono">{workflowProgress}%</span>
          </div>
        )}
        {filename && (
          <span className="text-white/30 max-w-[120px] truncate">{filename}</span>
        )}
      </div>

      {/* Upload button */}
      <FileUpload />
    </nav>
  )
}
