'use client'
import { useState, useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useAgentStore } from '@/store/useAgentStore'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

const SUGGESTED_QUESTIONS = [
  'What was our best performing month?',
  'Which region has the most growth potential?',
  'What drove the revenue decline?',
  'What should we focus on next quarter?',
]

export default function CopilotChat() {
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLInputElement>(null)
  const { copilotEnabled, copilotMessages, addCopilotMessage, sessionId, workflowStatus } = useAgentStore()

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [copilotMessages.length])

  const sendMessage = async (text: string) => {
    if (!text.trim() || !sessionId || loading) return

    const question = text.trim()
    setInput('')
    addCopilotMessage('user', question)
    setLoading(true)

    try {
      const res = await fetch(`${API_URL}/api/copilot/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: sessionId, message: question }),
      })

      if (!res.ok) {
        const err = await res.json()
        addCopilotMessage('assistant', `Error: ${err.detail ?? 'Request failed.'}`)
        return
      }

      const data = await res.json()
      addCopilotMessage('assistant', data.response)
    } catch (e: unknown) {
      addCopilotMessage('assistant', 'Network error. Please check the backend is running.')
    } finally {
      setLoading(false)
    }
  }

  if (!copilotEnabled) {
    return (
      <div className="border-t border-white/5 bg-dark-800/40 px-4 py-3">
        <div className="flex items-center gap-2 text-white/25 text-xs">
          <span className="w-1.5 h-1.5 rounded-full bg-white/15" />
          <span>Copilot Agent locked — awaiting workflow completion</span>
        </div>
      </div>
    )
  }

  return (
    <div className="border-t border-white/5 bg-dark-800/40 flex flex-col" style={{ maxHeight: '280px' }}>
      {/* Header */}
      <div className="flex items-center gap-2 px-4 py-2 border-b border-white/5 flex-shrink-0">
        <div className="w-5 h-5 rounded-md bg-purple-500/20 border border-purple-500/30 flex items-center justify-center">
          <span className="text-[9px] font-black text-purple-400">CP</span>
        </div>
        <span className="text-white/70 text-xs font-semibold">Copilot Agent</span>
        <span className="text-emerald-400 text-[10px] bg-emerald-400/10 border border-emerald-400/20 px-1.5 py-0.5 rounded-full">Active</span>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-4 py-2 space-y-2 min-h-0">
        {copilotMessages.length === 0 && (
          <div className="py-2">
            <p className="text-white/30 text-xs mb-2">Ask me anything about your data:</p>
            <div className="flex flex-wrap gap-1.5">
              {SUGGESTED_QUESTIONS.map((q) => (
                <button
                  key={q}
                  onClick={() => sendMessage(q)}
                  className="text-[10px] text-cyan-400/70 bg-cyan-400/5 border border-cyan-400/20 rounded-full px-2.5 py-1 hover:bg-cyan-400/10 transition-colors"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}
        <AnimatePresence>
          {copilotMessages.map((msg, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              className={`flex gap-2 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}
            >
              <div className={`w-5 h-5 rounded flex-shrink-0 flex items-center justify-center text-[8px] font-black ${
                msg.role === 'user'
                  ? 'bg-white/10 text-white/50'
                  : 'bg-purple-500/20 text-purple-400 border border-purple-500/30'
              }`}>
                {msg.role === 'user' ? 'U' : 'AI'}
              </div>
              <div className={`max-w-[80%] rounded-lg px-3 py-2 text-xs leading-relaxed ${
                msg.role === 'user'
                  ? 'bg-white/8 text-white/70'
                  : 'bg-purple-500/10 border border-purple-500/20 text-white/80'
              }`}>
                {msg.content}
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
        {loading && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex gap-2 items-center pl-7">
            <div className="flex gap-1">
              {[0, 1, 2].map(i => (
                <motion.div
                  key={i}
                  animate={{ scale: [0.8, 1, 0.8], opacity: [0.4, 1, 0.4] }}
                  transition={{ duration: 1.2, repeat: Infinity, delay: i * 0.18 }}
                  className="w-1.5 h-1.5 rounded-full bg-purple-400"
                />
              ))}
            </div>
            <span className="text-white/25 text-[10px]">Thinking...</span>
          </motion.div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="flex gap-2 px-4 py-2 border-t border-white/5 flex-shrink-0">
        <input
          ref={inputRef}
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(input) } }}
          placeholder="Ask about your data..."
          disabled={loading}
          className="flex-1 bg-white/5 border border-white/10 rounded-lg px-3 py-1.5 text-xs text-white/80 placeholder-white/20 outline-none focus:border-purple-400/40 transition-colors"
        />
        <motion.button
          whileTap={{ scale: 0.95 }}
          onClick={() => sendMessage(input)}
          disabled={!input.trim() || loading}
          className="px-3 py-1.5 rounded-lg bg-purple-600/30 border border-purple-600/30 text-purple-400 text-xs font-semibold hover:bg-purple-600/40 disabled:opacity-30 disabled:cursor-not-allowed transition-colors"
        >
          Send
        </motion.button>
      </div>
    </div>
  )
}
