'use client'
import { motion } from 'framer-motion'
import { useAgentStore } from '@/store/useAgentStore'
import {
  LineChart, Line, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend,
} from 'recharts'

const COLORS = ['#00D4FF', '#7C3AED', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6']

function ChartCard({ title, children, loading }: { title: string; children: React.ReactNode; loading?: boolean }) {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.98 }}
      animate={{ opacity: 1, scale: 1 }}
      className="bg-dark-700/60 border border-white/8 rounded-xl p-4 backdrop-blur-sm"
    >
      <div className="text-white/60 text-xs font-semibold mb-3 uppercase tracking-wide">{title}</div>
      {loading ? (
        <div className="h-40 flex items-center justify-center text-white/20 text-xs">
          Waiting for data...
        </div>
      ) : (
        <div className="h-40">{children}</div>
      )}
    </motion.div>
  )
}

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

export default function RevenueChart() {
  const { kpis } = useAgentStore()

  const monthlyData = kpis.revenue_by_month ?? []
  const regionalData = kpis.revenue_by_region ?? []
  const categoryData = kpis.revenue_by_category ?? []

  return (
    <div className="grid grid-cols-3 gap-3">
      {/* Revenue Trend */}
      <ChartCard title="Revenue Trend" loading={monthlyData.length === 0}>
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={monthlyData} margin={{ top: 4, right: 8, left: -16, bottom: 4 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
            <XAxis dataKey="month" tick={{ fill: 'rgba(255,255,255,0.3)', fontSize: 9 }} tickLine={false} />
            <YAxis tick={{ fill: 'rgba(255,255,255,0.3)', fontSize: 9 }} tickLine={false} tickFormatter={fmtTick} />
            <Tooltip contentStyle={tooltipStyle} formatter={(v: number) => [`$${v.toLocaleString()}`, 'Revenue']} />
            <Line type="monotone" dataKey="value" stroke="#00D4FF" strokeWidth={2} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </ChartCard>

      {/* Revenue by Region */}
      <ChartCard title="Revenue by Region" loading={regionalData.length === 0}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={regionalData} margin={{ top: 4, right: 8, left: -16, bottom: 4 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
            <XAxis dataKey="name" tick={{ fill: 'rgba(255,255,255,0.3)', fontSize: 9 }} tickLine={false} />
            <YAxis tick={{ fill: 'rgba(255,255,255,0.3)', fontSize: 9 }} tickLine={false} tickFormatter={fmtTick} />
            <Tooltip contentStyle={tooltipStyle} formatter={(v: number) => [`$${v.toLocaleString()}`, 'Revenue']} />
            <Bar dataKey="value" radius={[3, 3, 0, 0]}>
              {regionalData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </ChartCard>

      {/* Category Donut */}
      <ChartCard title="Revenue by Category" loading={categoryData.length === 0}>
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={categoryData}
              dataKey="value"
              nameKey="name"
              cx="50%"
              cy="50%"
              innerRadius="50%"
              outerRadius="80%"
              stroke="none"
            >
              {categoryData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
            </Pie>
            <Tooltip
              contentStyle={tooltipStyle}
              formatter={(v: number) => [`$${v.toLocaleString()}`, 'Revenue']}
            />
            <Legend
              formatter={(value: string) => <span style={{ color: 'rgba(255,255,255,0.5)', fontSize: 10 }}>{value}</span>}
              iconSize={8}
            />
          </PieChart>
        </ResponsiveContainer>
      </ChartCard>
    </div>
  )
}
