# Step 7 — React Frontend (Setup Guide Step 7)

## Step 1 — Scaffold React app with Vite

- Ran `npm create vite@latest frontend -- --template react` inside the project root
- Created `frontend/` directory with Vite + React template
- Vite was chosen over CRA for faster cold starts, HMR, and modern ESM output
- Added `"start": "vite"` to `package.json` scripts so `npm start` works as documented in SETUP_GUIDE.md
- **Files created:** `frontend/package.json`, `frontend/vite.config.js`, `frontend/index.html`, `frontend/src/main.jsx`, `frontend/src/App.jsx`

## Step 2 — Install dependencies

- Ran `npm install` to install Vite + React base packages
- Ran `npm install axios react-router-dom plotly.js react-plotly.js` for:
  - `axios` — HTTP client for API calls (used in `services/api.js`)
  - `react-router-dom` — client-side routing (BrowserRouter, Route, NavLink)
  - `plotly.js` + `react-plotly.js` — interactive telemetry and prediction charts
- Final install: 442 packages, 0 vulnerabilities

## Step 3 — Global styles and CSS variables

- Replaced Vite boilerplate in `src/index.css` with F1-themed base styles
- Created `src/styles/variables.css` — centralized CSS custom properties for all colors, spacing, typography, and tire compound colors
- Created `src/App.css` — layout primitives: `.card`, `.form-row`, `.form-group`, `.tire-badge`, app shell grid
- **Files created/modified:**
  - `src/styles/variables.css`
  - `src/index.css`
  - `src/App.css`

## Step 4 — Application shell (App.jsx + main.jsx)

- Rewrote `src/App.jsx` to set up `BrowserRouter` with routes for all 6 pages
- Wrapped the app in `AuthProvider` and `AppProvider` for global state
- Added `ErrorBoundary` at the root level
- Layout: `Header` (fixed, top) + `Sidebar` (fixed, left) + `<main>` content area + `Footer`
- **Files modified:** `src/App.jsx`, `src/main.jsx`

## Step 5 — Utils

- `src/utils/constants.js` — TIRE_COMPOUNDS, STRATEGY_TYPES, DRIVER_CODES, CIRCUITS, SEASONS, API_BASE_URL (reads `VITE_API_URL` env var)
- `src/utils/formatters.js` — formatLapTime(), formatRaceTime(), formatDelta(), formatConfidence(), formatFuel(), formatTemp()
- `src/utils/validators.js` — validateLapTimeForm(), validateStrategyForm()
- `src/utils/helpers.js` — debounce(), clamp(), tireColor(), toQueryString(), sortBy()

## Step 6 — Services (API client wrappers)

- `src/services/api.js` — axios instance with `VITE_API_URL` base URL, JWT interceptor (reads `f1_token` from localStorage), normalized error shape matching API error envelope
- `src/services/lapTimeService.js` — predict(), getHistory()
- `src/services/strategyService.js` — simulate(), compare()
- `src/services/rankingService.js` — getDriverRankings(), getConstructorRankings(), getDriverStats()
- `src/services/telemetryService.js` — getTelemetry(), compareTelemetry()
- `src/services/recommendationService.js` — getRecommendations()

## Step 7 — Context and Hooks

- `src/context/AuthContext.jsx` — AuthProvider with login()/logout(), token stored in localStorage, `useAuth()` hook
- `src/context/AppContext.jsx` — AppProvider with selectedSeason, selectedCircuit, selectedDriver, sidebarOpen, `useAppContext()` hook
- `src/hooks/useApi.js` — generic data-fetching hook: `{ data, loading, error, execute, reset }`
- `src/hooks/useLocalStorage.js` — useState wrapper persisting to localStorage
- `src/hooks/useTelemetryData.js` — telemetry fetch hook with AbortController for request cancellation

## Step 8 — Layout components

- `src/components/Layout/Header.jsx` + `.module.css` — fixed top bar, F1 branding, hamburger toggle, nav links
- `src/components/Layout/Sidebar.jsx` + `.module.css` — fixed left sidebar with NavLink items (active state highlighted in red), open/close via AppContext
- `src/components/Layout/Footer.jsx` + `.module.css`

## Step 9 — Common components

- `src/components/Common/Button.jsx` + `.module.css` — variants: primary/secondary/ghost/danger; sizes: sm/md/lg; loading spinner
- `src/components/Common/Loading.jsx` + `.module.css` — animated spinner with optional message
- `src/components/Common/Modal.jsx` + `.module.css` — Escape-key dismissal, click-outside dismissal, accessible `role="dialog"`
- `src/components/Common/ErrorBoundary.jsx` + `.module.css` — class component error boundary with retry

## Step 10 — Feature components

**LapTimePredictor/**
- `LapTimeForm.jsx` — controlled form with all 8 API fields, client-side validation via validators.js
- `LapTimeResults.jsx` — displays predicted time (MM:SS.mmm), confidence interval, model version
- `LapTimeChart.jsx` — Plotly scatter: historical laps + prediction line + confidence band

**StrategySimulator/**
- `StrategyForm.jsx` — race config form (driver, compound, strategy type, total laps, fuel)
- `StrategyTimeline.jsx` — visual lap-by-lap tire stint bar + pit stop cards
- `ComparisonChart.jsx` — Plotly bar chart: race time comparison across strategy types

**RankingSystem/**
- `RankingTable.jsx` — sortable table with driver code, name, constructor, score, races
- `RankingFilters.jsx` — season, circuit, metric filter dropdowns
- `DriverStats.jsx` — modal with stat cards (best lap, avg pace, races, consistency)

**TelemetryViewer/**
- `TelemetryChart.jsx` — multi-channel Plotly trace (speed, throttle, brake, gear, rpm vs distance)
- `TraceOverlay.jsx` — two-driver speed comparison chart
- `DataSelector.jsx` — session/driver/lap inputs + channel toggle buttons

**Recommendations/**
- `RecommendationCard.jsx` — single recommendation with confidence bar, reasoning, suggested compound
- `RecommendationsList.jsx` — grid of RecommendationCards

## Step 11 — Pages

- `src/pages/Home.jsx` + `.module.css` — hero section + feature grid (links to all 4 tools)
- `src/pages/Dashboard.jsx` — stat cards + quick start list + system status panel
- `src/pages/LapTimePrediction.jsx` — LapTimeForm → LapTimeResults + LapTimeChart
- `src/pages/StrategySimulation.jsx` — StrategyForm → race time summary + StrategyTimeline + ComparisonChart
- `src/pages/Rankings.jsx` — RankingFilters + tab (drivers/constructors) + RankingTable + DriverStats modal
- `src/pages/TelemetryAnalysis.jsx` — DataSelector + single-lap/compare tabs
- `src/pages/NotFound.jsx` — 404 page with link back to home

## Step 12 — Environment configuration

- Created `frontend/.env` with `VITE_API_URL=http://localhost:8000/api/v1`
- Created `frontend/.env.example` for documentation
- Note: Vite requires the `VITE_` prefix (not `REACT_APP_`). All service files read from `import.meta.env.VITE_API_URL`

## How to run

```bash
cd frontend
npm start          # → http://localhost:5173  (Vite dev server with HMR)
npm run build      # Production build → dist/
npm run preview    # Preview production build locally
```

The backend must be running at `http://localhost:8000` (or update `VITE_API_URL` in `frontend/.env`).

## Build verification

- `npm run build` completed successfully: 130 modules transformed, 0 errors
- Output: `dist/index.html` + `dist/assets/` (CSS + JS bundles)
