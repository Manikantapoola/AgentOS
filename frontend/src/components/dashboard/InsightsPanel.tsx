'use client'
import { motion, AnimatePresence } from 'framer-motion'
import { useAgentStore } from '@/store/useAgentStore'
import type { InsightItem } from '@/types'

const SEVERITY_CONFIG = {
  positive: { icon: '✅', label: 'Positive', color: 'text-emerald-400', border: 'border-emerald-400/20', bg: 'bg-emerald-400/5' },
  warning: { icon: '⚠️', label: 'Warning', color: 'text-amber-400', border: 'border-amber-400/20', bg: 'bg-amber-400/5' },
  opportunity: { icon: '💡', label: 'Opportunity', color: 'text-cyan-400', border: 'border-cyan-400/20', bg: 'bg-cyan-400/5' },
  info: { icon: '📊', label: 'Info', color: 'text-white/50', border: 'border-white/10', bg: 'bg-white/5' },
}

function InsightRow({ insight, index }: { insight: InsightItem; index: number }) {
  const cfg = SEVERITY_CONFIG[insight.severity] ?? SEVERITY_CONFIG.info
  return (
    <motion.div
      initial={{ opacity: 0, x: -8 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ delay: index * 0.07 }}
      className={`flex gap-3 p-3 rounded-lg border ${cfg.border} ${cfg.bg}`}
    >
      <span className="text-base flex-shrink-0 mt-0.5">{cfg.icon}</span>
      <div className="flex-1 min-w-0">
        <p className="text-white/70 text-xs leading-relaxed">{insight.text}</p>
        <span className={`text-[10px] font-medium ${cfg.color} uppercase tracking-wide`}>{cfg.label}</span>
      </div>
    </motion.div>
  )
}

export default function InsightsPanel() {
  const { insights, recommendations } = useAgentStore()

  return (
    <div className="grid grid-cols-2 gap-3">
      {/* Insights */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="bg-dark-700/60 border border-white/8 rounded-xl p-4 backdrop-blur-sm"
      >
        <div className="flex items-center gap-2 mb-3">
          <div className="text-white/60 text-xs font-semibold uppercase tracking-wide">AI Insights</div>
          {insights.length > 0 && (
            <span className="text-[10px] text-pink-400 bg-pink-400/10 border border-pink-400/20 px-1.5 py-0.5 rounded-full">
              {insights.length} insights
            </span>
          )}
        </div>
        <div className="space-y-2 max-h-48 overflow-y-auto">
          {insights.length === 0 ? (
            <div className="text-white/20 text-xs text-center py-6">Insights pending...</div>
          ) : (
            <AnimatePresence>
              {insights.map((insight, i) => (
                <InsightRow key={i} insight={typeof insight === 'string' ? { text: insight, severity: 'info' } : insight} index={i} />
              ))}
            </AnimatePresence>
          )}
        </div>
      </motion.div>

      {/* Recommendations */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="bg-dark-700/60 border border-white/8 rounded-xl p-4 backdrop-blur-sm"
      >
        <div className="flex items-center gap-2 mb-3">
          <div className="text-white/60 text-xs font-semibold uppercase tracking-wide">Recommendations</div>
          {recommendations.length > 0 && (
            <span className="text-[10px] text-purple-400 bg-purple-400/10 border border-purple-400/20 px-1.5 py-0.5 rounded-full">
              {recommendations.length} actions
            </span>
          )}
        </div>
        <div className="space-y-2 max-h-48 overflow-y-auto">
          {recommendations.length === 0 ? (
            <div className="text-white/20 text-xs text-center py-6">Recommendations pending...</div>
          ) : (
            <AnimatePresence>
              {recommendations.map((rec, i) => (
                <motion.div
                  key={i}
                  initial={{ opacity: 0, x: 8 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.08 }}
                  className="p-3 rounded-lg border border-purple-400/15 bg-purple-400/5"
                >
                  <div className="flex items-center gap-2 mb-1.5">
                    <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded border ${
                      rec.priority === 'High' ? 'text-red-400 border-red-400/30 bg-red-400/10' :
                      rec.priority === 'Medium' ? 'text-amber-400 border-amber-400/30 bg-amber-400/10' :
                      'text-white/40 border-white/10 bg-white/5'
                    }`}>
                      {rec.priority}
                    </span>
                    <span className="text-white/30 text-[10px]">
                      {rec.expected_impact_pct.toFixed(0)}% impact · {rec.confidence_pct.toFixed(0)}% confidence
                    </span>
                  </div>
                  <p className="text-white/65 text-xs leading-relaxed">{rec.action}</p>
                  {rec.estimated_roi && (
                    <p className="text-emerald-400/60 text-[10px] mt-1">ROI: {rec.estimated_roi}</p>
                  )}
                </motion.div>
              ))}
            </AnimatePresence>
          )}
        </div>
      </motion.div>
    </div>
  )
}
