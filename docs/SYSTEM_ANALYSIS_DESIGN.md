# Chapter 2 — System Analysis and Design
## F1-Strategy-Sim: Lap Time Prediction and Race Strategy Simulation System

---

## 2.1 Functional Requirements

### Table 2.1 — Functional Requirements Table

| ID | Core Functional Requirement | Description |
|----|-----------------------------|-------------|
| FR-01 | Automated F1 Data Ingestion | The system shall schedule and execute background jobs to fetch race session data, lap timings, pit stop records, and car telemetry from the FastF1 library and persist them into PostgreSQL. |
| FR-02 | Data Normalization & Storage | The system shall clean, validate, and persistently store raw FastF1 records, tagging all data with season year, round number, and circuit identifiers before storage. |
| FR-03 | Lap Time Prediction | The system shall accept driver, tire compound, tire age, fuel load, and track condition parameters and return a predicted lap time with a confidence interval using a trained XGBoost regression model. |
| FR-04 | Race Strategy Simulation | The system shall simulate and compare multi-stop pit strategies (one-stop, two-stop, three-stop) by applying tire degradation models and historical lap-delta data, returning the optimal pit window and projected total race time for each scenario. |
| FR-05 | Driver & Constructor Rankings | The system shall expose current driver and constructor championship standings computed from race results, filterable by season and round number. |
| FR-06 | Telemetry Analysis | The system shall provide per-lap car telemetry channels — speed, throttle, brake, gear, and DRS — for selected session drivers, enabling multi-channel visualization and driver comparison overlays. |
| FR-07 | AI Pit/Tire Recommendations | The system shall generate recommendation cards covering optimal pit lap windows, tire compound selection, and undercut or overcut opportunities, derived from current race context and ML model outputs. |
| FR-08 | High-Performance REST API | The system shall expose validated, filterable REST API endpoints for all data domains under `/api/v1/`, leveraging FastAPI's async infrastructure to handle concurrent requests efficiently. |
| FR-09 | Interactive Frontend Dashboards | The system shall provide React-based interfaces enabling users to submit prediction inputs, view strategy comparison timelines, explore interactive Plotly charts, and browse standings tables with filter controls. |
| FR-10 | User Authentication & Administration | The system shall manage user registration, JWT-based secure login, and admin-level operations including health diagnostics, manual data sync triggers, and ML model retrain commands. |

---

## 2.2 Non-Functional Requirements

### Table 2.2 — Non-Functional Requirements Table

| ID | Non-Functional Requirement | Target / Acceptance Criterion |
|----|----------------------------|-------------------------------|
| **Performance & Scalability** | | |
| NFR-01 | Standard API Latency | Non-ML endpoints (rankings, telemetry, health) must return responses within < 2 seconds under normal load. |
| NFR-02 | ML Inference Latency | Lap time prediction and strategy simulation endpoints must respond within < 3 seconds, inclusive of feature engineering, scaler transform, and model inference. |
| NFR-03 | Concurrent User Support | The backend must stably handle at least 50 concurrent users during read-heavy dashboard operations without service degradation. |
| **Reliability & Availability** | | |
| NFR-04 | System Uptime | The system must maintain ≥ 99% uptime during core operational windows, specifically race weekends and academic review periods. |
| NFR-05 | FastF1 Data Resilience | Data ingestion scripts must handle FastF1 session unavailability, library errors, and network failures via retry and exponential backoff without crashing the backend service. |
| NFR-06 | Data Freshness | Race session data must be refreshable on-demand immediately after each race weekend and automatically via a nightly scheduled sync job. |
| NFR-07 | ML Model Fallback | If a trained `.pkl` model artifact is absent or fails to load at startup, the system must degrade gracefully to a heuristic estimate and include a `warning` field in the API response. |
| **Security & Data Integrity** | | |
| NFR-08 | Authentication Security | User passwords must be cryptographically hashed using bcrypt; all protected API endpoints must validate JWT tokens on every request, rejecting expired or tampered tokens with HTTP 401. |
| NFR-09 | Environment Security | All database credentials, JWT secret keys, and external API keys must be injected via environment variables; no secrets may be hardcoded in source files or committed to version control. |
| NFR-10 | Database Integrity | The database must enforce primary key, foreign key, and unique constraints to prevent duplicate session records, orphan lap entries, and referential integrity violations across tables. |
| **Maintainability & Usability** | | |
| NFR-11 | Codebase Modularity | The backend must enforce strict separation of concerns across FastAPI route handlers, service layer, SQLAlchemy ORM models, Pydantic schemas, and ML inference wrappers to facilitate testing and future extension. |
| NFR-12 | System Observability | The system must log data sync job outcomes, Alembic migration status, ML inference errors, and API error traces to enable rapid diagnostic troubleshooting. |
| NFR-13 | Interface Usability | The frontend must remain responsive and visually interpretable on standard desktop viewport sizes, with Plotly charts rendering within 1 second of receiving data from the API. |

---

## 2.3 Use Case Diagram

```mermaid
%%{init: {"theme": "default", "flowchart": {"curve": "linear"}}}%%
graph LR
    %% ---- Actors ----
    Guest(["👤 Guest"])
    RegUser(["👤 Registered\nUser"])
    Admin(["👤 Admin"])
    Sched(["⚙️ Scheduler\n(APScheduler)"])
    Sys(["⚙️ System"])

    subgraph Platform ["🏎️  F1-Strategy-Sim Platform"]

        subgraph UserActions ["User-Facing Features"]
            direction TB
            UC01("UC-01 Predict Lap Time")
            UC02("UC-02 Simulate Race Strategy")
            UC03("UC-03 View Driver Rankings")
            UC04("UC-04 View Constructor Rankings")
            UC05("UC-05 View Telemetry Analysis")
            UC06("UC-06 Get Pit/Tire Recommendations")
            UC20("UC-20 Filter by Season / Circuit")
            UC21("UC-21 Filter by Driver / Constructor")
        end

        subgraph AuthActions ["Authentication"]
            direction TB
            UC07("UC-07 Register Account")
            UC08("UC-08 Login")
            UC09("UC-09 Logout")
        end

        subgraph AdminActions ["Admin Operations"]
            direction TB
            UC10("UC-10 Monitor System Health")
            UC11("UC-11 Trigger Data Sync")
            UC12("UC-12 Trigger Model Retrain")
        end

        subgraph IngestActions ["Data Ingestion Pipeline"]
            direction TB
            UC13("UC-13 Run Scheduled\nData Sync")
            UC14("UC-14 Fetch F1 Session Data")
            UC15("UC-15 Process & Persist\nTelemetry")
        end

        subgraph SystemActions ["Internal System Services"]
            direction TB
            UC16("UC-16 Run Lap Time Inference")
            UC17("UC-17 Run Strategy Simulation")
            UC18("UC-18 Run Pit Window Optimization")
            UC19("UC-19 Perform Feature Engineering")
        end

    end

    %% ---- Actor Connections ----
    Guest --> UC01
    Guest --> UC02
    Guest --> UC03
    Guest --> UC04
    Guest --> UC05
    Guest --> UC06
    Guest --> UC07
    Guest --> UC08
    Guest --> UC20
    Guest --> UC21

    RegUser --> UC01
    RegUser --> UC02
    RegUser --> UC03
    RegUser --> UC04
    RegUser --> UC05
    RegUser --> UC06
    RegUser --> UC09
    RegUser --> UC20
    RegUser --> UC21

    Admin --> UC10
    Admin --> UC11
    Admin --> UC12

    Sched --> UC13
    UC13 -.->|includes| UC14
    UC13 -.->|includes| UC15

    Sys --> UC16
    Sys --> UC17
    Sys --> UC18
    Sys --> UC19

    %% ---- Include Relationships ----
    UC01 -.->|includes| UC16
    UC01 -.->|includes| UC19
    UC02 -.->|includes| UC17
    UC02 -.->|includes| UC18
    UC02 -.->|includes| UC19
    UC06 -.->|includes| UC17
    UC06 -.->|includes| UC18
    UC03 -.->|includes| UC20
    UC04 -.->|includes| UC21
    UC05 -.->|includes| UC20
    UC05 -.->|includes| UC21
    UC11 -.->|includes| UC14
    UC11 -.->|includes| UC15
    UC12 -.->|includes| UC19
```

---

## 2.4 Detailed Use Case Specifications

---

### UC-01 — Predict Lap Time

#### Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Frontend
    participant Backend
    participant LapTimeService
    participant FeatureEngineer
    participant XGBoostPredictor
    participant PostgreSQL

    User->>Frontend: Fill LapTimeForm (driver, circuit, compound,\ntire_age, fuel_load, track_temp, lap_number)
    Frontend->>Frontend: Validate required fields
    Frontend->>Backend: POST /api/v1/lap-times { JSON body }
    Backend->>Backend: Pydantic validation (LapTimeRequest)
    Backend->>LapTimeService: predict(validated_input)
    LapTimeService->>PostgreSQL: Query comparable historical laps\n(same driver, circuit, compound)
    PostgreSQL-->>LapTimeService: comparable_laps[]
    LapTimeService->>FeatureEngineer: transform(input_data)
    FeatureEngineer-->>LapTimeService: feature_vector (scaled)
    LapTimeService->>XGBoostPredictor: predict(feature_vector)
    alt Model Loaded Successfully
        XGBoostPredictor-->>LapTimeService: predicted_time_s, confidence_interval
        LapTimeService-->>Backend: PredictionResult
        Backend-->>Frontend: HTTP 200 + { predicted_lap_time_s, confidence_interval, comparable_laps, model_version }
        Frontend-->>User: Render LapTimeResults + LapTimeChart\n(prediction line + historical reference)
    else Model Artifact Missing
        XGBoostPredictor-->>LapTimeService: ModelNotFoundError
        LapTimeService-->>Backend: heuristic_estimate + warning
        Backend-->>Frontend: HTTP 200 + { predicted_lap_time_s, warning: "heuristic fallback active" }
        Frontend-->>User: Show result with warning banner
    end
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-01 |
| **Use Case Name** | Predict Lap Time |
| **Primary Actor** | Guest, Registered User |
| **Brief Description** | Allows users to predict a lap time for a driver, circuit, and tire configuration using the trained XGBoost regression model. |
| **Preconditions** | The `lap_time_model.pkl` artifact is loaded at backend startup; historical lap data exists in PostgreSQL for reference. |
| **Postconditions** | User receives a predicted lap time in seconds with a confidence interval, alongside an interactive chart comparing the prediction to historical laps. |
| **Main Flows** | 1. User fills LapTimeForm: driver code, circuit, tire compound, tire age, fuel load, track temperature, and lap number. 2. Frontend validates all required fields. 3. Frontend sends `POST /api/v1/lap-times`. 4. Backend validates via Pydantic `LapTimeRequest`. 5. LapTimeService queries PostgreSQL for comparable historical laps. 6. FeatureEngineer transforms input into a scaled feature vector. 7. XGBoostPredictor returns predicted time and confidence interval. 8. Frontend renders LapTimeResults and LapTimeChart with historical reference lines. |
| **Alternative Flows** | Model artifact missing: Backend falls back to heuristic estimate and includes `warning` field. Frontend displays a warning banner above the result. |
| **Special Requirements** | Includes UC-16 (Run Lap Time Inference) and UC-19 (Perform Feature Engineering). |
| **Frequency of Use** | High |

---

### UC-02 — Simulate Race Strategy

#### Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Frontend
    participant Backend
    participant StrategyService
    participant StrategyClassifier
    participant TireDegradationModel
    participant PitOptimizer
    participant PostgreSQL

    User->>Frontend: Fill StrategyForm (circuit, season, driver,\nstarting_compound, total_laps, fuel_load, temps)
    Frontend->>Frontend: Validate required fields
    Frontend->>Backend: POST /api/v1/strategies/simulate { JSON body }
    Backend->>Backend: Pydantic validation (StrategySimulateRequest)
    Backend->>StrategyService: simulate(validated_input)
    StrategyService->>PostgreSQL: Query historical tire degradation data\n(same circuit, compound)
    PostgreSQL-->>StrategyService: Historical degradation records
    StrategyService->>StrategyClassifier: classify_optimal_strategy(conditions)
    StrategyClassifier-->>StrategyService: recommended_strategy_type (ONE_STOP / TWO_STOP / THREE_STOP)

    loop For each strategy type
        StrategyService->>TireDegradationModel: compute_stint_times(compound, laps, deg_rate)
        TireDegradationModel-->>StrategyService: stint_lap_times[]
        StrategyService->>PitOptimizer: find_optimal_pit_window(stint_times, pit_loss)
        PitOptimizer-->>StrategyService: optimal_pit_lap, total_race_time
    end

    StrategyService-->>Backend: StrategySimulateResponse\n(strategies[], recommended_strategy)
    Backend-->>Frontend: HTTP 200 + { driver_code, circuit_id, year, strategies[], recommended_strategy }
    Frontend-->>User: Render StrategyTimeline + ComparisonChart\n(all strategy options vs. recommended)
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-02 |
| **Use Case Name** | Simulate Race Strategy |
| **Primary Actor** | Guest, Registered User |
| **Brief Description** | Allows users to simulate and compare pit stop strategies for a given driver and circuit, returning the projected race time and optimal pit window for each scenario. |
| **Preconditions** | Historical tire degradation data exists for the selected circuit; strategy classifier model is loaded. |
| **Postconditions** | User sees a side-by-side strategy comparison showing projected total race times, pit lap windows, and a recommended strategy highlighted. |
| **Main Flows** | 1. User fills StrategyForm: circuit, season, driver, starting compound, total laps, fuel load, track temperature, and air temperature. 2. Frontend sends `POST /api/v1/strategies/simulate`. 3. Backend validates via Pydantic. 4. StrategyService queries historical degradation data from PostgreSQL. 5. StrategyClassifier recommends strategy type. 6. For each strategy type, TireDegradationModel computes stint lap times and PitOptimizer finds optimal pit window. 7. Response sorted by projected total race time; recommended strategy flagged. 8. Frontend renders StrategyTimeline and ComparisonChart. |
| **Alternative Flows** | No historical degradation data: StrategyService uses default degradation coefficients per compound and includes a `data_warning` in the response. |
| **Special Requirements** | Includes UC-17 (Run Strategy Simulation), UC-18 (Run Pit Window Optimization), and UC-19 (Perform Feature Engineering). |
| **Frequency of Use** | High |

---

### UC-03 — View Driver Rankings

#### Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Frontend
    participant Backend
    participant RankingService
    participant PostgreSQL

    User->>Frontend: Navigate to Rankings page (Driver tab)
    Frontend->>Backend: GET /api/v1/rankings?type=driver&season=2024
    Backend->>RankingService: get_driver_standings(season=2024)
    RankingService->>PostgreSQL: Query driver_standings view\nFILTERED BY season, ORDERED BY points DESC
    PostgreSQL-->>RankingService: Ranked driver records
    RankingService-->>Backend: DriverStandingsResponse
    Backend-->>Frontend: HTTP 200 + [ { position, driver_code, driver_name,\nteam, points, wins, podiums } ]
    Frontend-->>User: Render RankingTable sorted by position\neach row: position, flag, name, team, points, wins
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-03 |
| **Use Case Name** | View Driver Rankings |
| **Primary Actor** | Guest, Registered User |
| **Brief Description** | Allows users to view the Formula One driver championship standings for a selected season, sorted by total points. |
| **Preconditions** | Race result data exists in PostgreSQL for at least one round of the selected season. |
| **Postconditions** | User sees the full driver championship table with position, name, team, points, wins, and podiums. |
| **Main Flows** | 1. User navigates to Rankings page and selects the Driver tab. 2. Frontend sends `GET /api/v1/rankings?type=driver&season=2024`. 3. RankingService queries the `driver_standings` database view filtered by season. 4. Returns records ordered by points descending. 5. Frontend renders RankingTable with position, flag, driver name, team, points, and wins columns. |
| **Alternative Flows** | Season has no data: Backend returns empty array; frontend displays "No data available for selected season." |
| **Special Requirements** | Includes UC-20 (Filter by Season / Circuit). |
| **Frequency of Use** | High |

---

### UC-04 — View Constructor Rankings

#### Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Frontend
    participant Backend
    participant RankingService
    participant PostgreSQL

    User->>Frontend: Click Constructor tab on Rankings page
    Frontend->>Backend: GET /api/v1/rankings?type=constructor&season=2024
    Backend->>RankingService: get_constructor_standings(season=2024)
    RankingService->>PostgreSQL: Query constructor_standings view\nFILTERED BY season, ORDERED BY points DESC
    PostgreSQL-->>RankingService: Ranked constructor records
    RankingService-->>Backend: ConstructorStandingsResponse
    Backend-->>Frontend: HTTP 200 + [ { position, team_name,\nnationality, points, wins } ]
    Frontend-->>User: Render RankingTable (Constructor view)\neach row: position, team logo, name, nationality, points, wins
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-04 |
| **Use Case Name** | View Constructor Rankings |
| **Primary Actor** | Guest, Registered User |
| **Brief Description** | Allows users to view the Formula One constructor championship standings for a selected season, sorted by total team points. |
| **Preconditions** | Race result data exists in PostgreSQL for at least one round of the selected season. |
| **Postconditions** | User sees the full constructor championship table with position, team name, nationality, points, and wins. |
| **Main Flows** | 1. User clicks Constructor tab on the Rankings page. 2. Frontend sends `GET /api/v1/rankings?type=constructor&season=2024`. 3. RankingService queries the `constructor_standings` view filtered by season. 4. Returns records ordered by points descending. 5. Frontend renders RankingTable in constructor mode. |
| **Alternative Flows** | Season has no data: Backend returns empty array; frontend shows "No data available." |
| **Special Requirements** | Includes UC-21 (Filter by Driver / Constructor). |
| **Frequency of Use** | High |

---

### UC-05 — View Telemetry Analysis

#### Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Frontend
    participant Backend
    participant TelemetryService
    participant PostgreSQL

    User->>Frontend: Select circuit, season, driver, lap via DataSelector
    Frontend->>Backend: GET /api/v1/telemetry?circuit_id=monza&year=2024\n&driver_id=VER&lap_number=12&channels=speed,throttle,brake
    Backend->>TelemetryService: get_telemetry(circuit_id, year, driver_id, lap_number, channels)
    TelemetryService->>PostgreSQL: Lookup sessions table → resolve session_id\n(circuit_id + year)
    PostgreSQL-->>TelemetryService: session_id
    TelemetryService->>PostgreSQL: Query laps table for matching lap record
    PostgreSQL-->>TelemetryService: Lap record (lap_id)
    TelemetryService->>PostgreSQL: Query telemetry table WHERE lap_id = X\nAND channel IN (speed, throttle, brake)
    PostgreSQL-->>TelemetryService: High-frequency telemetry rows
    TelemetryService->>TelemetryService: Compute derived channels\n(ERS deployment, delta time)
    TelemetryService-->>Backend: TelemetryResponse
    Backend-->>Frontend: HTTP 200 + { session_id, circuit_name, lap,\ntelemetry: [ {distance, speed, throttle, brake, gear, drs} ] }
    Frontend-->>User: Render TelemetryChart + TraceOverlay\n(multi-axis Plotly traces per channel)

    opt User adds comparison driver
        User->>Frontend: Add second driver (HAM) to overlay
        Frontend->>Backend: GET /api/v1/telemetry?...&driver_id=HAM&lap_number=12
        Backend-->>Frontend: Second driver telemetry
        Frontend-->>User: Overlay both traces for channel comparison
    end
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-05 |
| **Use Case Name** | View Telemetry Analysis |
| **Primary Actor** | Guest, Registered User |
| **Brief Description** | Allows users to visualize per-lap car telemetry channels for a selected driver and lap, with optional multi-driver comparison overlays. |
| **Preconditions** | Telemetry data has been ingested for the selected circuit, season, driver, and lap number. |
| **Postconditions** | User sees interactive multi-axis Plotly charts of speed, throttle, brake, gear, and DRS plotted against track distance, with an optional second driver overlaid for comparison. |
| **Main Flows** | 1. User selects circuit, season year, driver code, and lap number via DataSelector. 2. Frontend sends `GET /api/v1/telemetry` with query parameters. 3. TelemetryService resolves circuit + year to a session_id, then fetches the telemetry rows. 4. Computes derived channels (delta time, ERS deployment). 5. Frontend renders TelemetryChart with TraceOverlay. 6. User can optionally add a second driver for channel-level comparison. |
| **Alternative Flows** | Telemetry not yet ingested: Backend returns HTTP 404; frontend displays "No telemetry data for this lap." |
| **Special Requirements** | Includes UC-20 (Filter by Season / Circuit) and UC-21 (Filter by Driver / Constructor). |
| **Frequency of Use** | High |

---

### UC-06 — Get Pit/Tire Recommendations

#### Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Frontend
    participant Backend
    participant RecommendationService
    participant StrategyService
    participant TireUtils
    participant PostgreSQL

    User->>Frontend: Select circuit, driver, current compound,\ncurrent lap via input form
    Frontend->>Backend: GET /api/v1/recommendations?circuit_id=monza\n&driver_id=VER&current_lap=30&compound=MEDIUM
    Backend->>RecommendationService: generate(circuit_id, driver_id, current_lap, compound)
    RecommendationService->>PostgreSQL: Query historical pit stops for circuit\n(avg pit_loss_s, typical strategy windows)
    PostgreSQL-->>RecommendationService: Historical pit stop context
    RecommendationService->>StrategyService: simulate(remaining_laps, current_compound)
    StrategyService-->>RecommendationService: Optimal strategy projection\n(recommended_pit_lap, projected_time_gain)
    RecommendationService->>TireUtils: evaluate_compound_viability(current_compound, current_lap)
    TireUtils-->>RecommendationService: compound_viability, next_compound_suggestion
    RecommendationService-->>Backend: RecommendationResponse
    Backend-->>Frontend: HTTP 200 + [ { recommendation_type, optimal_pit_lap,\nsuggested_compound, time_benefit_s, confidence, rationale } ]
    Frontend-->>User: Render RecommendationsList with RecommendationCards\n(pit window, compound, undercut/overcut opportunity)
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-06 |
| **Use Case Name** | Get Pit/Tire Recommendations |
| **Primary Actor** | Guest, Registered User |
| **Brief Description** | Allows users to receive AI-powered pit stop and tire compound recommendations based on the current race situation, helping identify the optimal pit window and undercut or overcut opportunities. |
| **Preconditions** | Historical pit stop data and tire degradation data exist for the selected circuit; strategy classifier model is loaded. |
| **Postconditions** | User receives one or more ranked recommendation cards showing the optimal pit lap, suggested tire compound, projected time benefit, and tactical rationale. |
| **Main Flows** | 1. User selects circuit, driver, current tire compound, and current lap number. 2. Frontend sends `GET /api/v1/recommendations`. 3. RecommendationService queries historical pit stop context from PostgreSQL. 4. Calls StrategyService for optimal strategy projection. 5. Calls TireUtils to evaluate compound viability. 6. Combines outputs into ranked recommendations. 7. Frontend renders RecommendationsList with individual RecommendationCards. |
| **Alternative Flows** | Insufficient historical data: RecommendationService returns a single low-confidence generic card with a `data_warning` field. |
| **Special Requirements** | Includes UC-17 (Run Strategy Simulation) and UC-18 (Run Pit Window Optimization). |
| **Frequency of Use** | High |

---

### UC-07 — Register Account

#### Sequence Diagram

```mermaid
sequenceDiagram
    actor Guest
    participant Frontend
    participant Backend
    participant PostgreSQL

    Guest->>Frontend: Fill registration form (username, email, password, confirm_password)
    Frontend->>Frontend: Validate password match and email format
    Frontend->>Backend: POST /api/v1/auth/register { username, email, password }
    Backend->>PostgreSQL: Check username and email uniqueness
    alt Username and Email Available
        PostgreSQL-->>Backend: No existing user found
        Backend->>Backend: Hash password (bcrypt)
        Backend->>PostgreSQL: INSERT user record
        PostgreSQL-->>Backend: User created
        Backend->>Backend: Generate JWT (7-day expiry)
        Backend-->>Frontend: HTTP 201 + { token, user: { id, username, email } }
        Frontend->>Frontend: Store JWT in localStorage
        Frontend-->>Guest: Redirect to home — logged in
    else Username or Email Already Taken
        PostgreSQL-->>Backend: User exists (conflict)
        Backend-->>Frontend: HTTP 409 Conflict + { detail: "Username or email already registered" }
        Frontend-->>Guest: Show inline error message below field
    end
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-07 |
| **Use Case Name** | Register Account |
| **Primary Actor** | Guest |
| **Brief Description** | Allows a new user to create an account to access personalized features and save race simulation history. |
| **Preconditions** | The chosen username and email are not already registered. |
| **Postconditions** | A new user account is created; the user is automatically logged in with a 7-day JWT token. |
| **Main Flows** | 1. Guest fills the registration form with username, email, password, and confirmation. 2. Frontend validates password match and email format. 3. Frontend sends `POST /api/v1/auth/register`. 4. Backend checks uniqueness. 5. Backend hashes password with bcrypt, inserts user, generates JWT. 6. Frontend stores token in localStorage and redirects to home. |
| **Alternative Flows** | Username or email already taken: Backend returns HTTP 409; frontend displays inline error under the relevant field. |
| **Special Requirements** | Passwords must be hashed using bcrypt. JWT must have a 7-day expiry. |
| **Frequency of Use** | Low (once per user) |

---

### UC-08 — Login

#### Sequence Diagram

```mermaid
sequenceDiagram
    actor Guest as Guest (Existing User)
    participant Frontend
    participant Backend
    participant PostgreSQL

    Guest->>Frontend: Fill username/email and password
    Frontend->>Backend: POST /api/v1/auth/login { username, password }
    Backend->>PostgreSQL: Fetch user record by username or email
    PostgreSQL-->>Backend: User record (or not found)
    alt Valid Credentials
        Backend->>Backend: Verify bcrypt password hash
        Backend->>Backend: Generate JWT (7-day expiry)
        Backend-->>Frontend: HTTP 200 + { token, user: { id, username, email } }
        Frontend->>Frontend: Store JWT in localStorage
        Frontend-->>Guest: Redirect to home page
    else Wrong Credentials
        Backend-->>Frontend: HTTP 401 Unauthorized + { detail: "Invalid credentials" }
        Frontend-->>Guest: Show inline error, clear password field
    end
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-08 |
| **Use Case Name** | Login |
| **Primary Actor** | Guest (Existing User) |
| **Brief Description** | Allows an existing user to authenticate and receive a JWT token for accessing protected features. |
| **Preconditions** | A user account with the given credentials exists in the database. |
| **Postconditions** | User is logged in; subsequent API requests include the JWT via Authorization header. |
| **Main Flows** | 1. User fills username/email and password. 2. Frontend sends `POST /api/v1/auth/login`. 3. Backend fetches user record, verifies bcrypt hash. 4. Returns JWT and user object (HTTP 200). 5. Frontend stores token and redirects to home. |
| **Alternative Flows** | Wrong credentials: Backend returns HTTP 401; frontend shows inline error and clears password field. |
| **Special Requirements** | JWT used in `Authorization: Bearer <token>` header for all subsequent protected requests. |
| **Frequency of Use** | Medium |

---

### UC-09 — Logout

#### Sequence Diagram

```mermaid
sequenceDiagram
    actor RegUser as Registered User
    participant Frontend
    participant AuthContext
    participant localStorage

    RegUser->>Frontend: Click user menu in Header → Sign Out
    Frontend->>AuthContext: Call logout()
    AuthContext->>localStorage: Remove JWT token
    AuthContext->>localStorage: Remove user object
    AuthContext->>AuthContext: Set auth state to null
    AuthContext-->>Frontend: Auth state cleared
    Frontend-->>RegUser: Redirect to home page (Guest mode)
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-09 |
| **Use Case Name** | Logout |
| **Primary Actor** | Registered User |
| **Brief Description** | Allows a logged-in user to end their authenticated session by removing the JWT from the client. |
| **Preconditions** | User is currently logged in with a valid JWT stored in localStorage. |
| **Postconditions** | JWT is removed from the client; the user is now in Guest mode. |
| **Main Flows** | 1. User clicks username in the Header → selects Sign Out. 2. Frontend calls `logout()` from AuthContext. 3. JWT token and user object removed from localStorage. 4. Auth state set to null. 5. User redirected to home page as Guest. |
| **Alternative Flows** | None. |
| **Special Requirements** | Logout is client-side only — no server-side token revocation is required (stateless JWT). |
| **Frequency of Use** | Low |

---

### UC-10 — Monitor System Health

#### Sequence Diagram

```mermaid
sequenceDiagram
    actor Admin
    participant Backend
    participant PostgreSQL
    participant MLModelLoader

    Admin->>Backend: GET /api/v1/health
    Backend-->>Admin: HTTP 200 + { "status": "ok", "version": "1.0.0" }

    Admin->>Backend: GET /api/v1/health/db
    Backend->>PostgreSQL: SELECT 1
    alt Database Reachable
        PostgreSQL-->>Backend: Result: 1
        Backend-->>Admin: HTTP 200 + { "status": "ok", "db": "connected" }
    else Database Offline
        PostgreSQL--xBackend: Connection error
        Backend-->>Admin: HTTP 503 + { "status": "error", "db": "unreachable" }
    end

    Admin->>Backend: GET /api/v1/health/models
    Backend->>MLModelLoader: check_all_loaded()
    MLModelLoader-->>Backend: { lap_time_model: true, strategy_classifier: true, pit_optimizer: false }
    Backend-->>Admin: HTTP 200 + { "models": { "lap_time_model": "loaded",\n"strategy_classifier": "loaded", "pit_optimizer": "missing" } }
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-10 |
| **Use Case Name** | Monitor System Health |
| **Primary Actor** | Admin |
| **Brief Description** | Allows an admin to verify that the API server, PostgreSQL database, and ML model artifacts are all operational and correctly loaded. |
| **Preconditions** | N/A |
| **Postconditions** | Caller can confirm the service status of the API, database connectivity, and ML model loading state. |
| **Main Flows** | 1. `GET /api/v1/health` → returns `{ status: "ok", version }`. 2. `GET /api/v1/health/db` → backend executes `SELECT 1`; returns connected or unreachable. 3. `GET /api/v1/health/models` → MLModelLoader checks each artifact; returns per-model load status. |
| **Alternative Flows** | Database offline: `/api/v1/health/db` returns HTTP 503. Model missing: `/api/v1/health/models` returns `"missing"` for unloaded artifacts without failing the request. |
| **Special Requirements** | N/A |
| **Frequency of Use** | On Demand / Automated monitoring |

---

### UC-11 — Trigger Data Sync

#### Sequence Diagram

```mermaid
sequenceDiagram
    actor Admin
    participant Backend
    participant DataSyncService
    participant FastF1Fetcher
    participant PostgreSQL

    Admin->>Backend: POST /api/v1/admin/sync { season: 2024, round: 5 }
    Backend->>DataSyncService: run_sync(season=2024, round=5)
    DataSyncService->>FastF1Fetcher: fetch_session(year=2024, round=5, session_type="R")
    FastF1Fetcher-->>DataSyncService: Raw FastF1 session object (laps, telemetry, pit_stops)
    DataSyncService->>DataSyncService: Transform raw data → ORM model instances
    DataSyncService->>PostgreSQL: UPSERT sessions, laps, telemetry, pit_stops
    PostgreSQL-->>DataSyncService: Records persisted
    DataSyncService-->>Backend: SyncResult { rounds_fetched: 1, laps_upserted: 1247, status: "success" }
    Backend-->>Admin: HTTP 200 + SyncResult
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-11 |
| **Use Case Name** | Trigger Data Sync |
| **Primary Actor** | Admin |
| **Brief Description** | Allows an admin to manually initiate a FastF1 data fetch for a specific season and round, persisting all session, lap, telemetry, and pit stop records into PostgreSQL. |
| **Preconditions** | The specified season and round session is available in the FastF1 library (i.e., the race weekend has concluded). |
| **Postconditions** | Session, lap, telemetry, and pit stop records for the specified round are upserted into PostgreSQL; existing records are updated if already present. |
| **Main Flows** | 1. Admin sends `POST /api/v1/admin/sync` with `{ season, round }`. 2. Backend calls `DataSyncService.run_sync()`. 3. FastF1Fetcher loads the session. 4. DataSyncService transforms raw DataFrames into ORM instances. 5. UPSERT into all relevant tables. 6. Returns sync summary (rounds fetched, laps upserted, status). |
| **Alternative Flows** | Session unavailable (race not yet held or FastF1 error): DataSyncService returns `{ status: "error", detail: "session not available" }`; Backend returns HTTP 422. |
| **Special Requirements** | Includes UC-14 (Fetch F1 Session Data) and UC-15 (Process & Persist Telemetry). |
| **Frequency of Use** | On Demand (after each race weekend) |

---

### UC-12 — Trigger Model Retrain

#### Sequence Diagram

```mermaid
sequenceDiagram
    actor Admin
    participant Backend
    participant TrainingPipeline
    participant FeatureEngineer
    participant PostgreSQL
    participant MLModelLoader

    Admin->>Backend: POST /api/v1/admin/retrain { model: "lap_time_model" }
    Backend->>TrainingPipeline: retrain(model_name="lap_time_model")
    TrainingPipeline->>PostgreSQL: Query all lap records for training\n(filter: valid lap times, no SC/VSC)
    PostgreSQL-->>TrainingPipeline: Raw training dataset
    TrainingPipeline->>FeatureEngineer: build_training_features(dataset)
    FeatureEngineer-->>TrainingPipeline: X_train, y_train (feature matrix + labels)
    TrainingPipeline->>TrainingPipeline: Train XGBoost model\n(cross-validation, hyperparameter tuning)
    TrainingPipeline->>TrainingPipeline: Serialize to .pkl artifact\n(ml_models/trained_models/lap_time_model.pkl)
    TrainingPipeline->>MLModelLoader: hot_reload("lap_time_model")
    MLModelLoader-->>TrainingPipeline: Model hot-reloaded in memory
    TrainingPipeline-->>Backend: TrainResult { model: "lap_time_model", rmse: 0.412, status: "success" }
    Backend-->>Admin: HTTP 200 + TrainResult
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-12 |
| **Use Case Name** | Trigger Model Retrain |
| **Primary Actor** | Admin |
| **Brief Description** | Allows an admin to trigger a full retraining of an ML model using all currently available lap data in the database, saving the updated artifact and hot-reloading it into memory. |
| **Preconditions** | Sufficient lap records exist in PostgreSQL; the target model name is valid. |
| **Postconditions** | A new `.pkl` artifact is saved; the model is hot-reloaded so subsequent predictions immediately use the updated model without a server restart. |
| **Main Flows** | 1. Admin sends `POST /api/v1/admin/retrain` with target model name. 2. TrainingPipeline queries all valid lap records from PostgreSQL. 3. FeatureEngineer builds training feature matrix. 4. XGBoost is trained with cross-validation. 5. Artifact serialized to `ml_models/trained_models/`. 6. MLModelLoader hot-reloads the model. 7. Returns training metrics (RMSE, status). |
| **Alternative Flows** | Insufficient data (fewer than minimum required laps): TrainingPipeline returns `{ status: "error", detail: "not enough training data" }`. |
| **Special Requirements** | Includes UC-19 (Perform Feature Engineering). Hot-reload must be thread-safe to avoid serving predictions during model swap. |
| **Frequency of Use** | On Demand (after major data accumulation or season change) |

---

### UC-13 — Run Scheduled Data Sync

#### Sequence Diagram

```mermaid
sequenceDiagram
    participant APScheduler
    participant DataSyncService
    participant FastF1Fetcher
    participant PostgreSQL

    APScheduler->>DataSyncService: Fire nightly sync job
    DataSyncService->>DataSyncService: Determine rounds not yet synced\n(current season)
    loop For each missing round
        DataSyncService->>FastF1Fetcher: fetch_session(year, round, "R")
        alt Session Available
            FastF1Fetcher-->>DataSyncService: Session data (laps, telemetry, pit_stops)
            DataSyncService->>PostgreSQL: UPSERT session, laps, telemetry, pit_stops
            PostgreSQL-->>DataSyncService: Confirmed
        else Session Not Yet Available
            FastF1Fetcher-->>DataSyncService: SessionNotAvailableError
            DataSyncService->>DataSyncService: Skip round, log warning
        end
    end
    DataSyncService-->>APScheduler: Nightly sync complete\n{ rounds_synced, total_laps_upserted }
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-13 |
| **Use Case Name** | Run Scheduled Data Sync |
| **Primary Actor** | Scheduler (APScheduler) |
| **Brief Description** | Automatically triggers a nightly data fetch job that syncs all newly available race rounds for the current season into PostgreSQL without manual admin intervention. |
| **Preconditions** | APScheduler is running; `FASTF1_CACHE_DIR` is configured; PostgreSQL is accessible. |
| **Postconditions** | All newly completed race rounds are ingested into the database; the system stays current with the live F1 calendar. |
| **Main Flows** | 1. APScheduler fires the nightly job. 2. DataSyncService determines which rounds for the current season are not yet synced. 3. For each missing round: fetches via FastF1, transforms, upserts into PostgreSQL. 4. Rounds whose sessions are not yet available are skipped and logged. 5. Summary logged on job completion. |
| **Alternative Flows** | N/A |
| **Special Requirements** | Includes UC-14 (Fetch F1 Session Data) and UC-15 (Process & Persist Telemetry). |
| **Frequency of Use** | Nightly (automated) |

---

### UC-14 — Fetch F1 Session Data

#### Sequence Diagram

```mermaid
sequenceDiagram
    participant Trigger as DataSyncService / Admin
    participant FastF1Fetcher
    participant FastF1Library
    participant DiskCache

    Trigger->>FastF1Fetcher: fetch_session(year=2024, round=5, session_type="R")
    FastF1Fetcher->>DiskCache: Check local cache (data/cache/)
    alt Cache Hit
        DiskCache-->>FastF1Fetcher: Cached session data
    else Cache Miss
        FastF1Fetcher->>FastF1Library: fastf1.get_session(2024, 5, "R").load()
        FastF1Library-->>FastF1Fetcher: Session object (laps DataFrame, telemetry, weather, pit_stops)
        FastF1Fetcher->>DiskCache: Write to disk cache
    end
    FastF1Fetcher->>FastF1Fetcher: Validate session completeness\n(check lap count, telemetry presence)
    alt Valid Session
        FastF1Fetcher-->>Trigger: Session object ready for processing
    else Incomplete or Unavailable Session
        FastF1Fetcher-->>Trigger: SessionNotAvailableError
    end
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-14 |
| **Use Case Name** | Fetch F1 Session Data |
| **Primary Actor** | DataSyncService, Admin |
| **Brief Description** | Retrieves a complete Formula One race session — including lap timings, telemetry, weather, and pit stop records — from the FastF1 library, using local disk cache to avoid redundant downloads. |
| **Preconditions** | The FastF1 library is installed; the session (year + round) has been officially published by Formula One. |
| **Postconditions** | A fully loaded FastF1 session object is available in memory for transformation and persistence. |
| **Main Flows** | 1. FastF1Fetcher checks local disk cache (`data/cache/`). 2. Cache hit: loads from disk. 3. Cache miss: calls `fastf1.get_session().load()` which downloads from the FastF1 API. 4. Writes result to disk cache. 5. Validates session completeness (lap count, telemetry presence). 6. Returns session object to calling service. |
| **Alternative Flows** | Session incomplete or race weekend not yet completed: Raises `SessionNotAvailableError`; calling service skips this round and logs a warning. |
| **Special Requirements** | FastF1 disk cache must be configured at `data/cache/` to prevent repeated downloads. |
| **Frequency of Use** | Nightly (automated) or on-demand |

---

### UC-15 — Process & Persist Telemetry

#### Sequence Diagram

```mermaid
sequenceDiagram
    participant DataSyncService
    participant DataCleaner
    participant PostgreSQL

    DataSyncService->>DataCleaner: clean(session_object)
    DataCleaner->>DataCleaner: Remove nulls, filter invalid laps\n(pit laps, safety car laps, outliers)
    DataCleaner-->>DataSyncService: Cleaned laps DataFrame

    DataSyncService->>DataSyncService: Map DataFrame rows → ORM instances\n(Session, Driver, Lap, Telemetry, PitStop)

    DataSyncService->>PostgreSQL: BEGIN TRANSACTION
    DataSyncService->>PostgreSQL: UPSERT sessions ON CONFLICT(year, round, type) DO UPDATE
    DataSyncService->>PostgreSQL: UPSERT drivers ON CONFLICT(driver_code) DO UPDATE
    DataSyncService->>PostgreSQL: UPSERT laps (bulk insert, 1000-row batches)
    DataSyncService->>PostgreSQL: UPSERT telemetry (bulk insert, 1000-row batches)
    DataSyncService->>PostgreSQL: UPSERT pit_stops ON CONFLICT DO UPDATE
    DataSyncService->>PostgreSQL: COMMIT
    PostgreSQL-->>DataSyncService: Transaction committed
    DataSyncService-->>DataSyncService: Log upsert counts per table
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-15 |
| **Use Case Name** | Process & Persist Telemetry |
| **Primary Actor** | System (DataSyncService) |
| **Brief Description** | Cleans and transforms raw FastF1 session data into ORM model instances and bulk-upserts them into PostgreSQL in a single atomic transaction. |
| **Preconditions** | A valid FastF1 session object has been fetched via UC-14. |
| **Postconditions** | All session, driver, lap, telemetry, and pit stop records are persisted to PostgreSQL; existing records are updated without duplicates. |
| **Main Flows** | 1. DataCleaner filters out null laps, pit-in/out laps, safety car laps, and statistical outliers. 2. Cleaned DataFrame rows are mapped to SQLAlchemy ORM instances. 3. All tables upserted inside a single PostgreSQL transaction (conflict resolution via ON CONFLICT DO UPDATE). 4. Bulk inserts use 1000-row batches for performance. 5. Transaction committed; upsert counts logged per table. |
| **Alternative Flows** | Transaction error: Full rollback; DataSyncService logs the error and marks the round as failed for retry. |
| **Special Requirements** | Bulk upsert must handle foreign key ordering (sessions before laps, laps before telemetry). |
| **Frequency of Use** | Nightly (automated) or on-demand |

---

### UC-16 — Run Lap Time Inference

#### Sequence Diagram

```mermaid
sequenceDiagram
    participant LapTimeService
    participant Scaler
    participant XGBoostModel
    participant ModelLoader

    LapTimeService->>ModelLoader: get_model("lap_time_model")
    alt Model Loaded in Memory
        ModelLoader-->>LapTimeService: XGBoostRegressor instance
        LapTimeService->>Scaler: transform(feature_vector)
        Scaler-->>LapTimeService: normalized_input
        LapTimeService->>XGBoostModel: predict(normalized_input)
        XGBoostModel-->>LapTimeService: predicted_value (seconds)
        LapTimeService->>XGBoostModel: predict_proba / get_confidence()
        XGBoostModel-->>LapTimeService: confidence_interval { lower, upper }
        LapTimeService-->>LapTimeService: Build PredictionResult
    else Model Not in Memory
        ModelLoader-->>LapTimeService: ModelNotLoadedError
        LapTimeService-->>LapTimeService: Compute heuristic fallback\n(avg from comparable laps in DB)
    end
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-16 |
| **Use Case Name** | Run Lap Time Inference |
| **Primary Actor** | System (LapTimeService) |
| **Brief Description** | Executes XGBoost regression inference on a preprocessed feature vector to produce a predicted lap time in seconds and an associated confidence interval. |
| **Preconditions** | The `lap_time_model.pkl` artifact has been loaded by ModelLoader at application startup; the feature vector has been scaled by UC-19. |
| **Postconditions** | A predicted lap time and confidence interval are returned to LapTimeService for formatting and delivery to the API layer. |
| **Main Flows** | 1. LapTimeService requests the XGBoostRegressor instance from ModelLoader. 2. Scaler normalizes the input feature vector. 3. XGBoostModel produces a point prediction in seconds. 4. Confidence interval is derived from prediction variance. 5. PredictionResult assembled and returned. |
| **Alternative Flows** | Model not loaded: Falls back to averaging comparable historical laps from the database and marks result as a heuristic. |
| **Special Requirements** | Model must be held in memory (not loaded per-request) to meet the < 3-second latency target. |
| **Frequency of Use** | High (every lap time prediction request) |

---

### UC-17 — Run Strategy Simulation

#### Sequence Diagram

```mermaid
sequenceDiagram
    participant StrategyService
    participant StrategyClassifier
    participant TireDegradationModel
    participant ModelLoader

    StrategyService->>ModelLoader: get_model("strategy_classifier")
    ModelLoader-->>StrategyService: StrategyClassifier instance
    StrategyService->>StrategyClassifier: predict(conditions_vector)
    StrategyClassifier-->>StrategyService: recommended_strategy_type (ONE_STOP / TWO_STOP / THREE_STOP)

    loop For each strategy type to evaluate
        StrategyService->>TireDegradationModel: compute_stint_lap_times(\n  compound, laps_in_stint, deg_rate, base_pace\n)
        TireDegradationModel-->>StrategyService: stint_lap_times[] (per-lap seconds)
        StrategyService->>StrategyService: Sum stint times + pit_loss_time_s
        StrategyService->>StrategyService: Record total_race_time_s for strategy
    end

    StrategyService->>StrategyService: Sort strategies by total_race_time_s ASC
    StrategyService->>StrategyService: Flag recommended_strategy (classifier output)
    StrategyService-->>StrategyService: Return strategies[] with rankings
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-17 |
| **Use Case Name** | Run Strategy Simulation |
| **Primary Actor** | System (StrategyService) |
| **Brief Description** | Uses the strategy classifier model and a tire degradation model to compute and compare projected total race times for each candidate pit strategy. |
| **Preconditions** | Strategy classifier model is loaded; tire degradation coefficients are available for the selected circuit and compound. |
| **Postconditions** | A ranked list of strategy scenarios (one-stop, two-stop, three-stop) with projected total race times is returned, with the classifier-recommended strategy flagged. |
| **Main Flows** | 1. StrategyService fetches StrategyClassifier from ModelLoader. 2. Classifier predicts recommended strategy type from race conditions. 3. For each strategy type: TireDegradationModel computes per-lap times for each stint. 4. Pit loss time added for each stop. 5. Total race time summed per strategy. 6. Strategies sorted by total time; recommended strategy flagged. |
| **Alternative Flows** | Classifier model not loaded: All strategy types are simulated without a recommended flag; a `warning` field is returned. |
| **Special Requirements** | N/A |
| **Frequency of Use** | High (called by UC-02 and UC-06) |

---

### UC-18 — Run Pit Window Optimization

#### Sequence Diagram

```mermaid
sequenceDiagram
    participant StrategyService
    participant PitOptimizer
    participant ModelLoader

    StrategyService->>ModelLoader: get_model("pit_optimizer")
    alt Optimizer Model Loaded
        ModelLoader-->>StrategyService: PitOptimizationModel instance
        StrategyService->>PitOptimizer: optimize(\n  stint_lap_times[], pit_loss_s, total_laps\n)
        PitOptimizer->>PitOptimizer: Minimize total_time over pit_lap variable\n(scipy.optimize or grid search)
        PitOptimizer-->>StrategyService: { optimal_pit_lap, minimum_total_time_s }
    else Optimizer Model Not Loaded
        ModelLoader-->>StrategyService: ModelNotLoadedError
        StrategyService->>StrategyService: Grid-search pit_lap over [laps_range]\nSelect lap with minimum computed total_time
        StrategyService-->>StrategyService: { optimal_pit_lap (heuristic), total_time_s }
    end
    StrategyService-->>StrategyService: Attach optimal_pit_lap to strategy scenario
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-18 |
| **Use Case Name** | Run Pit Window Optimization |
| **Primary Actor** | System (StrategyService) |
| **Brief Description** | Calculates the optimal pit lap within a given strategy scenario by minimizing projected total race time over all valid pit lap candidates. |
| **Preconditions** | Stint lap times have been computed by UC-17; pit loss constant is available for the selected circuit. |
| **Postconditions** | The optimal pit lap number and corresponding minimum total race time are returned for the strategy scenario. |
| **Main Flows** | 1. StrategyService loads PitOptimizationModel from ModelLoader. 2. PitOptimizer minimizes `total_time(pit_lap)` using scipy.optimize or a grid search over valid lap ranges. 3. Returns `{ optimal_pit_lap, minimum_total_time_s }`. |
| **Alternative Flows** | Optimizer model not loaded: StrategyService performs a pure grid search across all valid pit laps as a heuristic fallback. |
| **Special Requirements** | Optimization must converge within < 200 ms to remain within the overall 3-second API latency target. |
| **Frequency of Use** | High (called by UC-02 and UC-06) |

---

### UC-19 — Perform Feature Engineering

#### Sequence Diagram

```mermaid
sequenceDiagram
    participant Caller as LapTimeService / TrainingPipeline
    participant DataCleaner
    participant FeatureEngineer
    participant Scaler

    Caller->>DataCleaner: clean(raw_input)
    DataCleaner->>DataCleaner: Remove nulls, clip outliers,\nnormalize compound labels
    DataCleaner-->>Caller: Cleaned input dict

    Caller->>FeatureEngineer: transform(cleaned_input)
    FeatureEngineer->>FeatureEngineer: Encode tire_compound (one-hot)
    FeatureEngineer->>FeatureEngineer: Compute tire_age_squared (degradation proxy)
    FeatureEngineer->>FeatureEngineer: Compute fuel_corrected_pace\n(lap_time - fuel_load × 0.03)
    FeatureEngineer->>FeatureEngineer: Bin track_temp into 5-degree bands
    FeatureEngineer->>FeatureEngineer: Append driver historical pace offset
    FeatureEngineer-->>Caller: Raw feature vector

    Caller->>Scaler: transform(feature_vector)
    Scaler-->>Caller: Normalized feature vector (ready for ML inference)
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-19 |
| **Use Case Name** | Perform Feature Engineering |
| **Primary Actor** | System (LapTimeService, TrainingPipeline) |
| **Brief Description** | Transforms raw user input or database records into a scaled, ML-ready feature vector by cleaning, encoding, and deriving domain-specific features. |
| **Preconditions** | Raw input data has been validated by Pydantic schemas. |
| **Postconditions** | A normalized feature vector is ready for consumption by any of the ML inference modules. |
| **Main Flows** | 1. DataCleaner removes nulls, clips outliers, and normalizes compound labels. 2. FeatureEngineer one-hot-encodes tire compound, computes `tire_age_squared`, derives fuel-corrected pace, bins track temperature, and appends driver historical pace offset. 3. Scaler applies StandardScaler / MinMaxScaler to produce the final normalized feature vector. |
| **Alternative Flows** | N/A |
| **Special Requirements** | Scaler must use the same fitted parameters as during model training (loaded from `.pkl`). |
| **Frequency of Use** | High (every prediction request and model retrain) |

---

### UC-20 — Filter by Season / Circuit

#### Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Frontend
    participant Backend
    participant PostgreSQL

    User->>Frontend: Select season from year dropdown\nOR select circuit from circuit dropdown
    Frontend->>Frontend: Update query params in URL\n(season=2024, circuit_id=monza)
    Frontend->>Backend: GET /api/v1/rankings?type=driver&season=2024\nOR GET /api/v1/telemetry?circuit_id=monza&year=2024
    Backend->>PostgreSQL: Filter query WHERE season = 2024\nAND circuit_id = monza
    PostgreSQL-->>Backend: Filtered result set
    Backend-->>Frontend: JSON response scoped to selected filters
    Frontend-->>User: Re-render table / chart with filtered data
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-20 |
| **Use Case Name** | Filter by Season / Circuit |
| **Primary Actor** | Guest, Registered User |
| **Brief Description** | Allows users to scope rankings, telemetry, and analysis views to a specific Formula One season year and/or circuit. |
| **Preconditions** | Data for the selected season and circuit has been ingested into PostgreSQL. |
| **Postconditions** | All visible data on the page is scoped to the user-selected season and circuit. |
| **Main Flows** | 1. User selects a season year from the dropdown or a circuit from the circuit selector. 2. Frontend updates URL query parameters. 3. Frontend sends a new API request with the updated filters. 4. Backend applies the filters in the SQL query. 5. Returns filtered result set. 6. Frontend re-renders the relevant component. |
| **Alternative Flows** | No data for selection: Backend returns an empty array; frontend displays "No data available for this selection." |
| **Special Requirements** | Circuit dropdown is populated from the `CIRCUITS` constant (24 F1 circuits). |
| **Frequency of Use** | High |

---

### UC-21 — Filter by Driver / Constructor

#### Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Frontend
    participant Backend
    participant PostgreSQL

    User->>Frontend: Select driver from driver dropdown\nOR select constructor from team dropdown
    Frontend->>Frontend: Update query params\n(driver_id=VER or constructor_id=red_bull)
    Frontend->>Backend: GET /api/v1/telemetry?driver_id=VER&...\nOR GET /api/v1/rankings?type=constructor&...
    Backend->>PostgreSQL: Filter query WHERE driver_id = 'VER'\nOR WHERE constructor_id = 'red_bull'
    PostgreSQL-->>Backend: Filtered result set
    Backend-->>Frontend: JSON response scoped to selected driver or constructor
    Frontend-->>User: Re-render table / chart with filtered data

    opt User clears filter
        User->>Frontend: Select "All Drivers" from dropdown
        Frontend->>Backend: GET /api/v1/... (no driver_id param)
        Backend-->>Frontend: Full unfiltered dataset
        Frontend-->>User: Re-render with all drivers
    end
```

#### Use Case Description

| Field | Detail |
|-------|--------|
| **Use Case ID** | UC-21 |
| **Use Case Name** | Filter by Driver / Constructor |
| **Primary Actor** | Guest, Registered User |
| **Brief Description** | Allows users to scope telemetry analysis, rankings, and driver statistics views to a specific driver or constructor team. |
| **Preconditions** | Driver and constructor records exist in the database for the current season. |
| **Postconditions** | All visible data is scoped to the selected driver or constructor; clearing the filter restores the full dataset. |
| **Main Flows** | 1. User selects a driver or constructor from the relevant dropdown. 2. Frontend updates URL query parameters. 3. Frontend sends a new API request with the driver_id or constructor_id filter. 4. Backend applies the filter in the SQL query. 5. Returns filtered result set. 6. Frontend re-renders the component. |
| **Alternative Flows** | User clears filter (selects "All Drivers"): Frontend sends request without filter param; backend returns full unfiltered dataset. |
| **Special Requirements** | Driver dropdown must display the 3-letter driver code alongside the full name (e.g., VER — Max Verstappen). |
| **Frequency of Use** | High |
