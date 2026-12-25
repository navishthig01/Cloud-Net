
import { useEffect, useState } from 'react'
import {
  AlertTriangle,
  Search,
  Activity,
  ShieldAlert,
  RefreshCw,
} from 'lucide-react'
import { apiRequest } from '../services/api'

function AnomalyMonitoring() {
  const [anomalies, setAnomalies] = useState([])
  const [search, setSearch] = useState('')
  const [severity, setSeverity] = useState('All')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const fetchAnomalies = async () => {
    try {
      setLoading(true)
      setError('')

      const data = await apiRequest('/api/anomalies?limit=100&offset=0')

      // Backend directly returns an array.
      // Also support an object response if API changes later.
      const records = Array.isArray(data)
        ? data
        : Array.isArray(data?.anomalies)
          ? data.anomalies
          : []

      setAnomalies(records)
    } catch (err) {
      setError(err.message || 'Unable to load anomalies.')
      setAnomalies([])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchAnomalies()
  }, [])

  const filteredAnomalies = anomalies.filter((item) => {
    const searchableText = [
      item.id,
      item.description,
      item.detection_model,
      item.severity,
      item.incident_id,
      item.log_record_id,
    ]
      .filter(Boolean)
      .join(' ')
      .toLowerCase()

    const matchesSearch = searchableText.includes(
      search.toLowerCase()
    )

    const matchesSeverity =
      severity === 'All' || item.severity === severity

    return matchesSearch && matchesSeverity
  })

  const highSeverity = anomalies.filter(
    (item) => item.severity === 'High'
  ).length

  const linkedAnomalies = anomalies.filter(
    (item) => item.incident_id !== null &&
      item.incident_id !== undefined
  ).length

  const severityStyles = {
    High: 'bg-red-100 text-red-700',
    Medium: 'bg-amber-100 text-amber-700',
    Low: 'bg-blue-100 text-blue-700',
  }

  return (
    <div className="space-y-6">

      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <p className="text-sm font-medium text-blue-600">
            AI MONITORING
          </p>

          <h1 className="mt-2 text-3xl font-bold text-slate-900">
            Anomaly Monitoring
          </h1>

          <p className="mt-2 text-slate-500">
            Monitor unusual patterns detected in infrastructure logs.
          </p>
        </div>

        <button
          onClick={fetchAnomalies}
          disabled={loading}
          className="flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
        >
          <RefreshCw size={17} />
          Refresh
        </button>
      </div>

      <div className="grid grid-cols-1 gap-5 sm:grid-cols-3">

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <Activity className="text-blue-600" size={25} />

          <p className="mt-4 text-sm text-slate-500">
            Total Anomalies
          </p>

          <h2 className="mt-1 text-3xl font-bold text-slate-900">
            {anomalies.length}
          </h2>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <AlertTriangle className="text-red-600" size={25} />

          <p className="mt-4 text-sm text-slate-500">
            High Severity
          </p>

          <h2 className="mt-1 text-3xl font-bold text-slate-900">
            {highSeverity}
          </h2>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <ShieldAlert className="text-amber-600" size={25} />

          <p className="mt-4 text-sm text-slate-500">
            Linked to Incidents
          </p>

          <h2 className="mt-1 text-3xl font-bold text-slate-900">
            {linkedAnomalies}
          </h2>
        </div>

      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5">
        <h2 className="mb-4 font-semibold text-slate-900">
          Filter Anomalies
        </h2>

        <div className="flex flex-col gap-4 sm:flex-row">

          <div className="relative flex-1">
            <Search
              className="absolute left-3 top-3 text-slate-400"
              size={18}
            />

            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search anomaly, model or description..."
              className="w-full rounded-lg border border-slate-300 py-2.5 pl-10 pr-4 outline-none focus:border-blue-500"
            />
          </div>

          <select
            value={severity}
            onChange={(event) => setSeverity(event.target.value)}
            className="rounded-lg border border-slate-300 px-4 py-2.5"
          >
            <option value="All">All Severities</option>
            <option value="High">High</option>
            <option value="Medium">Medium</option>
            <option value="Low">Low</option>
          </select>

        </div>
      </div>

      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">

        <div className="border-b border-slate-200 p-5">
          <h2 className="font-semibold text-slate-900">
            Detected Anomalies
          </h2>

          <p className="mt-1 text-sm text-slate-500">
            Live anomaly records fetched from PostgreSQL.
          </p>
        </div>

        {error && (
          <div className="m-5 rounded-lg bg-red-50 p-4 text-sm text-red-700">
            {error}
          </div>
        )}

        {loading ? (
          <div className="p-10 text-center text-slate-500">
            Loading anomalies...
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">

              <thead className="bg-slate-50 text-slate-500">
                <tr>
                  <th className="p-4">ID</th>
                  <th className="p-4">Detection Model</th>
                  <th className="p-4">Anomaly Score</th>
                  <th className="p-4">Severity</th>
                  <th className="p-4">Incident</th>
                  <th className="p-4">Detected At</th>
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-100">
                {filteredAnomalies.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-50">

                    <td className="p-4 font-medium text-slate-800">
                      #{item.id}
                    </td>

                    <td className="p-4 text-slate-600">
                      <p className="font-medium">
                        {item.detection_model || 'Unknown'}
                      </p>
                      <p className="text-xs text-slate-400">
                        Log Record #{item.log_record_id ?? 'N/A'}
                      </p>
                    </td>

                    <td className="p-4 font-semibold text-slate-700">
                      {Number(item.anomaly_score ?? 0).toFixed(2)}
                    </td>

                    <td className="p-4">
                      <span
                        className={`rounded-full px-3 py-1 text-xs font-semibold ${
                          severityStyles[item.severity] ||
                          'bg-slate-100 text-slate-600'
                        }`}
                      >
                        {item.severity || 'Unknown'}
                      </span>
                    </td>

                    <td className="p-4 text-slate-600">
                      {item.incident_id
                        ? `#${item.incident_id}`
                        : 'Not linked'}
                    </td>

                    <td className="p-4 text-slate-500">
                      {item.detected_at
                        ? new Date(item.detected_at).toLocaleString()
                        : 'N/A'}
                    </td>

                  </tr>
                ))}

                {filteredAnomalies.length === 0 && (
                  <tr>
                    <td
                      colSpan="6"
                      className="p-8 text-center text-slate-500"
                    >
                      No matching anomalies found.
                    </td>
                  </tr>
                )}
              </tbody>

            </table>
          </div>
        )}

      </div>

    </div>
  )
}

export default AnomalyMonitoring
