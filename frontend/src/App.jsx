import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { AppProvider } from './context/AppContext.jsx'
import { AuthProvider } from './context/AuthContext.jsx'
import Header from './components/Layout/Header.jsx'
import Sidebar from './components/Layout/Sidebar.jsx'
import Footer from './components/Layout/Footer.jsx'
import ErrorBoundary from './components/Common/ErrorBoundary.jsx'
import Home from './pages/Home.jsx'
import LapTimePrediction from './pages/LapTimePrediction.jsx'
import StrategySimulation from './pages/StrategySimulation.jsx'
import Rankings from './pages/Rankings.jsx'
import TelemetryAnalysis from './pages/TelemetryAnalysis.jsx'
import Dashboard from './pages/Dashboard.jsx'
import NotFound from './pages/NotFound.jsx'
import './App.css'

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppProvider>
          <ErrorBoundary>
            <div className="app-layout">
              <Header />
              <div className="app-body">
                <Sidebar />
                <main className="app-main">
                  <Routes>
                    <Route path="/" element={<Home />} />
                    <Route path="/dashboard" element={<Dashboard />} />
                    <Route path="/lap-time" element={<LapTimePrediction />} />
                    <Route path="/strategy" element={<StrategySimulation />} />
                    <Route path="/rankings" element={<Rankings />} />
                    <Route path="/telemetry" element={<TelemetryAnalysis />} />
                    <Route path="*" element={<NotFound />} />
                  </Routes>
                </main>
              </div>
              <Footer />
            </div>
          </ErrorBoundary>
        </AppProvider>
      </AuthProvider>
    </BrowserRouter>
  )
}
