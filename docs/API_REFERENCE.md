# API Reference — F1-Strategy-Sim

All endpoints are prefixed with `/api/v1`. The interactive Swagger UI is available at `http://localhost:8000/docs` when running locally.

---

## Base URL

```
http://localhost:8000/api/v1       (development)
https://api.f1-strategy-sim.com/v1 (production)
```

---

## Authentication

Protected endpoints require a Bearer token in the `Authorization` header:

```
Authorization: Bearer <jwt_token>
```

---

## Endpoints

### Lap Time Prediction

#### `POST /lap-times`

Predict the lap time for a driver given race parameters.

**Request body**

```json
{
  "driver_id": "VER",
  "session_id": 1,
  "tire_compound": "SOFT",
  "tire_age_laps": 5,
  "fuel_load_kg": 80.0,
  "track_temp_celsius": 42.0,
  "air_temp_celsius": 28.0,
  "lap_number": 12
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `driver_id` | string | yes | 3-letter driver code (e.g. `VER`, `HAM`) |
| `session_id` | integer | yes | Database session ID |
| `tire_compound` | enum | yes | `SOFT`, `MEDIUM`, `HARD`, `INTER`, `WET` |
| `tire_age_laps` | integer | yes | Number of laps on current set |
| `fuel_load_kg` | float | yes | Estimated fuel load in kg |
| `track_temp_celsius` | float | yes | Track surface temperature |
| `air_temp_celsius` | float | no | Ambient air temperature |
| `lap_number` | integer | yes | Target lap number in the race |

**Response `200 OK`**

```json
{
  "predicted_lap_time_s": 91.245,
  "confidence_interval": {
    "lower": 90.812,
    "upper": 91.678
  },
  "comparable_laps": [
    { "lap_number": 11, "actual_time_s": 91.102, "driver_id": "VER" }
  ],
  "model_version": "1.2.0"
}
```

---

#### `GET /lap-times/history`

Retrieve historical lap times for a driver in a session.

**Query parameters**

| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `driver_id` | string | yes | Driver code |
| `session_id` | integer | yes | Session ID |
| `tire_compound` | enum | no | Filter by compound |

**Response `200 OK`**

```json
{
  "driver_id": "VER",
  "session_id": 1,
  "laps": [
    {
      "lap_number": 1,
      "lap_time_s": 93.512,
      "tire_compound": "SOFT",
      "tire_age_laps": 1,
      "is_personal_best": false
    }
  ]
}
```

---

### Strategy Simulation

#### `POST /strategies/simulate`

Simulate a race strategy and return optimal pit windows.

**Request body**

```json
{
  "session_id": 1,
  "driver_id": "LEC",
  "total_laps": 57,
  "starting_compound": "MEDIUM",
  "strategy_type": "ONE_STOP",
  "initial_fuel_kg": 110.0
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `session_id` | integer | yes | Reference session for historical data |
| `driver_id` | string | yes | Driver code |
| `total_laps` | integer | yes | Total race laps |
| `starting_compound` | enum | yes | Initial tire compound |
| `strategy_type` | enum | yes | `ONE_STOP`, `TWO_STOP`, `THREE_STOP` |
| `initial_fuel_kg` | float | yes | Fuel load at race start |

**Response `200 OK`**

```json
{
  "strategy_type": "ONE_STOP",
  "pit_windows": [
    {
      "lap": 28,
      "compound_in": "MEDIUM",
      "compound_out": "HARD",
      "time_loss_s": 22.4,
      "net_gain_s": 4.1
    }
  ],
  "total_race_time_s": 5432.8,
  "comparison": {
    "TWO_STOP": {
      "total_race_time_s": 5438.2,
      "delta_s": 5.4
    }
  }
}
```

---

#### `GET /strategies/comparison`

Compare multiple strategies side-by-side for a given race.

**Query parameters**

| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `session_id` | integer | yes | Session to compare against |
| `driver_id` | string | yes | Driver code |
| `strategies` | string | yes | Comma-separated: `ONE_STOP,TWO_STOP` |

---

### Rankings

#### `GET /rankings/drivers`

Return the current driver standings ranked by performance metrics.

**Query parameters**

| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `season` | integer | no | Season year (default: current) |
| `circuit_id` | string | no | Filter by specific circuit |
| `metric` | enum | no | `RACE_PACE`, `QUALIFYING_PACE`, `CONSISTENCY` (default: `RACE_PACE`) |

**Response `200 OK`**

```json
{
  "season": 2024,
  "metric": "RACE_PACE",
  "rankings": [
    {
      "rank": 1,
      "driver_id": "VER",
      "driver_name": "Max Verstappen",
      "constructor": "Red Bull Racing",
      "score": 94.7,
      "races_analyzed": 22
    }
  ]
}
```

---

#### `GET /rankings/constructors`

Return constructor standings ranked by team performance.

**Query parameters:** Same as `/rankings/drivers` minus `metric`.

---

#### `GET /rankings/drivers/{driver_id}/stats`

Return detailed statistics for a single driver.

**Path parameters**

| Param | Type | Description |
|-------|------|-------------|
| `driver_id` | string | 3-letter driver code |

---

### Telemetry

#### `GET /telemetry`

Retrieve telemetry channels for a specific lap.

**Query parameters**

| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `session_id` | integer | yes | Session ID |
| `driver_id` | string | yes | Driver code |
| `lap_number` | integer | yes | Lap number |
| `channels` | string | no | Comma-separated: `speed,throttle,brake,gear,rpm` |

**Response `200 OK`**

```json
{
  "driver_id": "HAM",
  "lap_number": 15,
  "session_id": 1,
  "sample_rate_hz": 10,
  "channels": {
    "speed": [280, 285, 290, ...],
    "throttle": [100, 98, 95, ...],
    "brake": [0, 0, 5, ...],
    "distance_m": [0, 10, 20, ...]
  }
}
```

---

#### `GET /telemetry/compare`

Overlay telemetry from two drivers on the same lap.

**Query parameters**

| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `session_id` | integer | yes | Session ID |
| `driver_a` | string | yes | First driver code |
| `driver_b` | string | yes | Second driver code |
| `lap_number` | integer | yes | Lap number to compare |

---

### Recommendations

#### `GET /recommendations`

Get AI-powered race strategy recommendations.

**Query parameters**

| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `session_id` | integer | yes | Current session |
| `driver_id` | string | yes | Driver code |
| `current_lap` | integer | yes | Current race lap |
| `current_compound` | enum | yes | Current tire compound |
| `tire_age_laps` | integer | yes | Laps on current tires |
| `position` | integer | no | Current race position |

**Response `200 OK`**

```json
{
  "driver_id": "SAI",
  "current_lap": 31,
  "recommendations": [
    {
      "type": "PIT_NOW",
      "confidence": 0.87,
      "suggested_compound": "HARD",
      "reasoning": "Tire deg exceeds threshold; undercut window opens next lap",
      "predicted_position_gain": 1
    },
    {
      "type": "EXTEND",
      "confidence": 0.61,
      "laps_to_extend": 3,
      "reasoning": "Safety car probability elevated in next 3 laps"
    }
  ]
}
```

---

## Error Responses

All errors follow this envelope:

```json
{
  "detail": "Human-readable error message",
  "error_code": "VALIDATION_ERROR",
  "timestamp": "2024-11-15T14:32:00Z"
}
```

| HTTP Status | `error_code` | Meaning |
|-------------|-------------|---------|
| 400 | `VALIDATION_ERROR` | Invalid request body or params |
| 401 | `UNAUTHORIZED` | Missing or invalid token |
| 404 | `NOT_FOUND` | Resource does not exist |
| 422 | `UNPROCESSABLE_ENTITY` | Pydantic schema validation failure |
| 500 | `INTERNAL_ERROR` | Unexpected server error |
