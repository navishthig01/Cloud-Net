
import { useEffect, useState } from 'react'
import {
  Settings as SettingsIcon,
  Bell,
  ShieldCheck,
  Database,
  Save,
  RotateCcw,
} from 'lucide-react'
import { apiRequest } from '../services/api'

const DEFAULT_SETTINGS = {
  notifications_enabled: true,
  auto_healing_enabled: true,
  health_checks_enabled: true,
  max_recovery_attempts: 2,
  cooldown_seconds: 60,
}

function Settings() {
  const [notifications, setNotifications] = useState(true)
  const [autoHealing, setAutoHealing] = useState(true)
  const [healthChecks, setHealthChecks] = useState(true)
  const [maxAttempts, setMaxAttempts] = useState(2)
  const [cooldown, setCooldown] = useState(60)

  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  const applySettings = (settings) => {
    setNotifications(settings.notifications_enabled)
    setAutoHealing(settings.auto_healing_enabled)
    setHealthChecks(settings.health_checks_enabled)
    setMaxAttempts(settings.max_recovery_attempts)
    setCooldown(settings.cooldown_seconds)
  }

  useEffect(() => {
    const loadSettings = async () => {
      try {
        setLoading(true)
        setError('')

        const data = await apiRequest('/api/settings')
        applySettings(data)
      } catch (err) {
        setError('Unable to load settings from the backend.')
      } finally {
        setLoading(false)
      }
    }

    loadSettings()
  }, [])

  const handleSave = async () => {
    if (
      !Number.isInteger(maxAttempts) ||
      maxAttempts < 1 ||
      maxAttempts > 2
    ) {
      setError('Maximum recovery attempts must be between 1 and 2.')
      return
    }

    if (!Number.isInteger(cooldown) || cooldown < 60) {
      setError('Cooldown must be at least 60 seconds.')
      return
    }

    try {
      setSaving(true)
      setMessage('')
      setError('')

      const data = await apiRequest('/api/settings', {
        method: 'PUT',
        body: JSON.stringify({
          notifications_enabled: notifications,
          auto_healing_enabled: autoHealing,
          health_checks_enabled: healthChecks,
          max_recovery_attempts: maxAttempts,
          cooldown_seconds: cooldown,
        }),
      })

      if (data.settings) {
        applySettings(data.settings)
      }

      setMessage('Settings saved successfully to the database.')
    } catch (err) {
      setError(err.message || 'Unable to save settings.')
    } finally {
      setSaving(false)
    }
  }

  const handleReset = () => {
    applySettings(DEFAULT_SETTINGS)
    setMessage('Default values restored. Click Save Settings to store them.')
    setError('')
  }

  const Toggle = ({ label, description, checked, onChange }) => (
    <div className="flex items-center justify-between gap-4 py-4">
      <div>
        <h3 className="font-medium text-slate-800">{label}</h3>
        <p className="mt-1 text-sm text-slate-500">{description}</p>
      </div>

      <button
        type="button"
        onClick={() => onChange(!checked)}
        disabled={loading || saving}
        className={`relative h-6 w-11 shrink-0 rounded-full transition disabled:cursor-not-allowed disabled:opacity-50 ${
          checked ? 'bg-emerald-600' : 'bg-slate-300'
        }`}
        aria-pressed={checked}
      >
        <span
          className={`absolute top-1 h-4 w-4 rounded-full bg-white transition ${
            checked ? 'left-6' : 'left-1'
          }`}
        />
      </button>
    </div>
  )

  if (loading) {
    return (
      <div className="rounded-xl border border-slate-200 bg-white p-6 text-slate-600">
        Loading settings from database...
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <div className="flex items-center gap-3">
          <SettingsIcon size={28} className="text-emerald-600" />
          <h1 className="text-2xl font-bold text-slate-900">Settings</h1>
        </div>

        <p className="mt-2 text-sm text-slate-500">
          Manage monitoring, self-healing and system preferences.
        </p>
      </div>

      {message && (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-700">
          {message}
        </div>
      )}

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      <section className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="flex items-center gap-3 border-b border-slate-100 pb-4">
          <Bell className="text-emerald-600" />
          <div>
            <h2 className="font-semibold text-slate-900">Notifications</h2>
            <p className="text-sm text-slate-500">
              Control system notification preferences.
            </p>
          </div>
        </div>

        <Toggle
          label="Anomaly Notifications"
          description="Receive notifications when anomalies are detected."
          checked={notifications}
          onChange={setNotifications}
        />
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="flex items-center gap-3 border-b border-slate-100 pb-4">
          <ShieldCheck className="text-emerald-600" />
          <div>
            <h2 className="font-semibold text-slate-900">Self-Healing Policy</h2>
            <p className="text-sm text-slate-500">
              Configure controlled recovery preferences.
            </p>
          </div>
        </div>

        <Toggle
          label="Enable Auto-Healing"
          description="Allow approved recovery actions for registered test containers."
          checked={autoHealing}
          onChange={setAutoHealing}
        />

        <div className="grid gap-4 border-t border-slate-100 pt-4 sm:grid-cols-2">
          <div>
            <label className="text-sm font-medium text-slate-700">
              Maximum Recovery Attempts
            </label>

            <input
              type="number"
              min="1"
              max="2"
              value={maxAttempts}
              disabled={saving}
              onChange={(e) => setMaxAttempts(Number(e.target.value))}
              className="mt-2 w-full rounded-lg border border-slate-300 p-2.5"
            />
          </div>

          <div>
            <label className="text-sm font-medium text-slate-700">
              Cooldown (Seconds)
            </label>

            <input
              type="number"
              min="60"
              value={cooldown}
              disabled={saving}
              onChange={(e) => setCooldown(Number(e.target.value))}
              className="mt-2 w-full rounded-lg border border-slate-300 p-2.5"
            />
          </div>
        </div>

        <p className="mt-3 text-xs text-amber-700">
          These preferences are stored in the database. The recovery engine
          still uses its existing policy until backend integration is completed.
        </p>
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="flex items-center gap-3 border-b border-slate-100 pb-4">
          <Database className="text-emerald-600" />
          <div>
            <h2 className="font-semibold text-slate-900">System Monitoring</h2>
            <p className="text-sm text-slate-500">
              Configure health monitoring preferences.
            </p>
          </div>
        </div>

        <Toggle
          label="Health Checks"
          description="Enable health-check monitoring for registered containers."
          checked={healthChecks}
          onChange={setHealthChecks}
        />
      </section>

      <div className="flex flex-wrap gap-3">
        <button
          onClick={handleSave}
          disabled={saving}
          className="flex items-center gap-2 rounded-lg bg-emerald-600 px-5 py-2.5 font-medium text-white hover:bg-emerald-700 disabled:cursor-not-allowed disabled:opacity-60"
        >
          <Save size={18} />
          {saving ? 'Saving...' : 'Save Settings'}
        </button>

        <button
          onClick={handleReset}
          disabled={saving}
          className="flex items-center gap-2 rounded-lg border border-slate-300 px-5 py-2.5 font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-60"
        >
          <RotateCcw size={18} />
          Reset
        </button>
      </div>
    </div>
  )
}

export default Settings
