## Step 1 — Fixed SEASONS and RANKING_METRICS constants

- Modified `frontend/src/utils/constants.js`
- `SEASONS` now generates 2025 → 2000 (26 entries) instead of the hardcoded [2021-2024]
- `RANKING_METRICS` reduced to Race and Qualifying only (Consistency removed)
- Why: user data covers 2000–2025; Consistency metric was not a requested filter

## Step 2 — Fixed RankingFilters to hide irrelevant controls per tab

- Modified `frontend/src/components/RankingSystem/RankingFilters.jsx`
- Added `tab` prop; when `tab === 'constructors'` the Circuit and Metric selects are hidden
- Why: constructor ranking endpoint only accepts `season`; showing metric/circuit was misleading

## Step 3 — Fixed RankingTable to support both data shapes

- Rewrote `frontend/src/components/RankingSystem/RankingTable.jsx`
- Accepts a `type` prop ('drivers' | 'constructors')
- Drivers view: uses `r.driver_code` as row key (was `r.driver_id` which is undefined), shows `r.driver_name` only (no abbreviation span)
- Constructors view: new column set — Rank, Constructor, Nationality, Points, Races — using `r.constructor_name`, `r.nationality`, `r.score`, `r.races_analyzed`
- Added empty-state message when rankings array is empty
- Why: constructor API returns `ConstructorRankingEntry` shape which has no driver fields; the old table rendered blank rows

## Step 4 — Fixed DriverStats field names and title

- Rewrote `frontend/src/components/RankingSystem/DriverStats.jsx`
- Corrected `stats.best_lap_s` → `stats.best_lap_time_s` and `stats.avg_race_pace_s` → `stats.avg_lap_time_s` to match `DriverStatsResponse` schema
- Modal title now shows `stats.full_name` once loaded (falls back to driver code)
- Added Total Wins, Total Points, Best Championship Position stat cards
- Why: wrong field names meant all lap time values were undefined

## Step 5 — Fixed Rankings page default season and constructor query

- Rewrote `frontend/src/pages/Rankings.jsx`
- Default filter state now includes `season: 2024` so rankings load immediately on mount
- When tab is 'constructors', execute only passes `{ season }` (not the full filter with circuit/metric)
- Passes `tab` prop to RankingFilters and `type={activeTab}` to RankingTable
- Shows error message if API call fails
- Why: no default season meant both driver and constructor APIs received a missing required param (422), causing silent failures
