## Step 1 — Fixed driver name styling (no more abbreviations)

- Modified `frontend/src/components/RankingSystem/RankingTable.module.css`
- Replaced the old `.driver`, `.code`, `.name` classes (designed for code+sub-label stacking) with a single `.driverName` class: `font-weight: 600`
- Modified `frontend/src/components/RankingSystem/RankingTable.jsx` to use `<span className={styles.driverName}>{r.driver_name}</span>` — no abbreviation span at all
- Why: `.name` was the muted sub-label style, making full names appear small and grey

## Step 2 — Race metric now shows championship points instead of pace score

- Modified `backend/app/services/ranking_service.py`
- `RACE_PACE` branch changed from `AVG(l.lap_time_s)` on the laps table to `COALESCE(SUM(rr.points), 0)` on `race_results`, ordered DESC (most points = rank 1)
- With no circuit selected: returns total season points across all races
- With a circuit selected: returns points earned at only that circuit
- Score precision changed to 1 decimal for RACE_PACE (to preserve 0.5 fastest-lap bonuses), stays 3 decimals for QUALIFYING_PACE
- Why: user wants championship points view, not internal pace metric

## Step 3 — RankingTable column label and format adapts to metric

- Modified `frontend/src/components/RankingSystem/RankingTable.jsx`
- Added `metric` prop; when `RACE_PACE`: column header = "Points", format = integer/1-decimal smart formatter
- When `QUALIFYING_PACE`: column header = "Best Time (s)", format = 3 decimal seconds
- Added `fmtPoints()` helper: shows whole numbers without `.0`, fractional points with 1 decimal

## Step 4 — Passed metric prop through Rankings page

- Modified `frontend/src/pages/Rankings.jsx`
- Added `metric={filters.metric}` to the `<RankingTable>` call so the table always knows which metric is active
