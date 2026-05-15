## Root cause
`laps_df.iterrows()` returns plain `pd.Series` objects, NOT FastF1 `Lap` objects.
FastF1's `Lap` subclass (which provides `get_telemetry()`) is only preserved when
accessing rows via `laps_df.iloc[i]` because FastF1 sets `_constructor_sliced = Lap`
on its `Laps` DataFrame subclass — a property that `iloc` respects but `iterrows`
bypasses through internal pandas mechanics.

Every call to `lap.get_telemetry()` raised `AttributeError: 'Series' object has no
attribute 'get_telemetry'`, which was caught and logged at `DEBUG` level (invisible
at the default `INFO` log level), leaving `tel_rows` always empty.

## Fix 1 — scripts/fetch_data.py (iterrows → iloc)
- Changed telemetry loop from `for _, lap in laps_df.iterrows()` to
  `for i in range(len(laps_df)): lap = laps_df.iloc[i]`
- This returns proper FastF1 `Lap` objects with `get_telemetry()` available
- Upgraded the exception log from `log.debug` to `log.warning` so any future
  per-lap errors are visible in normal output instead of being silently dropped

## Root cause 2 — KeyError: '<car_number>' for all drivers
After the iloc fix, `get_telemetry()` still raised `KeyError: '8'` (or whatever
the driver's car number is) for every lap.

`get_telemetry()` internally calls `self.session.car_data[self['DriverNumber']]`.
In pandas 2.x, `Laps.iloc[i]` for a scalar integer returns a `Lap` Series but
does NOT propagate `_metadata` attributes (such as `.session`) from the parent
`Laps` DataFrame to the resulting row.  So `lap.session` was `None` / unset,
causing a `KeyError` or `AttributeError` inside FastF1.

A secondary cause: pre-2019 sessions (and some later ones) genuinely have no
per-car telemetry stream on the CDN; those also produce a `KeyError` but it is
expected and not an error condition.

## Fix 2 — scripts/fetch_data.py (explicit session re-attach + KeyError handling)
- Added `lap.session = session` immediately before `lap.get_telemetry()` to
  explicitly re-attach the parent session object regardless of pandas metadata
  propagation behaviour
- Added a separate `except KeyError` clause that logs at `DEBUG` level — these
  are expected for drivers with no CDN car-data stream and should not flood logs
- Kept the general `except Exception` clause at `WARNING` level for genuinely
  unexpected failures

## Root cause 3 — DataNotLoadedError + get_telemetry() internal pos_data failure
FastF1 3.8.x `session.car_data` is a property that raises `DataNotLoadedError`
when the CDN download failed silently during `session.load(telemetry=True)`.
Even when `car_data` IS populated, `get_telemetry()` also accesses `pos_data`
internally (via `merge_channels`), which can separately fail.

Also, in pandas 2.x, even with `lap.session = session`, the session attribute
may not survive certain pandas internal copy paths inside `get_telemetry()`.

## Fix 3 — scripts/fetch_data.py (bypass get_telemetry, slice car_data directly)
Complete rewrite of the telemetry block:
- Access `session.car_data` and `session.pos_data` ONCE before the lap loop,
  catching `DataNotLoadedError` and any other exception at INFO level
- Build a set of available car number keys so each lap can be checked upfront
  (avoids KeyError entirely — no longer relies on get_telemetry internal dict lookup)
- Slice `car_data[driver_num]` directly using `LapStartTime` + `LapTime` time
  window filter — this does NOT require `lap.session` to be set
- Compute cumulative distance from Speed (km/h → m/s * dt) via pandas cumsum
- Best-effort X/Y from `pos_data` using nearest-index time alignment
- Falls back gracefully when car data or position data is unavailable for a
  specific driver or session (expected for pre-2019 partial CDN coverage)
