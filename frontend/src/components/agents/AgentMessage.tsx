'use client'
import { motion } from 'framer-motion'
import type { AgentMessage as AgentMessageType } from '@/types'
import { useAgentStore } from '@/store/useAgentStore'

const MESSAGE_TYPE_CONFIG = {
  TASK_START: { label: 'Starting', color: 'text-cyan-400', bg: 'bg-cyan-400/10 border-cyan-400/20' },
  PROGRESS: { label: 'Progress', color: 'text-amber-400', bg: 'bg-amber-400/10 border-amber-400/20' },
  RESULT: { label: 'Result', color: 'text-emerald-400', bg: 'bg-emerald-400/10 border-emerald-400/20' },
  DELEGATION: { label: 'Delegate', color: 'text-purple-400', bg: 'bg-purple-400/10 border-purple-400/20' },
  ERROR: { label: 'Error', color: 'text-red-400', bg: 'bg-red-400/10 border-red-400/20' },
  INSIGHT: { label: 'Insight', color: 'text-pink-400', bg: 'bg-pink-400/10 border-pink-400/20' },
  COMPLETE: { label: 'Done', color: 'text-emerald-500', bg: 'bg-emerald-500/10 border-emerald-500/20' },
}

interface Props {
  message: AgentMessageType
  agentColor?: string
  agentInitials?: string
}

export default function AgentMessage({ message, agentColor = '#00D4FF', agentInitials = '??' }: Props) {
  const typeConfig = MESSAGE_TYPE_CONFIG[message.message_type] ?? MESSAGE_TYPE_CONFIG.PROGRESS

  const timeStr = new Date(message.timestamp).toLocaleTimeString([], {
    hour: '2-digit', minute: '2-digit', second: '2-digit',
  })

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}
      className="flex gap-3 py-2.5 px-1 group"
    >
      {/* Avatar */}
      <div
        className="w-8 h-8 rounded-lg flex items-center justify-center text-[10px] font-black text-white flex-shrink-0 mt-0.5"
        style={{ backgroundColor: agentColor + '22', border: `1px solid ${agentColor}44` }}
      >
        {agentInitials}
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 mb-1">
          <span className="text-white/90 text-xs font-semibold">{message.agent_name}</span>
          <span className={`text-[9px] px-1.5 py-0.5 rounded border ${typeConfig.bg} ${typeConfig.color} font-medium uppercase tracking-wide`}>
            {typeConfig.label}
          </span>
          <span className="text-white/25 text-[10px] ml-auto">{timeStr}</span>
        </div>

        <p className="text-white/65 text-xs leading-relaxed whitespace-pre-wrap break-words">
          {message.content}
        </p>

        {message.duration_ms > 0 && (
          <div className="mt-1 text-[10px] text-white/20">
            {(message.duration_ms / 1000).toFixed(1)}s
          </div>
        )}
      </div>
    </motion.div>
  )
}
