import { createContext, useContext, useState } from 'react'
import { SEASONS } from '../utils/constants.js'

const AppContext = createContext(null)

export function AppProvider({ children }) {
  const [selectedSeason, setSelectedSeason] = useState(SEASONS[SEASONS.length - 1])
  const [selectedCircuit, setSelectedCircuit] = useState(null)
  const [selectedDriver, setSelectedDriver] = useState(null)
  const [sidebarOpen, setSidebarOpen] = useState(true)

  return (
    <AppContext.Provider value={{
      selectedSeason, setSelectedSeason,
      selectedCircuit, setSelectedCircuit,
      selectedDriver, setSelectedDriver,
      sidebarOpen, setSidebarOpen,
    }}>
      {children}
    </AppContext.Provider>
  )
}

export function useAppContext() {
  const ctx = useContext(AppContext)
  if (!ctx) throw new Error('useAppContext must be used inside AppProvider')
  return ctx
}
