
import { useState } from 'react'
import {
  GitBranch,
  AlertTriangle,
  Search,
  Activity,
  Server,
  ChevronRight
} from 'lucide-react'

const sampleIncidents = [
  {
    id: 1,
    title: 'HDFS Block Processing Anomaly',
    service: 'HDFS',
    severity: 'High',
    status: 'Open',
    rootCause: 'Undetermined',
    confidence: 0,
    evidence: [
      '164 anomalies linked to this incident',
      'Root cause could not be established from available evidence'
    ]
  },
  {
    id: 2,
    title: 'OpenStack Instance Anomaly',
    service: 'OpenStack',
    severity: 'Medium',
    status: 'Under Review',
    rootCause: 'Pending Analysis',
    confidence: 0,
    evidence: [
      'Incident requires further log investigation'
    ]
  }
]

function RootCauseAnalysis() {
  const [selectedIncident, setSelectedIncident] = useState(sampleIncidents[0])
  const [search, setSearch] = useState('')

  const filteredIncidents = sampleIncidents.filter((incident) =>
    incident.title.toLowerCase().includes(search.toLowerCase()) ||
    incident.service.toLowerCase().includes(search.toLowerCase())
  )

  const severityStyles = {
    High: 'bg-red-100 text-red-700',
    Medium: 'bg-amber-100 text-amber-700',
    Low: 'bg-blue-100 text-blue-700'
  }

  return (
    <div className="space-y-6">

      <div>
        <p className="text-sm font-medium text-blue-600">INCIDENT INTELLIGENCE</p>
        <h1 className="mt-2 text-3xl font-bold text-slate-900">
          Root Cause Analysis
        </h1>
        <p className="mt-2 text-slate-500">
          Investigate incidents and examine possible root causes.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-5 sm:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <AlertTriangle className="text-red-600" size={24} />
          <p className="mt-4 text-sm text-slate-500">Sample Incidents</p>
          <h2 className="mt-1 text-3xl font-bold text-slate-900">2</h2>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <Activity className="text-amber-600" size={24} />
          <p className="mt-4 text-sm text-slate-500">Under Investigation</p>
          <h2 className="mt-1 text-3xl font-bold text-slate-900">1</h2>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <GitBranch className="text-blue-600" size={24} />
          <p className="mt-4 text-sm text-slate-500">Confirmed Root Causes</p>
          <h2 className="mt-1 text-3xl font-bold text-slate-900">0</h2>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-5">

        <div className="space-y-4 xl:col-span-2">
          <div className="rounded-xl border border-slate-200 bg-white p-5">
            <h2 className="font-semibold text-slate-900">
              Incident List
            </h2>

            <div className="relative mt-4">
              <Search className="absolute left-3 top-3 text-slate-400" size={18} />
              <input
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="Search incidents..."
                className="w-full rounded-lg border border-slate-300 py-2.5 pl-10 pr-3 outline-none focus:border-blue-500"
              />
            </div>

            <div className="mt-4 space-y-3">
              {filteredIncidents.map((incident) => (
                <button
                  key={incident.id}
                  onClick={() => setSelectedIncident(incident)}
                  className={`w-full rounded-lg border p-4 text-left transition ${
                    selectedIncident.id === incident.id
                      ? 'border-blue-500 bg-blue-50'
                      : 'border-slate-200 hover:bg-slate-50'
                  }`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <h3 className="text-sm font-semibold text-slate-800">
                      {incident.title}
                    </h3>
                    <ChevronRight size={18} className="shrink-0 text-slate-400" />
                  </div>

                  <div className="mt-3 flex items-center justify-between">
                    <span className="text-xs text-slate-500">
                      {incident.service}
                    </span>

                    <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${severityStyles[incident.severity]}`}>
                      {incident.severity}
                    </span>
                  </div>
                </button>
              ))}

              {filteredIncidents.length === 0 && (
                <p className="py-5 text-center text-sm text-slate-500">
                  No incidents found.
                </p>
              )}
            </div>
          </div>
        </div>

        <div className="xl:col-span-3">
          <div className="rounded-xl border border-slate-200 bg-white p-6">

            <div className="flex items-center gap-3 border-b border-slate-100 pb-5">
              <div className="rounded-lg bg-blue-100 p-3 text-blue-600">
                <GitBranch size={24} />
              </div>

              <div>
                <h2 className="font-semibold text-slate-900">
                  Incident Investigation
                </h2>
                <p className="text-sm text-slate-500">
                  Incident #{selectedIncident.id}
                </p>
              </div>
            </div>

            <div className="mt-6">
              <p className="text-sm text-slate-500">Selected Incident</p>
              <h3 className="mt-1 text-lg font-bold text-slate-900">
                {selectedIncident.title}
              </h3>
            </div>

            <div className="mt-6 rounded-lg bg-slate-50 p-5">
              <p className="text-sm font-medium text-slate-500">
                Possible Root Cause
              </p>

              <h3 className="mt-2 text-xl font-bold text-slate-800">
                {selectedIncident.rootCause}
              </h3>

              <p className="mt-2 text-sm text-slate-500">
                Current analysis confidence: {selectedIncident.confidence}%
              </p>
            </div>

            <div className="mt-6">
              <h3 className="font-semibold text-slate-900">
                Supporting Evidence
              </h3>

              <div className="mt-3 space-y-3">
                {selectedIncident.evidence.map((item, index) => (
                  <div key={index} className="flex gap-3 rounded-lg border border-slate-200 p-4">
                    <Server size={19} className="shrink-0 text-blue-600" />
                    <p className="text-sm text-slate-600">{item}</p>
                  </div>
                ))}
              </div>
            </div>

            <div className="mt-6 rounded-lg border border-amber-200 bg-amber-50 p-4">
              <p className="text-sm text-amber-800">
                Root cause is not confirmed. Additional log and metrics evidence
                is required before recommending a recovery action.
              </p>
            </div>

          </div>
        </div>

      </div>

      <p className="text-xs text-slate-400">
        Illustrative UI data. Live incident and RCA API integration is pending.
      </p>

    </div>
  )
}

export default RootCauseAnalysis
