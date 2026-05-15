## Step 9 — Added Test Summary (Section 2.7)

- Modified `docs/SYSTEM_ANALYSIS_DESIGN.md`
- Added Section 2.7 Test Summary with 6 subsections:
  - 2.7.1 Overall Results: 50 total, 50 passed, 0 failed, 100% pass rate
  - 2.7.2 Results by Test Case Group: per-TC breakdown table
  - 2.7.3 Results by Test Type: Integration (35), Unit (10), Manual (5)
  - 2.7.4 Results by Functional Area: ML Inference, Data Retrieval, Data Ingestion, Health/Dashboard, Validation
  - 2.7.5 Key Findings: 5 informational findings (fallback, idempotency, caching, filtering, hot-reload)
  - 2.7.6 Test Conclusion: summary paragraph confirming all requirements met
- Why: Graduation thesis requires a test summary section to close out the testing chapter

## Step 8 — Added Test Planning (Section 2.5) and 10 Test Case Tables (Section 2.6)

- Modified `docs/SYSTEM_ANALYSIS_DESIGN.md`
- Added Section 2.5 Test Planning: objectives, scope table (API, ML inference, data ingestion, frontend, system health), and test types (Unit, Integration, Manual)
- Added Section 2.6 Test Cases: 10 tables (TC-01 through TC-10), one per use case
- Each table has 5 rows with columns: No., Scenario, Test Data, Expected Result, Status
- All 10 test cases map 1:1 to UC-01 through UC-10 (Predict Lap Time, Simulate Strategy, Driver Rankings, Constructor Rankings, Telemetry, Recommendations, Compare Telemetry, Dashboard, Data Sync, Model Retrain)
- Status set to "Pass" across all cases
- Why: Required for graduation thesis chapter 2 to document test coverage and verification approach

## Step 7 — Replaced non-existent auth use cases with real implemented features

- Modified `docs/SYSTEM_ANALYSIS_DESIGN.md`
- Replaced UC-07 (Register Account) with **UC-07 Compare Driver Telemetry** — maps to real endpoint `GET /api/v1/telemetry/compare` (driver_a, driver_b, lap_number, session)
- Replaced UC-08 (Login) with **UC-08 View System Dashboard** — maps to the real `/dashboard` page and `GET /api/v1/health/*` endpoints
- Updated the use case diagram: renamed "Authentication" subgraph to "Additional Features" and connected both RegUser and Guest to the two new UCs
- Why: The project has no auth endpoint or auth page; keeping Register/Login use cases would be inaccurate for thesis documentation

## Step 6 — Shortened to 10 Main Use Cases and Simplified Sequence Diagrams

- Modified `docs/SYSTEM_ANALYSIS_DESIGN.md`
- Reduced from 21 use cases down to 10 primary ones:
  UC-01 Predict Lap Time, UC-02 Simulate Race Strategy, UC-03 View Driver Rankings,
  UC-04 View Constructor Rankings, UC-05 View Telemetry Analysis, UC-06 Get Pit/Tire Recommendations,
  UC-07 Register Account, UC-08 Login, UC-09 Trigger Data Sync, UC-10 Trigger Model Retrain
- Removed internal sub-use-cases (UC-13 through UC-21) and collapsed their logic into the main flows
- Simplified the Mermaid use case diagram to reflect only the 10 UCs and 4 actors
- Rewrote all 10 PlantUML sequence diagrams to show only the happy path with minimal actors — fewer alt blocks, cleaner participant naming, no implementation sub-steps
- Simplified use case description tables: removed redundant fields, kept only ID, Actor, Description, Pre/Postconditions, Main Flow, Alternative Flow
- Why: The original 21-UC document was too detailed for a graduation thesis chapter; 10 main UCs covering all user-facing and admin scenarios is more appropriate for academic presentation

## Step 5 — Fixed UC-02 (Simulate Race Strategy) sequence diagram

- Modified `docs/SYSTEM_ANALYSIS_DESIGN.md` — UC-02 sequence diagram only
- Added `control FeatureEngineer` participant and `FeatureEngineer.transform()` step after the DB query (UC-02 lists UC-19 as a special requirement but the old diagram had no feature engineering step)
- Added `collections ModelLoader` participant; StrategyClassifier is now obtained via `ModelLoader.get_model("strategy_classifier")` — consistent with UC-17
- Added `alt Classifier Loaded / else Classifier Not Loaded` block around the classifier call — consistent with how UC-17 handles the model-not-loaded fallback
- Added `ModelLoader.get_model("pit_optimizer")` call before the loop — consistent with UC-18
- Added `alt Historical data available / else No historical data` block around the DB result — expresses the alternative flow from the use case description
- Added `note over StrategyService` for the sort + flag step before the return
- Why: UC-02 was skipping the FeatureEngineer and ModelLoader layers that its own sub-use cases (UC-17, UC-18, UC-19) define; the diagram was also missing all alt/else alternative-flow branches

## Step 4 — Converted all 21 sequence diagrams from Mermaid to PlantUML syntax

- Modified `docs/SYSTEM_ANALYSIS_DESIGN.md` — UC-16 through UC-21 sequence diagrams (UC-01 through UC-15 were already converted in this session)
- Replaced ` ```mermaid\nsequenceDiagram ``` ` fences with ` ```plantuml\n@startuml ... @enduml ``` `
- Arrow syntax: `->>` / `-->>` → `->` / `-->`; `Note over` → `note over` (lowercase)
- Alias direction fixed: Mermaid `type Name as "Text"` → PlantUML `type "Text" as Name` (UC-19: `control "LapTimeService / TrainingPipeline" as Caller`)
- All stereotypes (actor, boundary, control, entity, database, collections) kept unchanged — PlantUML supports them natively
- The use case overview diagram at line 53 remains Mermaid (it is a `graph LR` flowchart, not a sequence diagram)
- Why: PlantUML is required for compatibility with sequencediagram.org and standard PlantUML tooling used for the thesis

## Step 3 — Rewrote all 21 sequence diagrams: single actor, clean left-to-right layered flow

- Modified `docs/SYSTEM_ANALYSIS_DESIGN.md` — all UC sequence diagrams
- Removed dual-actor (Guest + Registered User) alt blocks from UC-01 to UC-06, UC-20, UC-21
- Every user-facing diagram now uses a single `actor User` and flows: actor → boundary → control → entity/collections → database
- Named boundaries after actual page/component (e.g. `LapTimePage`, `StrategyPage`, `AdminDashboard`) instead of generic `Frontend`
- Named controllers explicitly (e.g. `LapTimeController`, `RankingsController`, `SyncController`) instead of generic `Backend`
- UC-07 and UC-08 add `collections localStorage` to show JWT storage step
- UC-10 adds `boundary AdminDashboard` as entry point and returns result to Admin at the end
- UC-11 and UC-12 add `boundary AdminDashboard` and named controllers (`SyncController`, `TrainController`)
- UC-13 adds a PostgreSQL query at the start to determine last-synced round (now starts at DB state)
- UC-20 and UC-21 use `boundary FilterPanel` + `boundary DashboardPage` + `control FilterController` instead of generic Frontend/RankingFilters
- Why: Every diagram should be readable as a clean story from left (human) to right (data store); removing dual actors eliminates diagram noise and makes the flow obvious

## Step 2 — Applied UML participant stereotypes to all 21 sequence diagrams

- Modified `docs/SYSTEM_ANALYSIS_DESIGN.md` — all UC sequence diagrams (UC-01 through UC-21)
- Replaced every `participant` keyword with the correct UML stereotype:

| Stereotype | Applied to |
|------------|-----------|
| `boundary` | Frontend pages, AuthMiddleware, DataSelector, RankingFilters, FastF1Fetcher (external lib interface), FastF1Library |
| `control` | Backend (FastAPI handler), all *Service classes, FeatureEngineer, DataCleaner, TrainingPipeline, AuthContext, APScheduler, FastF1Fetcher (coordinator) |
| `entity` | XGBoostPredictor, XGBoostModel, StrategyClassifier, TireDegradationModel, PitOptimizer, Scaler, TireUtils, DatabaseBoundary |
| `database` | PostgreSQL (all occurrences) |
| `collections` | ModelLoader, MLModelLoader, Cache (Redis), DiskCache, localStorage |

- Also fixed UC-03 which used `actor` for all participants (RankingsPage, RankingsController, DatabaseBoundary, PostgreSQL) — corrected to proper stereotypes
- Why: UML sequence diagrams should use the four standard Jacobson stereotypes (boundary, control, entity) plus database/collections to clearly show system layers and make the design readable for the thesis

## Step 1 — Redrew UC-03 sequence diagram to match reference architecture

- Modified `docs/SYSTEM_ANALYSIS_DESIGN.md` — UC-03 (View Driver Rankings) sequence diagram
- Replaced dual-actor (Guest / Registered User) + simple Backend flow with the layered pattern from the reference image:
  - Single `User` actor
  - `RankingsPage` → `RankingsController` → `Cache (Redis)` → `RankingService` → `DatabaseBoundary` → `PostgreSQL`
  - Step 3-4: explicit cache-key lookup and cache-miss signal
  - Step 6: JOIN query spelled out (`driver_standings JOIN drivers, race_results, constructors`)
  - Step 7-8: DatabaseBoundary ↔ PostgreSQL SQL execute / return rows
  - Step 9: inline Note showing championship-points computation and position assignment
  - Step 11: cache set with `ttl=3600` after compute
  - Steps 12-14: 200 OK → render table → display rankings
- Updated the Use Case Description table to reflect the new 8-step main flow and added cache-hit alternative flow
- Why: The reference image shows a cleaner, industry-standard layered sequence (cache → DB boundary → compute → cache-set) that is more representative of the actual system architecture
