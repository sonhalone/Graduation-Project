## Step 1 — Diagnosed root cause of "Element type is invalid: got object" error

- **Root cause:** `react-plotly.js` v2.6.0 is not compatible with React 19. Its default export resolves to an object at runtime instead of a React component, causing every page that renders a chart to crash with the "Element type is invalid" error.
- The project uses `"react": "^19.2.4"` and `"react-plotly.js": "^2.6.0"` — a broken combination.

## Step 2 — Created PlotlyChart wrapper component

- Created `frontend/src/components/Common/PlotlyChart.jsx`
- Uses `useRef` + `useEffect` to call `Plotly.react()` directly from `plotly.js/dist/plotly.min.js`, bypassing `react-plotly.js` entirely
- `Plotly.react()` is the imperative equivalent — it diffs and efficiently updates the chart when `data`/`layout`/`config` props change
- Cleans up with `Plotly.purge()` on unmount to avoid memory leaks

## Step 3 — Replaced all `react-plotly.js` usages

Modified four chart components to use `PlotlyChart` instead of `Plot`:
- `frontend/src/components/LapTimePredictor/LapTimeChart.jsx`
- `frontend/src/components/TelemetryViewer/TelemetryChart.jsx`
- `frontend/src/components/TelemetryViewer/TraceOverlay.jsx`
- `frontend/src/components/StrategySimulator/ComparisonChart.jsx`

## Step 4 — Removed stale dependency

- Removed `"react-plotly.js": "^2.6.0"` from `frontend/package.json`
- Ran `npm install` to remove the package (4 packages removed)
- `plotly.js` remains as a direct dependency and is now the sole charting runtime
