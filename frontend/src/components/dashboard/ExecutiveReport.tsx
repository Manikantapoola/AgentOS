'use client'
import { motion } from 'framer-motion'
import { useAgentStore } from '@/store/useAgentStore'

export default function ExecutiveReport() {
  const { executiveReport, validationResult, workflowStatus } = useAgentStore()

  const hasReport = executiveReport?.primary_issue || executiveReport?.executive_headline

  if (!hasReport && workflowStatus !== 'complete') {
    return (
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="bg-dark-700/60 border border-white/8 rounded-xl p-4 backdrop-blur-sm"
      >
        <div className="text-white/60 text-xs font-semibold uppercase tracking-wide mb-3">Executive Report</div>
        <div className="text-white/20 text-xs text-center py-6">
          Report will appear when analysis completes...
        </div>
      </motion.div>
    )
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-dark-700/60 border border-white/8 rounded-xl p-4 backdrop-blur-sm"
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="text-white/70 text-sm font-bold uppercase tracking-wide">
          📋 Executive Report
        </div>
        {validationResult && (
          <motion.div
            initial={{ scale: 0.8, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            className={`text-[10px] px-2 py-1 rounded border font-semibold ${
              validationResult.status === 'APPROVED'
                ? 'text-emerald-400 border-emerald-400/30 bg-emerald-400/10'
                : 'text-amber-400 border-amber-400/30 bg-amber-400/10'
            }`}
          >
            ✓ {validationResult.confidence_score}% Validated
          </motion.div>
        )}
      </div>

      {executiveReport.executive_headline && (
        <div className="text-white font-bold text-base mb-4 pb-3 border-b border-white/8">
          {executiveReport.executive_headline}
        </div>
      )}

      <div className="grid grid-cols-2 gap-4">
        {/* Primary Issue */}
        {executiveReport.primary_issue && (
          <div className="bg-white/3 rounded-lg p-3 border border-white/6">
            <div className="text-white/40 text-[10px] uppercase tracking-wide mb-2 font-semibold">Primary Finding</div>
            <p className="text-white/75 text-xs leading-relaxed">{executiveReport.primary_issue}</p>
          </div>
        )}

        {/* Root Causes */}
        {executiveReport.root_causes && executiveReport.root_causes.length > 0 && (
          <div className="bg-white/3 rounded-lg p-3 border border-white/6">
            <div className="text-white/40 text-[10px] uppercase tracking-wide mb-2 font-semibold">Root Causes</div>
            <ul className="space-y-1.5">
              {executiveReport.root_causes.map((cause, i) => (
                <li key={i} className="flex gap-2 text-xs text-white/65">
                  <span className="text-red-400 flex-shrink-0">•</span>
                  <span className="leading-relaxed">{cause}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Actions */}
        {executiveReport.recommended_actions && executiveReport.recommended_actions.length > 0 && (
          <div className="bg-white/3 rounded-lg p-3 border border-white/6">
            <div className="text-white/40 text-[10px] uppercase tracking-wide mb-2 font-semibold">Recommended Actions</div>
            <ul className="space-y-1.5">
              {executiveReport.recommended_actions.map((action, i) => (
                <li key={i} className="flex gap-2 text-xs">
                  <span className="text-cyan-400 flex-shrink-0 font-bold">{i + 1}.</span>
                  <div>
                    <span className="text-white/70 leading-relaxed">{typeof action === 'string' ? action : action.action}</span>
                    {typeof action === 'object' && action.confidence_pct && (
                      <span className="ml-2 text-white/30 text-[10px]">{action.confidence_pct}%</span>
                    )}
                  </div>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Expected Impact */}
        {executiveReport.expected_impact && (
          <div className="bg-emerald-400/5 rounded-lg p-3 border border-emerald-400/15">
            <div className="text-emerald-400/70 text-[10px] uppercase tracking-wide mb-2 font-semibold">Expected Impact</div>
            <p className="text-white/70 text-xs leading-relaxed">{executiveReport.expected_impact}</p>
          </div>
        )}
      </div>

      {/* Validation stamp */}
      {validationResult?.stamp && (
        <div className="mt-3 pt-3 border-t border-white/5 text-[10px] text-emerald-400/50 font-mono text-center">
          {validationResult.stamp}
        </div>
      )}
    </motion.div>
  )
}
