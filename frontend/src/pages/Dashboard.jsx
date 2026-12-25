
import { useCallback, useEffect, useState } from 'react'
import {
  Activity,
  AlertTriangle,
  ShieldCheck,
  RefreshCw,
  Database,
  Radio,
  Wifi,
  WifiOff,
  Clock,
} from 'lucide-react'

import { apiRequest, default as API_BASE_URL } from '../services/api'

function Dashboard() {
  const [metrics, setMetrics] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [connectionStatus, setConnectionStatus] = useState('connecting')
  const [liveLogs, setLiveLogs] = useState([])
  const [liveAnomalies, setLiveAnomalies] = useState([])

  const fetchMetrics = useCallback(async () => {
    try {
      setLoading(true)
      setError('')

      const data = await apiRequest('/api/incidents/metrics')
      setMetrics(data)
    } catch (err) {
      setError(err.message || 'Unable to connect to backend.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchMetrics()
  }, [fetchMetrics])

  // WebSocket connection for real-time Docker logs.
  useEffect(() => {
    let socket
    let reconnectTimer
    let isMounted = true

    const connectWebSocket = () => {
      if (!isMounted) return

      setConnectionStatus('connecting')

      const websocketUrl = API_BASE_URL.replace(
        /^http/,
        'ws'
      ) + '/ws/live-logs'

      socket = new WebSocket(websocketUrl)

      socket.onopen = () => {
        if (isMounted) {
          setConnectionStatus('connected')
        }
      }

      socket.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)

          if (data.type !== 'log') return

          setLiveLogs((previousLogs) => [
            {
              ...data,
              receivedAt: new Date().toISOString(),
            },
            ...previousLogs,
          ].slice(0, 30))

          if (data.anomaly?.detected) {
            setLiveAnomalies((previousAnomalies) => [
              {
                ...data,
                receivedAt: new Date().toISOString(),
              },
              ...previousAnomalies,
            ].slice(0, 20))

            if (data.anomaly.saved) {
              fetchMetrics()
            }
          }
        } catch (err) {
          console.error('Invalid WebSocket message:', err)
        }
      }

      socket.onerror = () => {
        if (isMounted) {
          setConnectionStatus('error')
        }
      }

      socket.onclose = () => {
        if (!isMounted) return

        setConnectionStatus('disconnected')

        reconnectTimer = setTimeout(() => {
          connectWebSocket()
        }, 3000)
      }
    }

    connectWebSocket()

    return () => {
      isMounted = false
      clearTimeout(reconnectTimer)

      if (socket) {
        socket.onclose = null
        socket.close()
      }
    }
  }, [fetchMetrics])

  const stats = [
    {
      title: 'Total Incidents',
      value: metrics?.total_incidents ?? '—',
      icon: Activity,
      color: 'text-blue-600',
      bg: 'bg-blue-50',
    },
    {
      title: 'Total Anomalies',
      value: metrics?.total_anomalies ?? '—',
      icon: AlertTriangle,
      color: 'text-amber-600',
      bg: 'bg-amber-50',
    },
    {
      title: 'Linked Anomalies',
      value: metrics?.linked_anomalies ?? '—',
      icon: Database,
      color: 'text-purple-600',
      bg: 'bg-purple-50',
    },
    {
      title: 'Open Incidents',
      value: metrics?.status_distribution?.open ?? 0,
      icon: ShieldCheck,
      color: 'text-emerald-600',
      bg: 'bg-emerald-50',
    },
  ]

  const getConnectionStyle = () => {
    if (connectionStatus === 'connected') {
      return 'bg-emerald-50 text-emerald-700 border-emerald-200'
    }

    if (connectionStatus === 'connecting') {
      return 'bg-amber-50 text-amber-700 border-amber-200'
    }

    return 'bg-red-50 text-red-700 border-red-200'
  }

  const getSeverityStyle = (severity) => {
    if (severity === 'Critical') {
      return 'bg-red-100 text-red-700'
    }

    if (severity === 'High') {
      return 'bg-orange-100 text-orange-700'
    }

    return 'bg-amber-100 text-amber-700'
  }

  const getLevelStyle = (level) => {
    if (level === 'CRITICAL' || level === 'ERROR') {
      return 'text-red-600 font-semibold'
    }

    if (level === 'WARNING') {
      return 'text-amber-600 font-semibold'
    }

    return 'text-slate-600'
  }

  return (
    <div className="space-y-6">

      {/* Dashboard heading */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Dashboard
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Cloud infrastructure monitoring overview
          </p>
        </div>

        <button
          onClick={fetchMetrics}
          disabled={loading}
          className="flex items-center gap-2 rounded-lg bg-emerald-600 px-4 py-2 text-sm font-medium text-white hover:bg-emerald-700 disabled:opacity-50"
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      {/* Backend connection */}
      <div className="rounded-xl border border-emerald-200 bg-emerald-50 p-4">
        <div className="flex items-center gap-2">
          <Activity className="text-emerald-600" size={20} />

          <p className="font-semibold text-emerald-800">
            Cloud Net Monitoring System
          </p>
        </div>

        <p className="mt-1 text-sm text-emerald-700">
          Dashboard metrics and live Docker logs are connected
          to the FastAPI backend.
        </p>
      </div>

      {/* WebSocket connection status */}
      <div className={`flex flex-wrap items-center justify-between gap-3 rounded-xl border p-4 ${getConnectionStyle()}`}>
        <div className="flex items-center gap-3">
          {connectionStatus === 'connected' ? (
            <Wifi size={21} />
          ) : (
            <WifiOff size={21} />
          )}

          <div>
            <p className="font-semibold">
              Live Docker Connection
            </p>

            <p className="text-xs opacity-80">
              {connectionStatus === 'connected'
                ? 'Receiving live Docker events'
                : connectionStatus === 'connecting'
                  ? 'Connecting to WebSocket...'
                  : connectionStatus === 'error'
                    ? 'WebSocket connection error'
                    : 'Disconnected. Reconnecting...'}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 text-sm font-semibold">
          <span className={`h-2.5 w-2.5 rounded-full ${
            connectionStatus === 'connected'
              ? 'bg-emerald-500'
              : connectionStatus === 'connecting'
                ? 'bg-amber-500'
                : 'bg-red-500'
          }`} />

          {connectionStatus.toUpperCase()}
        </div>
      </div>

      {/* API error */}
      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          Backend connection failed: {error}

          <p className="mt-1">
            Check that the FastAPI server is running on port 8001.
          </p>
        </div>
      )}

      {/* Dashboard statistics */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {stats.map((stat) => {
          const Icon = stat.icon

          return (
            <div
              key={stat.title}
              className="rounded-xl border border-slate-200 bg-white p-5"
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-slate-500">
                    {stat.title}
                  </p>

                  <h2 className="mt-2 text-3xl font-bold text-slate-900">
                    {loading ? '...' : stat.value}
                  </h2>
                </div>

                <div className={`rounded-lg p-3 ${stat.bg}`}>
                  <Icon className={stat.color} size={23} />
                </div>
              </div>
            </div>
          )
        })}
      </div>

      {/* Incident distributions */}
      <div className="grid gap-6 lg:grid-cols-2">

        <section className="rounded-xl border border-slate-200 bg-white p-6">
          <h2 className="font-semibold text-slate-900">
            Incident Severity Distribution
          </h2>

          {loading ? (
            <p className="mt-4 text-sm text-slate-500">
              Loading metrics...
            </p>
          ) : metrics ? (
            <div className="mt-4 space-y-3">
              {Object.entries(metrics.severity_distribution || {}).length === 0 ? (
                <p className="text-sm text-slate-500">
                  No severity data available.
                </p>
              ) : (
                Object.entries(metrics.severity_distribution).map(
                  ([severity, count]) => (
                    <div
                      key={severity}
                      className="flex justify-between border-b border-slate-100 pb-2"
                    >
                      <span className="text-sm text-slate-600">
                        {severity}
                      </span>

                      <span className="font-semibold text-slate-900">
                        {count}
                      </span>
                    </div>
                  )
                )
              )}
            </div>
          ) : (
            <p className="mt-4 text-sm text-slate-500">
              Metrics unavailable.
            </p>
          )}
        </section>

        <section className="rounded-xl border border-slate-200 bg-white p-6">
          <h2 className="font-semibold text-slate-900">
            Incident Status Distribution
          </h2>

          {loading ? (
            <p className="mt-4 text-sm text-slate-500">
              Loading metrics...
            </p>
          ) : metrics ? (
            <div className="mt-4 space-y-3">
              {Object.entries(metrics.status_distribution || {}).length === 0 ? (
                <p className="text-sm text-slate-500">
                  No status data available.
                </p>
              ) : (
                Object.entries(metrics.status_distribution).map(
                  ([status, count]) => (
                    <div
                      key={status}
                      className="flex justify-between border-b border-slate-100 pb-2"
                    >
                      <span className="text-sm text-slate-600">
                        {status}
                      </span>

                      <span className="font-semibold text-slate-900">
                        {count}
                      </span>
                    </div>
                  )
                )
              )}
            </div>
          ) : (
            <p className="mt-4 text-sm text-slate-500">
              Metrics unavailable.
            </p>
          )}
        </section>

      </div>

      {/* Live anomaly alerts */}
      <section className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="mb-4 flex items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <AlertTriangle className="text-red-500" size={21} />

            <h2 className="font-semibold text-slate-900">
              Live Anomaly Alerts
            </h2>
          </div>

          <span className="rounded-full bg-red-50 px-3 py-1 text-xs font-semibold text-red-600">
            {liveAnomalies.length} detected
          </span>
        </div>

        {liveAnomalies.length === 0 ? (
          <div className="rounded-lg bg-slate-50 p-6 text-center">
            <ShieldCheck
              className="mx-auto text-emerald-500"
              size={30}
            />

            <p className="mt-2 text-sm font-medium text-slate-700">
              No live anomalies received yet.
            </p>

            <p className="mt-1 text-xs text-slate-500">
              Detected Docker anomalies will appear here automatically.
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            {liveAnomalies.map((item, index) => (
              <div
                key={`${item.log_record_id}-${index}`}
                className="rounded-lg border border-red-100 bg-red-50/50 p-4"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className={`rounded-full px-3 py-1 text-xs font-semibold ${getSeverityStyle(item.anomaly?.severity)}`}>
                    {item.anomaly?.severity || 'Anomaly'}
                  </span>

                  <span className="text-xs text-slate-500">
                    Log ID: {item.log_record_id ?? 'N/A'}
                  </span>
                </div>

                <p className="mt-3 text-sm font-medium text-slate-800">
                  {item.anomaly?.description}
                </p>

                <p className="mt-2 break-all text-xs text-slate-600">
                  {item.message}
                </p>

                <p className="mt-2 text-xs text-slate-400">
                  {item.timestamp
                    ? new Date(item.timestamp).toLocaleString()
                    : 'Time unavailable'}
                </p>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Live Docker logs */}
      <section className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <Radio className="text-emerald-600" size={21} />

            <h2 className="font-semibold text-slate-900">
              Live Docker Logs
            </h2>
          </div>

          <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700">
            {liveLogs.length} recent events
          </span>
        </div>

        {liveLogs.length === 0 ? (
          <div className="rounded-lg bg-slate-50 p-6 text-center">
            <Database
              className="mx-auto text-slate-400"
              size={30}
            />

            <p className="mt-2 text-sm font-medium text-slate-700">
              Waiting for Docker logs...
            </p>

            <p className="mt-1 text-xs text-slate-500">
              New Docker events will appear here in real time.
            </p>
          </div>
        ) : (
          <div className="max-h-96 space-y-3 overflow-y-auto">
            {liveLogs.map((log, index) => (
              <div
                key={`${log.log_record_id}-${index}`}
                className="rounded-lg border border-slate-100 p-3"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <span className={`text-xs ${getLevelStyle(log.level)}`}>
                      {log.level}
                    </span>

                    <span className="text-xs text-slate-400">
                      {log.container_name}
                    </span>
                  </div>

                  <span className="flex items-center gap-1 text-xs text-slate-400">
                    <Clock size={12} />

                    {log.timestamp
                      ? new Date(log.timestamp).toLocaleTimeString()
                      : 'Time unavailable'}
                  </span>
                </div>

                <p className="mt-2 break-all text-sm text-slate-700">
                  {log.message}
                </p>

                <p className="mt-2 text-xs text-slate-400">
                  Database Log ID: {log.log_record_id ?? 'N/A'}
                </p>

                {log.anomaly?.detected && (
                  <span className="mt-2 inline-block rounded-full bg-red-100 px-2 py-1 text-xs font-semibold text-red-700">
                    Anomaly detected: {log.anomaly.severity}
                  </span>
                )}
              </div>
            ))}
          </div>
        )}
      </section>

    </div>
  )
}

export default Dashboard
