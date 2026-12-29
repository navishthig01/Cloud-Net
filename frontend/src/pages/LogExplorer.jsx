
import { useEffect, useMemo, useRef, useState } from 'react'
import {
  Search,
  Upload,
  Filter,
  FileText,
  RefreshCw,
} from 'lucide-react'
import { apiRequest, getApiBaseUrl } from '../services/api'

function LogExplorer() {
  const [logs, setLogs] = useState([])
  const [search, setSearch] = useState('')
  const [level, setLevel] = useState('All')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [totalLogs, setTotalLogs] = useState(0)

  const [uploading, setUploading] = useState(false)
  const [uploadMessage, setUploadMessage] = useState('')
  const [uploadError, setUploadError] = useState('')
  const fileInputRef = useRef(null)

  const fetchLogs = async () => {
    try {
      setLoading(true)
      setError('')

      const data = await apiRequest('/api/logs?limit=100&offset=0')

      const records = Array.isArray(data)
        ? data
        : Array.isArray(data?.logs)
          ? data.logs
          : []

      setLogs(records)

      setTotalLogs(
        Array.isArray(data)
          ? data.length
          : Number(data?.total_logs ?? records.length)
      )
    } catch (err) {
      setError(err.message || 'Unable to fetch logs.')
      setLogs([])
      setTotalLogs(0)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchLogs()
  }, [])

  const handleCsvUpload = async (event) => {
    const file = event.target.files?.[0]

    if (!file) return

    setUploadMessage('')
    setUploadError('')

    if (!file.name.toLowerCase().endsWith('.csv')) {
      setUploadError('Please select a CSV file.')
      event.target.value = ''
      return
    }

    const formData = new FormData()
    formData.append('file', file)

    try {
      setUploading(true)

      const response = await fetch(
        `${getApiBaseUrl()}/api/upload/csv`,
        {
          method: 'POST',
          body: formData,
        }
      )

      const result = await response.json()

      if (!response.ok) {
        throw new Error(
          result.detail || 'CSV upload failed.'
        )
      }

      setUploadMessage(
        `Upload successful! Processed: ${result.total_processed}, Anomalies saved: ${result.anomalies_saved}, Duplicates skipped: ${result.duplicates_skipped}.`
      )

      await fetchLogs()
    } catch (err) {
      setUploadError(err.message || 'Unable to upload CSV.')
    } finally {
      setUploading(false)
      event.target.value = ''
    }
  }

  const filteredLogs = useMemo(() => {
    return logs.filter((log) => {
      const searchableText = [
        log.message,
        log.source,
        log.container_name,
        log.parsed_template,
        log.event_id,
        log.level,
        log.id,
      ]
        .filter(Boolean)
        .join(' ')
        .toLowerCase()

      const matchesSearch = searchableText.includes(
        search.toLowerCase()
      )

      const logLevel = (log.level || 'INFO').toUpperCase()

      const matchesLevel =
        level === 'All' || logLevel === level

      return matchesSearch && matchesLevel
    })
  }, [logs, search, level])

  const levelStyles = {
    INFO: 'bg-blue-100 text-blue-700',
    WARN: 'bg-amber-100 text-amber-700',
    WARNING: 'bg-amber-100 text-amber-700',
    ERROR: 'bg-red-100 text-red-700',
    CRITICAL: 'bg-red-200 text-red-800',
    DEBUG: 'bg-purple-100 text-purple-700',
  }

  const formatTimestamp = (timestamp) => {
    if (!timestamp) return 'â€”'

    const date = new Date(timestamp)

    if (Number.isNaN(date.getTime())) return timestamp

    return date.toLocaleString()
  }

  return (
    <div className="space-y-6">
      <div>
        <p className="text-sm font-medium text-blue-600">
          LOG MANAGEMENT
        </p>

        <h1 className="mt-2 text-3xl font-bold text-slate-900">
          Log Explorer
        </h1>

        <p className="mt-2 text-slate-500">
          Search, inspect and filter infrastructure log records.
        </p>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-200 bg-white p-5">
        <div>
          <h2 className="font-semibold text-slate-900">
            Database Log Records
          </h2>

          <p className="mt-1 text-sm text-slate-500">
            Showing {logs.length} of {totalLogs} loaded database records.
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={fetchLogs}
            disabled={loading || uploading}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
          >
            <RefreshCw size={17} />
            Refresh
          </button>

          <input
            ref={fileInputRef}
            type="file"
            accept=".csv,text/csv"
            className="hidden"
            onChange={handleCsvUpload}
          />

          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading}
            className="flex items-center gap-2 rounded-lg bg-emerald-600 px-4 py-2 text-sm font-medium text-white hover:bg-emerald-700 disabled:opacity-50"
          >
            <Upload size={17} />
            {uploading ? 'Uploading...' : 'Upload CSV'}
          </button>
        </div>
      </div>

      {uploadMessage && (
        <div className="rounded-lg border border-green-200 bg-green-50 p-4 text-sm text-green-700">
          {uploadMessage}
        </div>
      )}

      {uploadError && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          CSV Upload Failed: {uploadError}
        </div>
      )}

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          Backend connection failed: {error}
          <p className="mt-1">
            Make sure the FastAPI server is running on port 8001.
          </p>
        </div>
      )}

      <div className="flex flex-col gap-4 rounded-xl border border-slate-200 bg-white p-5 sm:flex-row">
        <div className="relative flex-1">
          <Search
            className="absolute left-3 top-3 text-slate-400"
            size={18}
          />

          <input
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search logs, messages or sources..."
            className="w-full rounded-lg border border-slate-300 py-2.5 pl-10 pr-4 outline-none focus:border-blue-500"
          />
        </div>

        <div className="flex items-center gap-2">
          <Filter size={18} className="text-slate-500" />

          <select
            value={level}
            onChange={(event) => setLevel(event.target.value)}
            className="rounded-lg border border-slate-300 px-4 py-2.5 outline-none focus:border-blue-500"
          >
            <option value="All">All Levels</option>
            <option value="INFO">INFO / Unspecified</option>
            <option value="WARN">WARN</option>
            <option value="ERROR">ERROR</option>
            <option value="CRITICAL">CRITICAL</option>
            <option value="DEBUG">DEBUG</option>
          </select>
        </div>
      </div>

      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">
        <div className="flex items-center gap-2 border-b border-slate-200 p-5">
          <FileText className="text-blue-600" size={20} />

          <h2 className="font-semibold text-slate-900">
            System Logs
          </h2>

          <span className="ml-auto text-sm text-slate-500">
            {filteredLogs.length} records
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-500">
              <tr>
                <th className="p-4">Timestamp</th>
                <th className="p-4">Level</th>
                <th className="p-4">Source</th>
                <th className="p-4">Container</th>
                <th className="p-4">Message</th>
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-100">
              {loading ? (
                <tr>
                  <td colSpan="5" className="p-8 text-center text-slate-500">
                    Loading database logs...
                  </td>
                </tr>
              ) : filteredLogs.length > 0 ? (
                filteredLogs.map((log) => {
                  const actualLevel = log.level
                    ? log.level.toUpperCase()
                    : null

                  const displayLevel = actualLevel || 'Unspecified'

                  return (
                    <tr key={log.id} className="hover:bg-slate-50">
                      <td className="whitespace-nowrap p-4 text-slate-500">
                        {formatTimestamp(log.timestamp)}
                      </td>

                      <td className="p-4">
                        <span
                          className={`rounded-full px-3 py-1 text-xs font-semibold ${
                            levelStyles[actualLevel] ||
                            'bg-slate-100 text-slate-700'
                          }`}
                        >
                          {displayLevel}
                        </span>
                      </td>

                      <td className="p-4 font-medium text-slate-700">
                        {log.source || 'â€”'}
                      </td>

                      <td className="p-4 text-slate-600">
                        {log.container_name || 'â€”'}
                      </td>

                      <td className="min-w-64 p-4 text-slate-600">
                        <p>{log.message || 'â€”'}</p>
                        {log.parsed_template && (
                          <p className="mt-1 text-xs text-slate-400">
                            Template: {log.parsed_template}
                          </p>
                        )}
                      </td>
                    </tr>
                  )
                })
              ) : (
                <tr>
                  <td colSpan="5" className="p-8 text-center text-slate-500">
                    {error
                      ? 'Unable to load logs.'
                      : 'No matching logs found.'}
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      <p className="text-xs text-slate-500">
        Currently displaying up to the latest 100 records. Search and
        level filters apply to the records currently loaded.
        Some records may be ML aggregate summaries rather than original log lines.
      </p>
    </div>
  )
}

export default LogExplorer

