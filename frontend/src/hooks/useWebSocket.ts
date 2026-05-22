'use client'
import { useEffect, useRef, useCallback } from 'react'
import { useAgentStore } from '@/store/useAgentStore'
import type { WSMessage, AgentMessage, WorkflowStatus, KPIUpdate, ChartUpdate } from '@/types'

// Auto-upgrade to wss:// in production (when API URL is https://)
function resolveWsUrl(): string {
  const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
  const wsUrl = process.env.NEXT_PUBLIC_WS_URL
  if (wsUrl) return wsUrl
  return apiUrl.replace(/^https:\/\//, 'wss://').replace(/^http:\/\//, 'ws://') + '/ws'
}
const WS_URL = resolveWsUrl()
const RECONNECT_INTERVAL_MS = 3000

export function useWebSocket() {
  const wsRef = useRef<WebSocket | null>(null)
  const reconnectTimer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const isUnmounted = useRef(false)

  const {
    addMessage,
    updateAgentStatus,
    setWorkflowStatus,
    updateKPIs,
    addChart,
    setInsights,
    setRecommendations,
    setForecast,
    setExecutiveReport,
    setValidationResult,
    enableCopilot,
  } = useAgentStore()

  const handleMessage = useCallback((raw: string) => {
    let msg: WSMessage
    try {
      msg = JSON.parse(raw)
    } catch {
      return
    }

    if (msg.type === 'workflow_status') {
      const ws = msg as WorkflowStatus
      setWorkflowStatus(ws.status, ws.progress, ws.current_agent)
      if (ws.status === 'complete') {
        enableCopilot()
      }
      return
    }

    if (msg.type === 'kpi_update') {
      const ku = msg as KPIUpdate
      updateKPIs(ku.kpis)
      return
    }

    if (msg.type === 'chart_update') {
      const cu = msg as ChartUpdate
      addChart(cu.chart)
      return
    }

    if (msg.type === 'agent_message') {
      const am = msg as AgentMessage
      addMessage(am)

      // Update agent status dot based on message type
      const statusMap: Record<string, 'thinking' | 'active' | 'done' | 'error'> = {
        TASK_START: 'thinking',
        PROGRESS: 'thinking',
        RESULT: 'active',
        DELEGATION: 'active',
        INSIGHT: 'active',
        COMPLETE: 'done',
        ERROR: 'error',
      }
      const newStatus = statusMap[am.message_type]
      if (newStatus) {
        updateAgentStatus(am.agent_id, newStatus, am.content.slice(0, 60))
      }

      // Extract data payloads and update store
      const data = am.data as Record<string, unknown> | undefined
      if (!data) return

      if (data.insights) setInsights(data.insights as never)
      if (data.recommendations) setRecommendations(data.recommendations as never)
      if (data.forecast) setForecast(data.forecast as never)
      if (data.executive_report) setExecutiveReport(data.executive_report as never)
      if (data.validation) {
        const v = data.validation as { status: string; confidence_score: number; stamp: string }
        setValidationResult({ status: v.status as never, confidence_score: v.confidence_score, stamp: v.stamp })
      }
      if (data.copilot_enabled) enableCopilot()
      if (data.kpis) updateKPIs(data.kpis as never)
    }
  }, [addMessage, updateAgentStatus, setWorkflowStatus, updateKPIs, addChart, setInsights, setRecommendations, setForecast, setExecutiveReport, setValidationResult, enableCopilot])

  const connect = useCallback(() => {
    if (isUnmounted.current) return
    if (wsRef.current?.readyState === WebSocket.OPEN) return

    const ws = new WebSocket(WS_URL)
    wsRef.current = ws

    ws.onopen = () => {
      console.log('[AgentOS] WebSocket connected')
      if (reconnectTimer.current) {
        clearTimeout(reconnectTimer.current)
        reconnectTimer.current = null
      }
    }

    ws.onmessage = (event) => handleMessage(event.data)

    ws.onclose = () => {
      console.log('[AgentOS] WebSocket disconnected, reconnecting...')
      if (!isUnmounted.current) {
        reconnectTimer.current = setTimeout(connect, RECONNECT_INTERVAL_MS)
      }
    }

    ws.onerror = (err) => {
      console.warn('[AgentOS] WebSocket error', err)
      ws.close()
    }
  }, [handleMessage])

  useEffect(() => {
    isUnmounted.current = false
    connect()
    return () => {
      isUnmounted.current = true
      if (reconnectTimer.current) clearTimeout(reconnectTimer.current)
      wsRef.current?.close()
    }
  }, [connect])

  const sendPing = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send('ping')
    }
  }, [])

  return { sendPing, isConnected: wsRef.current?.readyState === WebSocket.OPEN }
}
