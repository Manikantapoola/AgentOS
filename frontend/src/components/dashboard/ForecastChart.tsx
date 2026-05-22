'use client'
import { motion } from 'framer-motion'
import { useAgentStore } from '@/store/useAgentStore'
import {
  ComposedChart, Line, Area, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, Legend, ReferenceLine,
} from 'recharts'

const tooltipStyle = {
  backgroundColor: '#14141F',
  border: '1px solid rgba(255,255,255,0.1)',
  borderRadius: '8px',
  color: '#fff',
  fontSize: '11px',
}

function fmtTick(v: number) {
  if (v >= 1_000_000) return `$${(v / 1_000_000).toFixed(1)}M`
  if (v >= 1_000) return `$${(v / 1_000).toFixed(0)}K`
  return `$${v}`
}

export default function ForecastChart() {
  const { forecast, kpis } = useAgentStore()

  if (!forecast.historical?.length && !forecast.forecast?.length) {
    return (
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="bg-dark-700/60 border border-white/8 rounded-xl p-4 backdrop-blur-sm"
      >
        <div className="text-white/60 text-xs font-semibold mb-3 uppercase tracking-wide">Revenue Forecast</div>
        <div className="h-48 flex items-center justify-center text-white/20 text-xs">
          Forecast not yet available...
        </div>
      </motion.div>
    )
  }

  // Build combined dataset
  const historical = forecast.historical ?? []
  const forecastPts = forecast.forecast ?? []
  const upper = forecast.confidence_upper ?? []
  const lower = forecast.confidence_lower ?? []

  const combined = [
    ...historical.slice(-12).map(h => ({
      month: h.month,
      actual: h.value,
      forecast: null as number | null,
      upper: null as number | null,
      lower: null as number | null,
    })),
    ...forecastPts.map((f, i) => ({
      month: f.month,
      actual: null as number | null,
      forecast: f.value,
      upper: upper[i]?.value ?? null,
      lower: lower[i]?.value ?? null,
    })),
  ]

  const dividerMonth = historical.slice(-1)[0]?.month
  const nextQ = forecast.predicted_next_quarter ?? 0
  const trend = forecast.trend_direction ?? 'stable'

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-dark-700/60 border border-white/8 rounded-xl p-4 backdrop-blur-sm"
    >
      <div className="flex items-center justify-between mb-3">
        <div className="text-white/60 text-xs font-semibold uppercase tracking-wide">Revenue Forecast (3-Month)</div>
        <div className="flex items-center gap-3 text-xs">
          <span className="text-white/30">Next Quarter:</span>
          <span className="text-purple-400 font-bold">
            {nextQ >= 1_000_000 ? `$${(nextQ / 1_000_000).toFixed(2)}M` : `$${nextQ.toLocaleString()}`}
          </span>
          <span className={`px-2 py-0.5 rounded-full text-[10px] border ${
            trend === 'up' ? 'text-emerald-400 border-emerald-400/30 bg-emerald-400/5' :
            'text-red-400 border-red-400/30 bg-red-400/5'
          }`}>
            {trend === 'up' ? '↑ Uptrend' : '↓ Downtrend'}
          </span>
        </div>
      </div>
      <div className="h-48">
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={combined} margin={{ top: 4, right: 8, left: -16, bottom: 4 }}>
            <defs>
              <linearGradient id="forecastBand" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#7C3AED" stopOpacity={0.2} />
                <stop offset="95%" stopColor="#7C3AED" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
            <XAxis dataKey="month" tick={{ fill: 'rgba(255,255,255,0.3)', fontSize: 9 }} tickLine={false} />
            <YAxis tick={{ fill: 'rgba(255,255,255,0.3)', fontSize: 9 }} tickLine={false} tickFormatter={fmtTick} />
            <Tooltip
              contentStyle={tooltipStyle}
              formatter={(v: unknown, name: string) => typeof v === 'number' ? [`$${v.toLocaleString()}`, name] : [`${v}`, name]}
            />
            {dividerMonth && (
              <ReferenceLine x={dividerMonth} stroke="rgba(255,255,255,0.2)" strokeDasharray="4 4" />
            )}
            {/* Confidence band */}
            <Area dataKey="upper" stroke="none" fill="url(#forecastBand)" connectNulls />
            <Area dataKey="lower" stroke="none" fill="#0A0A0F" connectNulls />
            {/* Actual line */}
            <Line type="monotone" dataKey="actual" stroke="#00D4FF" strokeWidth={2} dot={false} connectNulls name="Actual" />
            {/* Forecast line */}
            <Line
              type="monotone"
              dataKey="forecast"
              stroke="#7C3AED"
              strokeWidth={2}
              strokeDasharray="6 3"
              dot={{ fill: '#7C3AED', r: 3 }}
              connectNulls
              name="Forecast"
            />
            <Legend
              formatter={(value: string) => <span style={{ color: 'rgba(255,255,255,0.5)', fontSize: 10 }}>{value}</span>}
              iconSize={8}
            />
          </ComposedChart>
        </ResponsiveContainer>
      </div>
    </motion.div>
  )
}
