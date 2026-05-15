import argparse
import json
import logging
import os
import sys
import time
from pathlib import Path
from typing import Optional

import fastf1
import pandas as pd
import psycopg2
import requests
from fastf1.exceptions import RateLimitExceededError
from psycopg2.extras import execute_values
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Bootstrap
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)

# Silence FastF1's internal loggers — they are noisy and duplicate our output.
# propagate=False prevents FastF1 warnings from also firing through the root
# handler (which would print every message twice with different formats).
# requests_cache is also silenced: FastF1 uses it internally and it emits 429
# "using cached response" warnings on every Jolpica revalidation attempt —
# the data is served from cache anyway so these are harmless noise.
for _ff1_logger in ("fastf1", "fastf1.core", "fastf1.req", "fastf1._api",
                    "fastf1.logger", "fastf1.ergast",
                    "requests_cache", "requests_cache.session"):
    _l = logging.getLogger(_ff1_logger)
    _l.setLevel(logging.ERROR)   # suppress routine warnings (no-lap-data, accuracy checks)
    _l.propagate = False          # prevent double-printing via root handler

# FastF1 cache
CACHE_DIR = os.getenv("FASTF1_CACHE_DIR", str(ROOT / "data" / "cache"))
Path(CACHE_DIR).mkdir(parents=True, exist_ok=True)
fastf1.Cache.enable_cache(CACHE_DIR)

# FastF1 only has live-timing data from this year onward
FASTF1_MIN_YEAR = 2018

# Jolpica API base (Ergast replacement — free, no auth required)
JOLPICA_BASE = "https://api.jolpi.ca/ergast/f1"

# Tire compound normalisation across 15 years of naming changes
COMPOUND_MAP = {
    "SOFT":         "SOFT",
    "MEDIUM":       "MEDIUM",
    "HARD":         "HARD",
    "INTERMEDIATE": "INTER",
    "INTER":        "INTER",
    "WET":          "WET",
    "HYPERSOFT":    "SOFT",
    "ULTRASOFT":    "SOFT",
    "SUPERSOFT":    "SOFT",
    "SUPERHARD":    "HARD",
    "UNKNOWN":      "UNKNOWN",
}


# ---------------------------------------------------------------------------
# DB connection
# ---------------------------------------------------------------------------

def get_connection() -> psycopg2.extensions.connection:
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        log.error("DATABASE_URL not set. Run setup_db.py first.")
        sys.exit(1)
    return psycopg2.connect(db_url)


# ---------------------------------------------------------------------------
# Shared DB upsert helpers
# ---------------------------------------------------------------------------

def upsert_constructor(cur, name: str) -> int:
    name = name.strip() or "Unknown"
    cur.execute(
        """
        INSERT INTO constructors (name, short_name, active)
        VALUES (%s, %s, TRUE)
        ON CONFLICT (name) DO NOTHING
        """,
        (name, name[:30]),
    )
    cur.execute("SELECT id FROM constructors WHERE name = %s", (name,))
    return cur.fetchone()[0]


def upsert_driver(cur, driver_code: str, full_name: Optional[str],
                  nationality: Optional[str], constructor_id: Optional[int]) -> int:
    driver_code = driver_code.strip().upper()[:3]
    # Fall back to the driver code only when inserting a brand-new row.
    # On conflict, only overwrite full_name / nationality if a non-null value
    # is supplied — this prevents the FastF1 fallback path from clobbering the
    # proper names that came from seed data or Jolpica.
    insert_name = full_name or driver_code
    cur.execute(
        """
        INSERT INTO drivers (driver_code, full_name, nationality, constructor_id, active)
        VALUES (%s, %s, %s, %s, TRUE)
        ON CONFLICT (driver_code) DO UPDATE
            SET full_name      = CASE
                                     WHEN char_length(EXCLUDED.full_name) > 3
                                     THEN EXCLUDED.full_name
                                     ELSE drivers.full_name
                                 END,
                nationality    = COALESCE(EXCLUDED.nationality,    drivers.nationality),
                constructor_id = COALESCE(EXCLUDED.constructor_id, drivers.constructor_id),
                active         = TRUE
        """,
        (driver_code, insert_name, nationality, constructor_id),
    )
    cur.execute("SELECT id FROM drivers WHERE driver_code = %s", (driver_code,))
    return cur.fetchone()[0]


def upsert_session(cur, year: int, round_number: int, circuit_id: str,
                   circuit_name: str, session_type: str, session_date,
                   total_laps: Optional[int], weather_json: Optional[str]) -> int:
    cur.execute(
        """
        INSERT INTO sessions
            (year, round_number, circuit_id, circuit_name,
             session_type, session_date, total_laps, weather)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s::jsonb)
        ON CONFLICT (year, round_number, session_type) DO UPDATE
            SET total_laps  = COALESCE(EXCLUDED.total_laps, sessions.total_laps),
                weather     = COALESCE(EXCLUDED.weather,    sessions.weather)
        RETURNING id
        """,
        (year, round_number, circuit_id, circuit_name,
         session_type, session_date, total_laps, weather_json),
    )
    return cur.fetchone()[0]


# ---------------------------------------------------------------------------
# Utility helpers
# ---------------------------------------------------------------------------

def normalise_compound(raw) -> str:
    if pd.isna(raw) if isinstance(raw, float) else (raw is None):
        return "UNKNOWN"
    return COMPOUND_MAP.get(str(raw).upper(), "UNKNOWN")


def safe_float(val) -> Optional[float]:
    try:
        f = float(val)
        return None if pd.isna(f) else f
    except (TypeError, ValueError):
        return None


def timedelta_to_s(td) -> Optional[float]:
    try:
        if pd.isna(td):
            return None
    except (TypeError, ValueError):
        pass
    try:
        return td.total_seconds()
    except AttributeError:
        return None


def safe_int(val, default: int = 0) -> int:
    """Convert val to int, returning default on NaN / None / unparseable."""
    try:
        f = float(val)
        return default if pd.isna(f) else int(f)
    except (TypeError, ValueError):
        return default


def estimate_fuel(lap_number: int, total_laps: int,
                  fuel_start_kg: float = 105.0) -> float:
    burn_rate = fuel_start_kg / max(total_laps, 1)
    return max(round(fuel_start_kg - (lap_number - 1) * burn_rate, 2), 0.0)


def time_str_to_s(t: Optional[str]) -> Optional[float]:
    """Convert 'M:SS.mmm' or 'SS.mmm' string from Jolpica to float seconds."""
    if not t:
        return None
    try:
        if ":" in t:
            m, rest = t.split(":", 1)
            return int(m) * 60 + float(rest)
        return float(t)
    except (ValueError, TypeError):
        return None


def jolpica_get(url: str, retries: int = 3) -> Optional[dict]:
    """GET a Jolpica/Ergast endpoint, return parsed JSON or None on failure."""
    for attempt in range(retries):
        try:
            resp = requests.get(url, timeout=15)
            if resp.status_code == 200:
                return resp.json()
            if resp.status_code == 429:
                # Rate limited — back off much longer before retrying
                wait = 30 * (attempt + 1)
                log.warning("    Jolpica rate limit (429) — waiting %ds (retry %d/%d) …",
                            wait, attempt + 1, retries)
                time.sleep(wait)
                continue
            log.debug("    Jolpica %s → HTTP %d", url, resp.status_code)
        except requests.RequestException as exc:
            log.debug("    Jolpica request error (attempt %d): %s", attempt + 1, exc)
        time.sleep(1.5 * (attempt + 1))
    log.warning("    Failed to fetch: %s", url)
    return None


# ===========================================================================
# SOURCE A — Jolpica API  (standings + qualifying, 2000+)
# ===========================================================================

def fetch_jolpica_season(conn, year: int, only_round: Optional[int]) -> None:
    """Fetch qualifying results + standings for one season via Jolpica."""
    log.info("  [Jolpica] Season %d — fetching schedule …", year)

    data = jolpica_get(f"{JOLPICA_BASE}/{year}.json?limit=50")
    if not data:
        return

    races = data.get("MRData", {}).get("RaceTable", {}).get("Races", [])
    if not races:
        log.info("    No races found for %d.", year)
        return

    for race in races:
        round_number = int(race["round"])
        if only_round is not None and round_number != only_round:
            continue

        circuit_id   = race.get("Circuit", {}).get("circuitId", "unknown")
        circuit_name = race.get("raceName", "Unknown Grand Prix")
        race_date    = race.get("date")

        log.info("    R%02d — %s", round_number, circuit_name)

        try:
            with conn.cursor() as cur:
                race_session_id = upsert_session(
                    cur, year, round_number, circuit_id, circuit_name,
                    "R", race_date, None, None,
                )
                qual_session_id = upsert_session(
                    cur, year, round_number, circuit_id, circuit_name,
                    "Q", race_date, None, None,
                )
                conn.commit()

                _fetch_race_results(cur, conn, year, round_number,
                                    race_session_id, circuit_id, circuit_name, race_date)
                _fetch_qualifying_results(cur, conn, year, round_number,
                                          qual_session_id, circuit_id, circuit_name, race_date)
        except Exception as exc:
            conn.rollback()
            log.warning("    R%02d failed, rolled back: %s", round_number, exc)

        time.sleep(0.4)   # polite rate limiting

    # Standings after the final round of the season
    try:
        _fetch_driver_standings(conn, year, only_round)
    except Exception as exc:
        conn.rollback()
        log.warning("    Driver standings failed, rolled back: %s", exc)

    try:
        _fetch_constructor_standings(conn, year, only_round)
    except Exception as exc:
        conn.rollback()
        log.warning("    Constructor standings failed, rolled back: %s", exc)


def _fetch_race_results(cur, conn, year, round_number,
                        session_id, circuit_id, circuit_name, race_date) -> None:
    data = jolpica_get(f"{JOLPICA_BASE}/{year}/{round_number}/results.json")
    if not data:
        return

    races = data.get("MRData", {}).get("RaceTable", {}).get("Races", [])
    if not races:
        return

    # Use dict keyed by (session_id, driver_id) to eliminate duplicates
    # before execute_values — PostgreSQL raises if the same row is targeted twice.
    rows_dict: dict = {}
    for result in races[0].get("Results", []):
        drv      = result.get("Driver", {})
        ctor     = result.get("Constructor", {})
        code     = (drv.get("code") or drv.get("driverId", "UNK"))[:3].upper()
        name     = f'{drv.get("givenName", "")} {drv.get("familyName", "")}'.strip()
        nat      = drv.get("nationality")
        team     = ctor.get("name", "Unknown")

        const_id = upsert_constructor(cur, team)
        drv_id   = upsert_driver(cur, code, name, nat, const_id)

        position = int(result["position"]) if result.get("position", "").isdigit() else None
        grid     = int(result["grid"]) if result.get("grid", "0").isdigit() else None
        points   = float(result.get("points", 0))
        laps     = int(result.get("laps", 0) or 0)
        status   = result.get("status", "")
        fl_time  = time_str_to_s(
            result.get("FastestLap", {}).get("Time", {}).get("time")
        )
        is_fl    = result.get("FastestLap", {}).get("rank", "0") == "1"

        rows_dict[(session_id, drv_id)] = (
            session_id, drv_id, const_id,
            position, grid, points, laps, status, is_fl, fl_time,
        )
    rows = list(rows_dict.values())

    if rows:
        execute_values(
            cur,
            """
            INSERT INTO race_results
                (session_id, driver_id, constructor_id,
                 position, grid_position, points, laps_completed,
                 status, fastest_lap, fastest_lap_time_s)
            VALUES %s
            ON CONFLICT (session_id, driver_id) DO UPDATE
                SET position          = EXCLUDED.position,
                    grid_position     = EXCLUDED.grid_position,
                    points            = EXCLUDED.points,
                    laps_completed    = EXCLUDED.laps_completed,
                    status            = EXCLUDED.status,
                    fastest_lap       = EXCLUDED.fastest_lap,
                    fastest_lap_time_s= EXCLUDED.fastest_lap_time_s
            """,
            rows,
        )
        conn.commit()
        log.debug("      Upserted %d race results.", len(rows))


def _fetch_qualifying_results(cur, conn, year, round_number,
                               session_id, circuit_id, circuit_name, race_date) -> None:
    data = jolpica_get(f"{JOLPICA_BASE}/{year}/{round_number}/qualifying.json")
    if not data:
        return

    races = data.get("MRData", {}).get("RaceTable", {}).get("Races", [])
    if not races:
        return

    rows_dict: dict = {}
    for result in races[0].get("QualifyingResults", []):
        drv     = result.get("Driver", {})
        ctor    = result.get("Constructor", {})
        code    = (drv.get("code") or drv.get("driverId", "UNK"))[:3].upper()
        name    = f'{drv.get("givenName", "")} {drv.get("familyName", "")}'.strip()
        nat     = drv.get("nationality")
        team    = ctor.get("name", "Unknown")

        const_id = upsert_constructor(cur, team)
        drv_id   = upsert_driver(cur, code, name, nat, const_id)

        pos = int(result["position"]) if result.get("position", "").isdigit() else None
        q1  = time_str_to_s(result.get("Q1"))
        q2  = time_str_to_s(result.get("Q2"))
        q3  = time_str_to_s(result.get("Q3"))

        rows_dict[(session_id, drv_id)] = (session_id, drv_id, const_id, pos, q1, q2, q3)
    rows = list(rows_dict.values())

    if rows:
        execute_values(
            cur,
            """
            INSERT INTO qualifying_results
                (session_id, driver_id, constructor_id,
                 position, q1_time_s, q2_time_s, q3_time_s)
            VALUES %s
            ON CONFLICT (session_id, driver_id) DO UPDATE
                SET position  = EXCLUDED.position,
                    q1_time_s = EXCLUDED.q1_time_s,
                    q2_time_s = EXCLUDED.q2_time_s,
                    q3_time_s = EXCLUDED.q3_time_s
            """,
            rows,
        )
        conn.commit()
        log.debug("      Upserted %d qualifying results.", len(rows))


def _fetch_driver_standings(conn, year: int, only_round: Optional[int]) -> None:
    suffix = f"/{only_round}" if only_round else ""
    data = jolpica_get(f"{JOLPICA_BASE}/{year}{suffix}/driverStandings.json")
    if not data:
        return

    lists = (data.get("MRData", {})
                 .get("StandingsTable", {})
                 .get("StandingsLists", []))
    if not lists:
        return

    for sl in lists:
        round_number = int(sl.get("round", 0))
        rows_dict: dict = {}
        with conn.cursor() as cur:
            for entry in sl.get("DriverStandings", []):
                drv    = entry.get("Driver", {})
                code   = (drv.get("code") or drv.get("driverId", "UNK"))[:3].upper()
                name   = f'{drv.get("givenName", "")} {drv.get("familyName", "")}'.strip()
                nat    = drv.get("nationality")
                drv_id = upsert_driver(cur, code, name, nat, None)

                pos    = int(entry.get("position", 0))
                pts    = float(entry.get("points", 0))
                wins   = int(entry.get("wins", 0))
                rows_dict[(year, round_number, drv_id)] = (year, round_number, drv_id, pos, pts, wins)

            rows = list(rows_dict.values())
            if rows:
                execute_values(
                    cur,
                    """
                    INSERT INTO driver_standings
                        (year, round_number, driver_id, position, points, wins)
                    VALUES %s
                    ON CONFLICT (year, round_number, driver_id) DO UPDATE
                        SET position = EXCLUDED.position,
                            points   = EXCLUDED.points,
                            wins     = EXCLUDED.wins
                    """,
                    rows,
                )
                conn.commit()
                log.debug("      Upserted %d driver standing entries (round %d).",
                          len(rows), round_number)


def _fetch_constructor_standings(conn, year: int, only_round: Optional[int]) -> None:
    suffix = f"/{only_round}" if only_round else ""
    data = jolpica_get(f"{JOLPICA_BASE}/{year}{suffix}/constructorStandings.json")
    if not data:
        return

    lists = (data.get("MRData", {})
                 .get("StandingsTable", {})
                 .get("StandingsLists", []))
    if not lists:
        return

    for sl in lists:
        round_number = int(sl.get("round", 0))
        rows_dict: dict = {}
        with conn.cursor() as cur:
            for entry in sl.get("ConstructorStandings", []):
                ctor     = entry.get("Constructor", {})
                team     = ctor.get("name", "Unknown")
                const_id = upsert_constructor(cur, team)

                pos    = int(entry.get("position", 0))
                pts    = float(entry.get("points", 0))
                wins   = int(entry.get("wins", 0))
                rows_dict[(year, round_number, const_id)] = (year, round_number, const_id, pos, pts, wins)

            rows = list(rows_dict.values())
            if rows:
                execute_values(
                    cur,
                    """
                    INSERT INTO constructor_standings
                        (year, round_number, constructor_id, position, points, wins)
                    VALUES %s
                    ON CONFLICT (year, round_number, constructor_id) DO UPDATE
                        SET position = EXCLUDED.position,
                            points   = EXCLUDED.points,
                            wins     = EXCLUDED.wins
                    """,
                    rows,
                )
                conn.commit()
                log.debug("      Upserted %d constructor standing entries (round %d).",
                          len(rows), round_number)


# ===========================================================================
# SOURCE B — FastF1  (lap timing + telemetry, 2018+)
# ===========================================================================

def fetch_fastf1_season(conn, year: int, session_types: list,
                        include_telemetry: bool, only_round: Optional[int]) -> None:
    """Fetch detailed lap/telemetry data for one season via FastF1."""
    if year < FASTF1_MIN_YEAR:
        log.warning("  [FastF1] Skipping %d — FastF1 live timing starts at %d.",
                    year, FASTF1_MIN_YEAR)
        return

    RATE_LIMIT_WAIT = 75   # seconds to wait before retrying after a rate-limit hit
    MAX_RETRIES = 3

    log.info("  [FastF1] Season %d — fetching schedule …", year)
    schedule = None
    for attempt in range(MAX_RETRIES):
        try:
            schedule = fastf1.get_event_schedule(year, include_testing=False)
            break
        except RateLimitExceededError:
            if attempt < MAX_RETRIES - 1:
                log.warning(
                    "    Rate limit hit fetching schedule for %d — waiting %ds (retry %d/%d) …",
                    year, RATE_LIMIT_WAIT, attempt + 1, MAX_RETRIES - 1,
                )
                time.sleep(RATE_LIMIT_WAIT)
            else:
                log.warning("    Could not load FastF1 schedule for %d: rate limit exhausted.", year)
                return
        except Exception as exc:
            log.warning("    Could not load FastF1 schedule for %d: %s", year, exc)
            return

    if schedule is None:
        return

    for _, event in schedule.iterrows():
        round_number = int(event["RoundNumber"])
        if round_number == 0:
            continue
        if only_round is not None and round_number != only_round:
            continue

        for session_type in session_types:
            for attempt in range(MAX_RETRIES):
                try:
                    _process_fastf1_session(
                        conn, year, event, session_type, include_telemetry
                    )
                    break   # success
                except RateLimitExceededError:
                    conn.rollback()
                    if attempt < MAX_RETRIES - 1:
                        log.warning(
                            "    R%02d %s — rate limit hit, waiting %ds (retry %d/%d) …",
                            round_number, session_type,
                            RATE_LIMIT_WAIT, attempt + 1, MAX_RETRIES - 1,
                        )
                        time.sleep(RATE_LIMIT_WAIT)
                    else:
                        log.warning(
                            "    R%02d %s — skipped after %d rate-limit retries.",
                            round_number, session_type, MAX_RETRIES,
                        )
                except Exception as exc:
                    conn.rollback()
                    log.warning(
                        "    R%02d %s rolled back: %s",
                        round_number, session_type, exc,
                    )
                    break   # non-rate-limit error, don't retry
            time.sleep(1.0)   # polite pause between sessions


def _process_fastf1_session(conn, year: int, event,
                             session_type: str, include_telemetry: bool) -> None:
    round_number = int(event["RoundNumber"])
    circuit_id   = str(event.get("EventName", "unknown")).lower().replace(" ", "_")
    circuit_name = str(event.get("EventName", "Unknown Grand Prix"))

    log.info("    [FastF1] %d R%02d %s — %s …",
             year, round_number, session_type, circuit_name)

    try:
        session = fastf1.get_session(year, round_number, session_type)
        session.load(telemetry=include_telemetry, weather=True, messages=False)
        laps_df = session.laps          # raises DataNotLoadedError if session failed
    except RateLimitExceededError:
        raise   # let fetch_fastf1_season handle retry/wait
    except Exception as exc:
        log.warning("      Could not load session: %s", exc)
        return

    if laps_df is None or laps_df.empty:
        log.info("      No lap data — skipping.")
        return

    session_date = session.date.date() if session.date else None
    total_laps   = int(laps_df["LapNumber"].max())

    weather_json = None
    try:
        if session.weather_data is not None and not session.weather_data.empty:
            wd = session.weather_data.iloc[0]
            weather_json = json.dumps({
                "air_temp":   wd.get("AirTemp"),
                "track_temp": wd.get("TrackTemp"),
                "humidity":   wd.get("Humidity"),
                "rainfall":   bool(wd.get("Rainfall", False)),
            })
    except Exception:
        pass

    try:
      with conn.cursor() as cur:
        session_id = upsert_session(
            cur, year, round_number, circuit_id, circuit_name,
            session_type, session_date, total_laps, weather_json,
        )
        conn.commit()

        # ---- Drivers & constructors ----
        driver_id_map: dict[str, int] = {}
        results = getattr(session, "results", None)
        if results is not None and not results.empty:
            for drv_code, drv_info in results.iterrows():
                try:
                    team     = str(drv_info.get("TeamName", "Unknown"))
                    raw_name = drv_info.get("FullName")
                    name     = str(raw_name) if raw_name and str(raw_name) != drv_code else None
                    # FastF1 gives a 2-letter ISO country code, not a nationality
                    # string — don't overwrite the proper nationality from seed data.
                    const_id = upsert_constructor(cur, team)
                    drv_id   = upsert_driver(cur, drv_code, name, None, const_id)
                    driver_id_map[drv_code] = drv_id
                except Exception as e:
                    log.debug("      Driver upsert error (%s): %s", drv_code, e)

        for drv_code in laps_df["Driver"].unique():
            if drv_code not in driver_id_map:
                try:
                    const_id = upsert_constructor(cur, "Unknown")
                    # Pass None for name so upsert_driver won't overwrite a real
                    # full_name that was already set by the seed data or Jolpica.
                    drv_id   = upsert_driver(cur, drv_code, None, None, const_id)
                    driver_id_map[drv_code] = drv_id
                except Exception:
                    pass
        conn.commit()

        # ---- Laps (deduplicated by session+driver+lap_number) ----
        lap_dict: dict = {}
        for _, lap in laps_df.iterrows():
            drv_id = driver_id_map.get(lap["Driver"])
            if drv_id is None:
                continue
            lap_num = safe_int(lap["LapNumber"], default=0)
            if lap_num == 0:
                continue
            lap_dict[(session_id, drv_id, lap_num)] = (
                session_id, drv_id, lap_num,
                timedelta_to_s(lap.get("LapTime")),
                timedelta_to_s(lap.get("Sector1Time")),
                timedelta_to_s(lap.get("Sector2Time")),
                timedelta_to_s(lap.get("Sector3Time")),
                normalise_compound(lap.get("Compound")),
                safe_int(lap.get("TyreLife"), default=1) or 1,
                estimate_fuel(lap_num, total_laps),
                bool(lap.get("IsPersonalBest", False)),
                bool(lap.get("IsAccurate", True)),
            )
        lap_rows = list(lap_dict.values())

        lap_id_map = _bulk_upsert_laps(cur, lap_rows)
        conn.commit()
        log.info("      Upserted %d laps.", len(lap_rows))

        # ---- Pit stops (deduplicated by session+driver+lap_number) ----
        pit_dict: dict = {}
        try:
            for _, lap in laps_df[laps_df["PitInTime"].notna()].iterrows():
                drv_id = driver_id_map.get(lap["Driver"])
                if drv_id is None:
                    continue
                pit_in  = timedelta_to_s(lap.get("PitInTime"))
                pit_out = timedelta_to_s(lap.get("PitOutTime"))
                dur     = (pit_out - pit_in) if pit_in and pit_out else None
                prev    = laps_df[
                    (laps_df["Driver"] == lap["Driver"]) &
                    (laps_df["LapNumber"] == lap["LapNumber"] - 1)
                ]
                comp_in  = normalise_compound(prev["Compound"].values[0]) if len(prev) else None
                comp_out = normalise_compound(lap.get("Compound"))
                key = (session_id, drv_id, safe_int(lap["LapNumber"]))
                pit_dict[key] = (
                    session_id, drv_id, safe_int(lap["LapNumber"]),
                    pit_in, pit_out, dur, comp_in, comp_out,
                )
        except Exception as e:
            log.debug("      Pit stop extraction error: %s", e)
        pit_rows = list(pit_dict.values())

        _bulk_upsert_pit_stops(cur, pit_rows)
        conn.commit()
        if pit_rows:
            log.info("      Upserted %d pit stops.", len(pit_rows))

        # ---- Telemetry (opt-in) ----
        if include_telemetry:
            tel_rows = []

            # Access car_data once.  FastF1 raises DataNotLoadedError when the
            # CDN download failed silently — catch it so we can skip gracefully.
            try:
                _car_data = session.car_data   # dict: car_number_str -> CarData
                _pos_data = session.pos_data   # dict: car_number_str -> PosData
                _car_keys = set(_car_data.keys())
            except Exception as exc:
                _car_data = {}
                _pos_data = {}
                _car_keys = set()
                log.info("      Car telemetry not available for this session: %s", exc)

            if _car_keys:
                log.debug("      Car data streams: %s", sorted(_car_keys))

            for i in range(len(laps_df)):
                lap = laps_df.iloc[i]
                drv_id = driver_id_map.get(lap["Driver"])
                if drv_id is None:
                    continue
                lap_num = safe_int(lap["LapNumber"], default=0)
                if lap_num == 0:
                    continue
                lap_id = lap_id_map.get((drv_id, lap_num))
                if lap_id is None:
                    continue

                driver_num = str(lap.get("DriverNumber", "")).strip()
                if not driver_num or driver_num not in _car_keys:
                    continue  # no CDN stream for this driver

                lap_start = lap.get("LapStartTime")
                lap_time  = lap.get("LapTime")
                if lap_start is None or lap_time is None:
                    continue
                if pd.isna(lap_start) or pd.isna(lap_time):
                    continue

                try:
                    # Slice car_data directly — avoids get_telemetry()'s
                    # lap.session lookup (which fails with pandas 2.x _metadata
                    # propagation issues) and DataNotLoadedError on pos_data.
                    car_df = _car_data[driver_num]
                    lap_end = lap_start + lap_time
                    mask = (car_df["Time"] >= lap_start) & (car_df["Time"] < lap_end)
                    sliced = car_df.loc[mask].reset_index(drop=True)

                    if sliced.empty:
                        continue

                    # Compute cumulative distance from Speed (km/h → m/s)
                    dt_s = (
                        sliced["Time"].diff()
                        .dt.total_seconds()
                        .fillna(0)
                        .clip(lower=0)
                    )
                    distance_m = (sliced["Speed"] / 3.6 * dt_s).cumsum()

                    # Try to get X/Y from pos_data (best-effort, same time window)
                    x_arr = [None] * len(sliced)
                    y_arr = [None] * len(sliced)
                    try:
                        if driver_num in _pos_data:
                            pos_df  = _pos_data[driver_num]
                            pos_lap = pos_df.loc[
                                (pos_df["Time"] >= lap_start) & (pos_df["Time"] < lap_end)
                            ].reset_index(drop=True)
                            if not pos_lap.empty:
                                # Align by nearest index (pos has lower sample rate)
                                idx = pd.Index(pos_lap["Time"])
                                for j, t_val in enumerate(sliced["Time"]):
                                    ni = idx.get_indexer([t_val], method="nearest")[0]
                                    if ni >= 0:
                                        x_arr[j] = safe_float(pos_lap.iloc[ni].get("X"))
                                        y_arr[j] = safe_float(pos_lap.iloc[ni].get("Y"))
                    except Exception:
                        pass  # position merge is best-effort

                    for j, t in sliced.iterrows():
                        try:
                            time_ms = int((t["Time"] - lap_start).total_seconds() * 1000)
                        except Exception:
                            continue
                        tel_rows.append((
                            lap_id,
                            time_ms,
                            safe_float(distance_m.iloc[j]),
                            safe_float(t.get("Speed")),
                            safe_float(t.get("Throttle")),
                            bool(t.get("Brake", False)),
                            safe_int(t.get("nGear"), default=0),
                            safe_int(t.get("RPM"), default=0),
                            bool(t.get("DRS", 0)),
                            x_arr[j],
                            y_arr[j],
                        ))

                except Exception as e:
                    log.warning("      Telemetry lap error (driver %s lap %d): %s",
                                lap.get("Driver"), lap_num, e)

            _bulk_insert_telemetry(cur, tel_rows)
            conn.commit()
            log.info("      Inserted %d telemetry rows.", len(tel_rows))

    except Exception:
        conn.rollback()
        raise   # re-raise so fetch_fastf1_season's per-session handler catches it


# ---------------------------------------------------------------------------
# FastF1 bulk DB helpers
# ---------------------------------------------------------------------------

def _bulk_upsert_laps(cur, rows: list) -> dict:
    if not rows:
        return {}
    execute_values(
        cur,
        """
        INSERT INTO laps
            (session_id, driver_id, lap_number, lap_time_s,
             sector_1_s, sector_2_s, sector_3_s,
             tire_compound, tire_age_laps, fuel_load_kg,
             is_personal_best, is_valid)
        VALUES %s
        ON CONFLICT (session_id, driver_id, lap_number) DO UPDATE
            SET lap_time_s       = EXCLUDED.lap_time_s,
                sector_1_s       = EXCLUDED.sector_1_s,
                sector_2_s       = EXCLUDED.sector_2_s,
                sector_3_s       = EXCLUDED.sector_3_s,
                tire_compound    = EXCLUDED.tire_compound,
                tire_age_laps    = EXCLUDED.tire_age_laps,
                is_personal_best = EXCLUDED.is_personal_best,
                is_valid         = EXCLUDED.is_valid
        """,
        rows,
    )
    session_id = rows[0][0]
    cur.execute(
        "SELECT id, driver_id, lap_number FROM laps WHERE session_id = %s",
        (session_id,),
    )
    return {(r[1], r[2]): r[0] for r in cur.fetchall()}


def _bulk_upsert_pit_stops(cur, rows: list) -> None:
    if not rows:
        return
    execute_values(
        cur,
        """
        INSERT INTO pit_stops
            (session_id, driver_id, lap_number,
             pit_in_time_s, pit_out_time_s, stop_duration_s,
             compound_in, compound_out)
        VALUES %s
        ON CONFLICT DO NOTHING
        """,
        rows,
    )


def _bulk_insert_telemetry(cur, rows: list) -> None:
    if not rows:
        return
    execute_values(
        cur,
        """
        INSERT INTO telemetry
            (lap_id, time_ms, distance_m, speed_kmh, throttle_pct,
             brake, gear, rpm, drs, x_pos, y_pos)
        VALUES %s
        ON CONFLICT (lap_id, time_ms) DO NOTHING
        """,
        rows,
        page_size=5000,
    )


# ===========================================================================
# CLI
# ===========================================================================

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fetch F1 data: Jolpica (standings/quali 2000+) + FastF1 (laps/telemetry 2018+)."
    )
    parser.add_argument(
        "--source",
        choices=["both", "jolpica", "fastf1"],
        default="both",
        help="Which data source to run (default: both)",
    )
    parser.add_argument(
        "--start-year-standings", type=int,
        default=int(os.getenv("DATA_START_YEAR_STANDINGS", 2000)),
        help="First year for Jolpica standings/qualifying (default: 2000)",
    )
    parser.add_argument(
        "--start-year-telemetry", type=int,
        default=int(os.getenv("DATA_START_YEAR_TELEMETRY", 2018)),
        help="First year for FastF1 laps/telemetry (default: 2018, minimum: 2018)",
    )
    parser.add_argument(
        "--end-year", type=int,
        default=int(os.getenv("DATA_END_YEAR", 2025)),
        help="Last year to fetch for both sources (default: 2025)",
    )
    parser.add_argument(
        "--session", nargs="+", default=["R"],
        choices=["R", "Q", "FP1", "FP2", "FP3", "S"],
        help="FastF1 session types to fetch (default: R)",
    )
    parser.add_argument(
        "--telemetry", action="store_true",
        help="Include high-frequency telemetry via FastF1 (very large)",
    )
    parser.add_argument(
        "--round", type=int, default=None,
        help="Fetch a single round number only",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    conn = get_connection()

    # ---- Jolpica: standings + qualifying (2000–2025) ----
    if args.source in ("both", "jolpica"):
        log.info(
            "=== Jolpica: standings + qualifying %d–%d ===",
            args.start_year_standings, args.end_year,
        )
        for year in range(args.start_year_standings, args.end_year + 1):
            log.info("--- Season %d ---", year)
            try:
                fetch_jolpica_season(conn, year, args.round)
            except Exception as exc:
                conn.rollback()
                log.error("  Jolpica season %d failed: %s", year, exc)

    # ---- FastF1: laps + telemetry (2018–2025) ----
    if args.source in ("both", "fastf1"):
        start = max(args.start_year_telemetry, FASTF1_MIN_YEAR)
        log.info(
            "=== FastF1: laps + telemetry %d–%d ===",
            start, args.end_year,
        )
        for year in range(start, args.end_year + 1):
            log.info("--- Season %d ---", year)
            try:
                fetch_fastf1_season(
                    conn, year, args.session, args.telemetry, args.round
                )
            except Exception as exc:
                conn.rollback()
                log.error("  FastF1 season %d failed: %s", year, exc)

    conn.close()
    log.info("Done.")


if __name__ == "__main__":
    main()
