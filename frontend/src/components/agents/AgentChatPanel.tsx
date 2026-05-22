'use client'
import { useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useAgentStore } from '@/store/useAgentStore'
import AgentMessage from './AgentMessage'

function ThinkingIndicator({ agentName }: { agentName: string }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -6 }}
      className="flex items-center gap-3 px-1 py-2"
    >
      <div className="w-8 h-8 rounded-lg bg-amber-400/10 border border-amber-400/20 flex items-center justify-center">
        <span className="text-amber-400 text-[10px]">...</span>
      </div>
      <div className="flex items-center gap-1.5">
        <span className="text-white/40 text-xs">{agentName}</span>
        <span className="text-white/25 text-xs">is thinking</span>
        <div className="flex gap-1 ml-1">
          {[0, 1, 2].map(i => (
            <motion.div
              key={i}
              animate={{ scale: [0.8, 1, 0.8], opacity: [0.5, 1, 0.5] }}
              transition={{ duration: 1.4, repeat: Infinity, delay: i * 0.2 }}
              className="w-1.5 h-1.5 rounded-full bg-amber-400"
            />
          ))}
        </div>
      </div>
    </motion.div>
  )
}

function EmptyState() {
  return (
    <div className="flex-1 flex flex-col items-center justify-center text-center p-8">
      <motion.div
        animate={{ scale: [1, 1.04, 1], opacity: [0.6, 1, 0.6] }}
        transition={{ duration: 3, repeat: Infinity }}
        className="w-16 h-16 rounded-2xl bg-gradient-to-br from-cyan-400/20 to-purple-600/20 border border-cyan-400/20 flex items-center justify-center mb-4"
      >
        <span className="text-2xl">🤖</span>
      </motion.div>
      <h3 className="text-white/60 text-sm font-semibold mb-1">12 AI Agents Standing By</h3>
      <p className="text-white/25 text-xs max-w-[200px]">
        Upload an Excel or CSV file to activate the analytics pipeline.
      </p>
    </div>
  )
}

export default function AgentChatPanel() {
  const { messages, agents, workflowStatus, currentAgent } = useAgentStore()
  const bottomRef = useRef<HTMLDivElement>(null)

  const agentMap = Object.fromEntries(agents.map(a => [a.id, a]))
  const thinkingAgent = agents.find(a => a.status === 'thinking')

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages.length])

  return (
    <div className="flex-1 flex flex-col min-h-0 bg-dark-900/60 border-r border-white/5">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-2.5 border-b border-white/5 bg-dark-800/40 flex-shrink-0">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-cyan-400 animate-pulse" />
          <span className="text-white/70 text-xs font-semibold">Live Agent Chat</span>
        </div>
        <div className="flex items-center gap-3 text-[10px] text-white/25">
          {messages.length > 0 && <span>{messages.length} messages</span>}
          <span className={`px-2 py-0.5 rounded-full border text-[10px] ${
            workflowStatus === 'running' ? 'border-cyan-400/30 text-cyan-400 bg-cyan-400/5' :
            workflowStatus === 'complete' ? 'border-emerald-500/30 text-emerald-500 bg-emerald-500/5' :
            'border-white/10 text-white/30'
          }`}>
            {workflowStatus === 'idle' ? 'Idle' :
             workflowStatus === 'running' ? 'Processing' :
             workflowStatus === 'complete' ? 'Complete' : 'Error'}
          </span>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-3 py-2 space-y-0.5 scrollbar-thin scrollbar-thumb-white/10">
        {messages.length === 0 ? (
          <EmptyState />
        ) : (
          <>
            <AnimatePresence initial={false}>
              {messages.map((msg) => {
                const agent = agentMap[msg.agent_id]
                return (
                  <AgentMessage
                    key={msg.id}
                    message={msg}
                    agentColor={agent?.color}
                    agentInitials={agent?.initials}
                  />
                )
              })}
            </AnimatePresence>

            <AnimatePresence>
              {thinkingAgent && workflowStatus === 'running' && (
                <ThinkingIndicator key="thinking" agentName={thinkingAgent.name} />
              )}
            </AnimatePresence>
          </>
        )}
        <div ref={bottomRef} />
      </div>
    </div>
  )
}
