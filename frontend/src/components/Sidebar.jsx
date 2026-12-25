
import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  FileText,
  Activity,
  GitBranch,
  ShieldCheck,
  History,
  BrainCircuit,
  Settings,
  Cloud
} from 'lucide-react'

const navigation = [
  { name: 'Dashboard', path: '/', icon: LayoutDashboard },
  { name: 'Log Explorer', path: '/logs', icon: FileText },
  { name: 'Anomaly Monitoring', path: '/anomalies', icon: Activity },
  { name: 'Root Cause Analysis', path: '/rca', icon: GitBranch },
  { name: 'Self-Healing', path: '/healing', icon: ShieldCheck },
  { name: 'Recovery History', path: '/recovery', icon: History },
  { name: 'Model Performance', path: '/models', icon: BrainCircuit },
  { name: 'Settings', path: '/settings', icon: Settings }
]

function Sidebar() {
  return (
    <aside className="flex min-h-screen w-64 flex-col border-r border-slate-800 bg-slate-950 px-4 py-6 text-white">

      <div className="mb-10 flex items-center gap-3 px-2">
        <div className="rounded-xl bg-blue-600 p-2">
          <Cloud size={25} />
        </div>

        <div>
          <h1 className="text-xl font-bold">Cloud Net</h1>
          <p className="text-xs text-slate-400">Intelligent Monitoring</p>
        </div>
      </div>

      <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-wider text-slate-500">
        Main Menu
      </p>

      <nav className="flex flex-col gap-2">
        {navigation.map((item) => {
          const Icon = item.icon

          return (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-3 py-3 text-sm font-medium transition ${
                  isActive
                    ? 'bg-blue-600 text-white'
                    : 'text-slate-400 hover:bg-slate-800 hover:text-white'
                }`
              }
            >
              <Icon size={19} />
              {item.name}
            </NavLink>
          )
        })}
      </nav>

      <div className="mt-auto border-t border-slate-800 pt-5">
        <p className="px-2 text-xs text-slate-500">
          Cloud Net v1.0
        </p>
        <p className="mt-1 px-2 text-xs text-slate-400">
          AI-Powered Infrastructure
        </p>
      </div>
    </aside>
  )
}

export default Sidebar
