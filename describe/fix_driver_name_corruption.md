## Step 1 — Root cause analysis: driver names showing as 3-letter codes

The `upsert_driver` function in `scripts/fetch_data.py` had a silent data-corruption bug.

When FastF1 encounters a driver in `laps_df` but not in `session.results`, it calls:
    `upsert_driver(cur, drv_code, None, None, const_id)`

Inside `upsert_driver`, `full_name=None` falls back to `insert_name = driver_code` (e.g. "VER").
The `ON CONFLICT DO UPDATE` then ran:
    `SET full_name = COALESCE(EXCLUDED.full_name, drivers.full_name)`

Because `EXCLUDED.full_name` = "VER" (not NULL), COALESCE returned "VER" — **overwriting** the proper full name
that Jolpica had already stored ("Max Verstappen").

## Step 2 — Fixed upsert_driver in scripts/fetch_data.py

Changed the ON CONFLICT clause from COALESCE to a CASE expression:

```sql
SET full_name = CASE
                   WHEN char_length(EXCLUDED.full_name) > 3 THEN EXCLUDED.full_name
                   ELSE drivers.full_name
               END
```

A real name ("Max Verstappen") has length > 3 → accepted.
A 3-letter code ("VER") has length ≤ 3 → existing name is preserved.

## Step 3 — Fixed constructor joins in ranking_service.py

Both RACE_PACE and QUALIFYING_PACE queries were joining constructors through `d.constructor_id`
(the driver's CURRENT team from the `drivers` row). This is wrong for historical queries — e.g.,
Hamilton in 2020 would show Ferrari (his 2025 team).

Fixed to join through the result row's own constructor:
- RACE_PACE:       `LEFT JOIN constructors c ON c.id = rr.constructor_id`
- QUALIFYING_PACE: `LEFT JOIN constructors c ON c.id = qr.constructor_id`

`race_results.constructor_id` and `qualifying_results.constructor_id` store the team for that
specific race/qualifying session, which is always correct regardless of the query season.

## Step 4 — How to repair existing corrupted data

Run the Jolpica re-fetch (fast — only JSON API calls, no large downloads):

    python scripts/fetch_data.py --source jolpica

This will upsert all driver full names from 2000–2025 from the Jolpica/Ergast API.
With the fixed `upsert_driver`, proper names will now overwrite the 3-letter codes in the DB.
