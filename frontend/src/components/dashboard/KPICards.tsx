'use client'
import { motion } from 'framer-motion'
import { useAgentStore } from '@/store/useAgentStore'

function fmt(n: number | undefined, prefix = '$', decimals = 0) {
  if (n === undefined || n === null) return '—'
  if (n >= 1_000_000) return `${prefix}${(n / 1_000_000).toFixed(1)}M`
  if (n >= 1_000) return `${prefix}${(n / 1_000).toFixed(1)}K`
  return `${prefix}${n.toFixed(decimals)}`
}

function fmtPct(n: number | undefined) {
  if (n === undefined || n === null) return '—'
  return `${n >= 0 ? '+' : ''}${n.toFixed(1)}%`
}

interface KPICardProps {
  label: string
  value: string
  sub?: string
  color: string
  icon: string
  loading?: boolean
}

function KPICard({ label, value, sub, color, icon, loading }: KPICardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="relative overflow-hidden rounded-xl border border-white/8 bg-dark-700/60 backdrop-blur-sm p-4"
    >
      <div className="absolute inset-0 opacity-5" style={{
        background: `radial-gradient(circle at top right, ${color}, transparent 70%)`
      }} />
      <div className="relative z-10">
        <div className="flex items-start justify-between mb-2">
          <span className="text-white/40 text-xs font-medium">{label}</span>
          <span className="text-lg">{icon}</span>
        </div>
        {loading ? (
          <div className="h-7 w-24 bg-white/10 rounded animate-pulse" />
        ) : (
          <div className="text-2xl font-black text-white tracking-tight">{value}</div>
        )}
        {sub && !loading && (
          <div className={`text-xs mt-1 font-medium ${
            sub.startsWith('+') ? 'text-emerald-400' :
            sub.startsWith('-') ? 'text-red-400' :
            'text-white/40'
          }`}>{sub}</div>
        )}
      </div>
      <div className="absolute bottom-0 left-0 right-0 h-0.5" style={{ background: color, opacity: 0.4 }} />
    </motion.div>
  )
}

export default function KPICards() {
  const { kpis, workflowStatus } = useAgentStore()
  const loading = workflowStatus === 'running' && !kpis.total_revenue

  const cards: KPICardProps[] = [
    {
      label: 'Total Revenue',
      value: fmt(kpis.total_revenue),
      sub: kpis.mom_growth_pct !== undefined ? `${fmtPct(kpis.mom_growth_pct)} MoM` : undefined,
      color: '#00D4FF',
      icon: '💰',
      loading,
    },
    {
      label: 'Net Profit',
      value: fmt(kpis.total_profit),
      sub: kpis.profit_margin_pct !== undefined ? `${kpis.profit_margin_pct?.toFixed(1)}% margin` : undefined,
      color: '#10B981',
      icon: '📈',
      loading,
    },
    {
      label: 'YoY Growth',
      value: fmtPct(kpis.yoy_growth_pct ?? kpis.growth_pct),
      sub: kpis.total_orders ? `${kpis.total_orders.toLocaleString()} orders` : undefined,
      color: '#7C3AED',
      icon: '🚀',
      loading,
    },
    {
      label: 'Top Region',
      value: kpis.top_region ?? '—',
      sub: kpis.top_region_revenue ? fmt(kpis.top_region_revenue) : undefined,
      color: '#F59E0B',
      icon: '🗺️',
      loading,
    },
  ]

  return (
    <div className="grid grid-cols-4 gap-3">
      {cards.map((card) => (
        <KPICard key={card.label} {...card} />
      ))}
    </div>
  )
}
