
import { useEffect, useState } from 'react'
import { getApiBaseUrl } from '../services/api'
import {
  BrainCircuit,
  Target,
  Activity,
  TrendingUp,
  BarChart3
} from 'lucide-react'

const API_URL = `${getApiBaseUrl()}/api/ml/model-performance`

function MetricCard({ title, value, icon: Icon, description }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5">
      <Icon size={24} className="text-blue-600" />
      <p className="mt-4 text-sm text-slate-500">{title}</p>
      <h2 className="mt-1 text-3xl font-bold text-slate-900">{value}</h2>
      <p className="mt-1 text-xs text-slate-400">{description}</p>
    </div>
  )
}

function formatPercent(value) {
  return `${(value * 100).toFixed(2)}%`
}

function ModelPerformance() {
  const [selectedModel, setSelectedModel] = useState('All')
  const [performance, setPerformance] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true

    async function fetchPerformance() {
      try {
        setLoading(true)
        setError('')

        const response = await fetch(API_URL)

        if (!response.ok) {
          throw new Error(
            `Unable to load model performance. Server returned ${response.status}.`
          )
        }

        const data = await response.json()

        if (!data.models || Object.keys(data.models).length === 0) {
          throw new Error('No model evaluation results are available.')
        }

        if (active) {
          setPerformance(data)
        }
      } catch (err) {
        if (active) {
          setError(err.message || 'Failed to load model performance.')
        }
      } finally {
        if (active) {
          setLoading(false)
        }
      }
    }

    fetchPerformance()

    return () => {
      active = false
    }
  }, [])

  if (loading) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-8 text-center">
        <p className="text-slate-600">
          Loading model evaluation results...
        </p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="rounded-xl border border-red-200 bg-white p-6">
        <h2 className="font-semibold text-red-700">
          Model Performance Unavailable
        </h2>
        <p className="mt-2 text-sm text-slate-600">{error}</p>
        <p className="mt-2 text-xs text-slate-400">
          Check whether the Cloud Net backend is running.
        </p>
        <button
          onClick={() => window.location.reload()}
          className="mt-4 rounded-lg bg-blue-600 px-4 py-2 text-sm text-white hover:bg-blue-700"
        >
          Retry
        </button>
      </div>
    )
  }

  const models = Object.entries(performance.models).map(
    ([key, metrics]) => ({
      id: key,
      name: metrics.model,
      accuracy: metrics.accuracy,
      precision: metrics.precision,
      recall: metrics.recall,
      f1: metrics.f1_score,
      roc: metrics.roc_auc,
      pr: metrics.pr_auc,
      confusionMatrix: metrics.confusion_matrix,
      status: 'Trained'
    })
  )

  const filteredModels = models.filter((model) => {
    return selectedModel === 'All' || model.id === selectedModel
  })

  const bestAccuracy = [...models].sort(
    (a, b) => b.accuracy - a.accuracy
  )[0]

  const bestRecall = [...models].sort(
    (a, b) => b.recall - a.recall
  )[0]

  const bestRoc = [...models].sort(
    (a, b) => b.roc - a.roc
  )[0]

  return (
    <div className="space-y-6">

      <div>
        <p className="text-sm font-medium text-blue-600">
          MACHINE LEARNING
        </p>

        <h1 className="mt-2 text-3xl font-bold text-slate-900">
          Model Performance
        </h1>

        <p className="mt-2 text-slate-500">
          Evaluate trained machine learning models using saved evaluation metrics.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">

        <MetricCard
          title="Models Trained"
          value={models.length}
          icon={BrainCircuit}
          description={performance.dataset}
        />

        <MetricCard
          title="Best Accuracy"
          value={formatPercent(bestAccuracy.accuracy)}
          icon={Target}
          description={bestAccuracy.name}
        />

        <MetricCard
          title="Best Recall"
          value={formatPercent(bestRecall.recall)}
          icon={Activity}
          description={bestRecall.name}
        />

        <MetricCard
          title="Best ROC-AUC"
          value={formatPercent(bestRoc.roc)}
          icon={TrendingUp}
          description={bestRoc.name}
        />

      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5">

        <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
          <div>
            <h2 className="text-lg font-semibold text-slate-900">
              Model Comparison
            </h2>

            <p className="mt-1 text-sm text-slate-500">
              Actual evaluation metrics from the {performance.dataset} benchmark.
            </p>
          </div>

          <select
            value={selectedModel}
            onChange={(event) => setSelectedModel(event.target.value)}
            className="rounded-lg border border-slate-300 px-4 py-2"
          >
            <option value="All">All Models</option>

            {models.map((model) => (
              <option key={model.id} value={model.id}>
                {model.name}
              </option>
            ))}
          </select>
        </div>

        <div className="mt-5 overflow-x-auto">
          <table className="w-full text-left text-sm">

            <thead className="bg-slate-50 text-slate-500">
              <tr>
                <th className="p-4">Model</th>
                <th className="p-4">Accuracy</th>
                <th className="p-4">Precision</th>
                <th className="p-4">Recall</th>
                <th className="p-4">F1 Score</th>
                <th className="p-4">ROC-AUC</th>
                <th className="p-4">Status</th>
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-100">

              {filteredModels.map((model) => (
                <tr key={model.id} className="hover:bg-slate-50">

                  <td className="whitespace-nowrap p-4 font-semibold text-slate-800">
                    {model.name}
                  </td>

                  <td className="p-4">{formatPercent(model.accuracy)}</td>
                  <td className="p-4">{formatPercent(model.precision)}</td>
                  <td className="p-4">{formatPercent(model.recall)}</td>
                  <td className="p-4">{formatPercent(model.f1)}</td>
                  <td className="p-4">{formatPercent(model.roc)}</td>

                  <td className="p-4">
                    <span className="rounded-full bg-green-100 px-3 py-1 text-xs font-semibold text-green-700">
                      {model.status}
                    </span>
                  </td>

                </tr>
              ))}

              {filteredModels.length === 0 && (
                <tr>
                  <td colSpan="7" className="p-6 text-center text-slate-500">
                    No model found.
                  </td>
                </tr>
              )}

            </tbody>
          </table>
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5">

        <div className="flex items-center gap-3">
          <BarChart3 className="text-blue-600" size={22} />

          <h2 className="font-semibold text-slate-900">
            Evaluation Information
          </h2>
        </div>

        <div className="mt-4 space-y-2 text-sm text-slate-600">
          <p><strong>Dataset:</strong> {performance.dataset}</p>
          <p><strong>Training split:</strong> {performance.training_split}%</p>
          <p><strong>Testing split:</strong> {performance.testing_split}%</p>
          <p><strong>Feature count:</strong> {performance.feature_count}</p>
          <p>
            <strong>Models:</strong>{' '}
            {models.map((model) => model.name).join(', ')}
          </p>
        </div>

        <p className="mt-4 text-xs text-slate-400">
          Metrics are loaded from the backend evaluation results file.
          Benchmark scores do not guarantee real-world performance.
        </p>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5">
        <h2 className="font-semibold text-slate-900">
          Confusion Matrix
        </h2>

        <p className="mt-1 text-sm text-slate-500">
          Actual evaluation results: rows represent actual classes
          (Normal, Anomaly), columns represent predicted classes
          (Normal, Anomaly).
        </p>

        <div className="mt-4 space-y-4">
          {filteredModels.map((model) => (
            <div key={model.id}>
              <h3 className="mb-2 text-sm font-semibold text-slate-800">
                {model.name}
              </h3>

              <div className="overflow-x-auto">
                <table className="w-full max-w-lg text-center text-sm">
                  <thead className="bg-slate-50 text-slate-500">
                    <tr>
                      <th className="p-3">Actual / Predicted</th>
                      <th className="p-3">Normal</th>
                      <th className="p-3">Anomaly</th>
                    </tr>
                  </thead>

                  <tbody className="divide-y divide-slate-100">
                    {model.confusionMatrix.map((row, index) => (
                      <tr key={index}>
                        <td className="p-3 font-medium text-slate-700">
                          {index === 0 ? 'Normal' : 'Anomaly'}
                        </td>
                        {row.map((value, columnIndex) => (
                          <td key={columnIndex} className="p-3">
                            {value.toLocaleString()}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          ))}
        </div>
      </div>

    </div>
  )
}

export default ModelPerformance


