
import { useCallback, useEffect, useState } from 'react'
import { getApiBaseUrl } from '../services/api'
import {
  ShieldCheck,
  Server,
  Activity,
  RefreshCw,
  AlertTriangle,
  Power,
  Clock,
  CheckCircle,
  XCircle,
  Zap
} from 'lucide-react'

const API_BASE = getApiBaseUrl()

async function apiRequest(url, options = {}) {
  const response = await fetch(`${API_BASE}${url}`, options)
  const raw = await response.text()

  let data = {}
  try {
    data = raw ? JSON.parse(raw) : {}
  } catch {
    data = { message: raw }
  }

  if (!response.ok) {
    const detail = data.detail || data.message
    throw new Error(
      typeof detail === 'string'
        ? detail
        : `Request failed: HTTP ${response.status}`
    )
  }

  if (data.success === false) {
    throw new Error(data.message || 'Operation was not successful.')
  }

  return data
}

function SelfHealing() {
  const [container, setContainer] = useState(null)
  const [loading, setLoading] = useState(true)
  const [checking, setChecking] = useState(false)
  const [faulting, setFaulting] = useState(false)
  const [recovering, setRecovering] = useState(false)
  const [showConfirmation, setShowConfirmation] = useState(false)
  const [message, setMessage] = useState(null)
  const [lastChecked, setLastChecked] = useState(null)

  const fetchStatus = useCallback(async (showLoading = true) => {
    if (showLoading) setLoading(true)

    try {
      const data = await apiRequest('/api/docker/status')
      const details = data.container || data

      setContainer({
        name: details.container_name || 'cloud-net-test',
        id: details.container_id || 'Unavailable',
        status: details.status || 'unknown',
        running: details.running === true,
        dockerConnected: data.docker?.connected !== false,
        image: 'cloud-net-test-service:1.0'
      })

      setLastChecked(new Date())
      return true
    } catch (error) {
      setMessage({ type: 'error', text: error.message })
      return false
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchStatus()
  }, [fetchStatus])

  const handleHealthCheck = async () => {
    setChecking(true)
    setMessage(null)

    const success = await fetchStatus(false)

    if (success) {
      setMessage({
        type: 'success',
        text: 'Docker container status fetched successfully.'
      })
    }

    setChecking(false)
  }

  const handleFaultInjection = async () => {
    setFaulting(true)
    setMessage(null)

    try {
      const data = await apiRequest('/api/docker/fault-injection', {
        method: 'POST'
      })

      setMessage({
        type: 'success',
        text: data.message || 'Fault injection request completed.'
      })

      await new Promise(resolve => setTimeout(resolve, 800))
      await fetchStatus(false)
    } catch (error) {
      setMessage({
        type: 'error',
        text: error.message || 'Fault injection failed.'
      })
      await fetchStatus(false)
    } finally {
      setFaulting(false)
    }
  }

  const handleRecovery = async () => {
    setShowConfirmation(false)
    setRecovering(true)
    setMessage(null)

    try {
      const data = await apiRequest('/api/docker/recover', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      })

      setMessage({
        type: 'success',
        text: data.message || 'Recovery request completed successfully.'
      })

      await new Promise(resolve => setTimeout(resolve, 800))
      await fetchStatus(false)
    } catch (error) {
      setMessage({
        type: 'error',
        text: error.message || 'Recovery failed.'
      })
      await fetchStatus(false)
    } finally {
      setRecovering(false)
    }
  }

  const isRunning = container?.running === true
  const busy = loading || checking || faulting || recovering

  return (
    <div className="space-y-6">
      <div>
        <p className="text-sm font-medium text-blue-600">
          AUTOMATED RECOVERY
        </p>
        <h1 className="mt-2 text-3xl font-bold text-slate-900">
          Self-Healing Management
        </h1>
        <p className="mt-2 text-slate-500">
          Monitor Docker containers and perform controlled recovery operations.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-5 sm:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <Server className="text-blue-600" size={25} />
          <p className="mt-4 text-sm text-slate-500">
            Registered Containers
          </p>
          <h2 className="mt-1 text-3xl font-bold text-slate-900">1</h2>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <ShieldCheck className="text-green-600" size={25} />
          <p className="mt-4 text-sm text-slate-500">
            Running Containers
          </p>
          <h2 className="mt-1 text-3xl font-bold text-slate-900">
            {loading ? '...' : isRunning ? '1' : '0'}
          </h2>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <AlertTriangle className="text-amber-600" size={25} />
          <p className="mt-4 text-sm text-slate-500">
            Stopped / Unavailable
          </p>
          <h2 className="mt-1 text-3xl font-bold text-slate-900">
            {loading ? '...' : isRunning ? '0' : '1'}
          </h2>
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="text-lg font-semibold text-slate-900">
              Registered Docker Container
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              Allowlisted test service
            </p>
          </div>

          <span className={`flex items-center gap-2 rounded-full px-3 py-1.5 text-sm font-semibold ${
            loading
              ? 'bg-slate-100 text-slate-600'
              : isRunning
                ? 'bg-green-100 text-green-700'
                : 'bg-red-100 text-red-700'
          }`}>
            <span className={`h-2 w-2 rounded-full ${
              loading ? 'bg-slate-400' : isRunning ? 'bg-green-500' : 'bg-red-500'
            }`} />
            {loading ? 'Checking...' : container?.status || 'Unavailable'}
          </span>
        </div>

        <div className="mt-6 grid grid-cols-1 gap-5 border-t border-slate-100 pt-6 sm:grid-cols-2">
          <div>
            <p className="text-xs text-slate-500">Container Name</p>
            <p className="mt-1 font-semibold text-slate-800">
              {container?.name || 'cloud-net-test'}
            </p>
          </div>

          <div>
            <p className="text-xs text-slate-500">Container ID</p>
            <p className="mt-1 break-all font-semibold text-slate-800">
              {container?.id || 'Loading...'}
            </p>
          </div>

          <div>
            <p className="text-xs text-slate-500">Docker Connection</p>
            <p className={`mt-1 font-medium ${
              container?.dockerConnected ? 'text-green-700' : 'text-red-600'
            }`}>
              {loading ? 'Checking...' : container?.dockerConnected ? 'Connected' : 'Disconnected'}
            </p>
          </div>

          <div>
            <p className="text-xs text-slate-500">Container Health</p>
            <p className={`mt-1 flex items-center gap-2 font-medium ${
              isRunning ? 'text-green-700' : 'text-red-600'
            }`}>
              <Activity size={17} />
              {loading ? 'Checking...' : isRunning ? 'Container is running' : 'Container is stopped'}
            </p>
          </div>

          <div>
            <p className="text-xs text-slate-500">Recovery Policy</p>
            <p className="mt-1 font-medium text-slate-800">
              Maximum 2 attempts / 60-second cooldown
            </p>
          </div>

          <div>
            <p className="text-xs text-slate-500">Last Checked</p>
            <p className="mt-1 font-medium text-slate-800">
              {lastChecked ? lastChecked.toLocaleTimeString() : 'Not checked'}
            </p>
          </div>
        </div>

        <div className="mt-6 flex flex-wrap gap-3 border-t border-slate-100 pt-6">
          <button
            type="button"
            onClick={handleHealthCheck}
            disabled={busy}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <RefreshCw size={17} className={checking ? 'animate-spin' : ''} />
            {checking ? 'Checking...' : 'Check Health'}
          </button>

          <button
            type="button"
            onClick={handleFaultInjection}
            disabled={busy || !isRunning}
            className="flex items-center gap-2 rounded-lg bg-amber-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-amber-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Zap size={17} />
            {faulting ? 'Injecting Fault...' : 'Inject Fault'}
          </button>

          <button
            type="button"
            onClick={() => setShowConfirmation(true)}
            disabled={busy || isRunning || !container}
            className="flex items-center gap-2 rounded-lg bg-green-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-green-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Power size={17} />
            {recovering ? 'Recovering...' : 'Recover'}
          </button>
        </div>

        {message && (
          <div className={`mt-4 flex items-start gap-2 rounded-lg p-4 text-sm ${
            message.type === 'success'
              ? 'bg-green-50 text-green-800'
              : 'bg-red-50 text-red-800'
          }`}>
            {message.type === 'success'
              ? <CheckCircle size={18} className="shrink-0" />
              : <XCircle size={18} className="shrink-0" />
            }
            <p>{message.text}</p>
          </div>
        )}
      </div>

      {showConfirmation && (
        <div className="rounded-xl border border-amber-300 bg-amber-50 p-5">
          <h3 className="font-semibold text-amber-900">
            Confirm Recovery
          </h3>
          <p className="mt-2 text-sm text-amber-800">
            The backend will attempt to restart the stopped allowlisted
            cloud-net-test container and verify its health.
          </p>
          <div className="mt-4 flex gap-3">
            <button
              type="button"
              onClick={handleRecovery}
              disabled={recovering}
              className="rounded-lg bg-green-600 px-4 py-2 text-sm font-medium text-white hover:bg-green-700 disabled:opacity-50"
            >
              Confirm Recovery
            </button>
            <button
              type="button"
              onClick={() => setShowConfirmation(false)}
              className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700"
            >
              Cancel
            </button>
          </div>
        </div>
      )}

      <div className="rounded-xl border border-amber-200 bg-amber-50 p-5">
        <div className="flex items-start gap-3">
          <AlertTriangle className="mt-0.5 shrink-0 text-amber-600" size={21} />
          <div>
            <h3 className="font-semibold text-amber-900">
              Controlled Recovery Environment
            </h3>
            <p className="mt-1 text-sm text-amber-800">
              Recovery operations are restricted to registered test containers.
              Only approved actions are permitted by the backend.
            </p>
          </div>
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="flex items-center gap-3">
          <Clock className="text-blue-600" size={22} />
          <h2 className="font-semibold text-slate-900">
            Recovery Policy Information
          </h2>
        </div>

        <ul className="mt-5 space-y-3 text-sm text-slate-600">
          <li>â€¢ Only allowlisted containers can be recovered.</li>
          <li>â€¢ Maximum 2 recovery attempts per cooldown window.</li>
          <li>â€¢ Cooldown duration: 60 seconds.</li>
          <li>â€¢ Application health verification is handled by the backend.</li>
          <li>â€¢ Recovery actions are recorded in PostgreSQL.</li>
        </ul>
      </div>

      <p className="text-xs text-slate-400">
        Container status is fetched from the live Docker status API.
      </p>
    </div>
  )
}

export default SelfHealing


