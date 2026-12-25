
import { useState } from 'react'
import {
  History,
  Search,
  CheckCircle,
  XCircle,
  Clock,
  Activity
} from 'lucide-react'

const sampleHistory = [
  {
    id: 1,
    container: 'cloud-net-test',
    action: 'Container Restart',
    status: 'Success',
    health: 'Healthy',
    started: '2026-12-24 10:30:00',
    finished: '2026-12-24 10:30:08'
  },
  {
    id: 2,
    container: 'cloud-net-test',
    action: 'Container Restart',
    status: 'Success',
    health: 'Healthy',
    started: '2026-12-24 11:15:00',
    finished: '2026-12-24 11:15:09'
  },
  {
    id: 3,
    container: 'cloud-net-test',
    action: 'Recovery Attempt',
    status: 'Failed',
    health: 'Unhealthy',
    started: '2026-12-24 12:00:00',
    finished: '2026-12-24 12:00:30'
  }
]

function RecoveryHistory() {
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('All')

  const filteredHistory = sampleHistory.filter((item) => {
    const matchesSearch = item.container
      .toLowerCase()
      .includes(search.toLowerCase())

    const matchesStatus =
      status === 'All' || item.status === status

    return matchesSearch && matchesStatus
  })

  return (
    <div className="space-y-6">
      <div>
        <p className="text-sm font-medium text-blue-600">
          RECOVERY AUDIT
        </p>

        <h1 className="mt-2 text-3xl font-bold text-slate-900">
          Recovery History
        </h1>

        <p className="mt-2 text-slate-500">
          Review previously executed recovery operations and health checks.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-5 sm:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <History className="text-blue-600" size={25} />
          <p className="mt-4 text-sm text-slate-500">Sample Actions</p>
          <h2 className="mt-1 text-3xl font-bold text-slate-900">3</h2>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <CheckCircle className="text-green-600" size={25} />
          <p className="mt-4 text-sm text-slate-500">Successful</p>
          <h2 className="mt-1 text-3xl font-bold text-slate-900">2</h2>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <XCircle className="text-red-600" size={25} />
          <p className="mt-4 text-sm text-slate-500">Failed</p>
          <h2 className="mt-1 text-3xl font-bold text-slate-900">1</h2>
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5">
        <h2 className="font-semibold text-slate-900">
          Filter Recovery Records
        </h2>

        <div className="mt-4 flex flex-col gap-4 sm:flex-row">
          <div className="relative flex-1">
            <Search
              className="absolute left-3 top-3 text-slate-400"
              size={18}
            />

            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search container..."
              className="w-full rounded-lg border border-slate-300 py-2.5 pl-10 pr-4 outline-none focus:border-blue-500"
            />
          </div>

          <select
            value={status}
            onChange={(event) => setStatus(event.target.value)}
            className="rounded-lg border border-slate-300 px-4 py-2.5"
          >
            <option value="All">All Statuses</option>
            <option value="Success">Success</option>
            <option value="Failed">Failed</option>
          </select>
        </div>
      </div>

      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">
        <div className="flex items-center gap-3 border-b border-slate-200 p-5">
          <Activity className="text-blue-600" size={21} />

          <div>
            <h2 className="font-semibold text-slate-900">
              Recovery Records
            </h2>
            <p className="text-xs text-slate-500">
              Sample interface data - live API integration pending.
            </p>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-500">
              <tr>
                <th className="p-4">Container</th>
                <th className="p-4">Action</th>
                <th className="p-4">Status</th>
                <th className="p-4">Health</th>
                <th className="p-4">Started At</th>
                <th className="p-4">Finished At</th>
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-100">
              {filteredHistory.map((item) => (
                <tr key={item.id} className="hover:bg-slate-50">
                  <td className="whitespace-nowrap p-4 font-medium text-slate-800">
                    {item.container}
                  </td>

                  <td className="whitespace-nowrap p-4 text-slate-600">
                    {item.action}
                  </td>

                  <td className="p-4">
                    <span
                      className={`rounded-full px-3 py-1 text-xs font-semibold ${
                        item.status === 'Success'
                          ? 'bg-green-100 text-green-700'
                          : 'bg-red-100 text-red-700'
                      }`}
                    >
                      {item.status}
                    </span>
                  </td>

                  <td className="p-4">
                    <span
                      className={`text-xs font-semibold ${
                        item.health === 'Healthy'
                          ? 'text-green-700'
                          : 'text-red-700'
                      }`}
                    >
                      {item.health}
                    </span>
                  </td>

                  <td className="whitespace-nowrap p-4 text-slate-500">
                    {item.started}
                  </td>

                  <td className="whitespace-nowrap p-4 text-slate-500">
                    {item.finished}
                  </td>
                </tr>
              ))}

              {filteredHistory.length === 0 && (
                <tr>
                  <td colSpan="6" className="p-8 text-center text-slate-500">
                    No recovery records found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      <div className="flex items-center gap-2 text-xs text-slate-400">
        <Clock size={15} />
        Recovery records will be loaded from PostgreSQL through FastAPI.
      </div>
    </div>
  )
}

export default RecoveryHistory
