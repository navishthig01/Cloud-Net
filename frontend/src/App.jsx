
import { BrowserRouter, Routes, Route } from 'react-router-dom'

import MainLayout from './layouts/MainLayout'

import Dashboard from './pages/Dashboard'
import LogExplorer from './pages/LogExplorer'
import AnomalyMonitoring from './pages/AnomalyMonitoring'
import RootCauseAnalysis from './pages/RootCauseAnalysis'
import SelfHealing from './pages/SelfHealing'
import RecoveryHistory from './pages/RecoveryHistory'
import ModelPerformance from './pages/ModelPerformance'
import Settings from './pages/Settings'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<MainLayout />}>
          <Route path="/" element={<Dashboard />} />
          <Route path="/logs" element={<LogExplorer />} />
          <Route path="/anomalies" element={<AnomalyMonitoring />} />
          <Route path="/rca" element={<RootCauseAnalysis />} />
          <Route path="/healing" element={<SelfHealing />} />
          <Route path="/recovery" element={<RecoveryHistory />} />
          <Route path="/models" element={<ModelPerformance />} />
          <Route path="/settings" element={<Settings />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App
