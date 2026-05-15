## Step 1 — Added total_laps to CIRCUITS constant
- Modified `frontend/src/utils/constants.js`
- Added `total_laps` field to every circuit entry with the real race-distance lap count (e.g., Monaco 78, Monza 53, Spa 44)
- Why: The form needed a data source for total laps per circuit so user input is no longer required

## Step 2 — Removed Total Laps input from LapTimeForm
- Modified `frontend/src/components/LapTimePredictor/LapTimeForm.jsx`
- Removed `total_laps` from `DEFAULTS` and the JSX form field
- On submit, `total_laps` is now derived automatically from `CIRCUITS.find(c => c.id === values.circuit_id).total_laps`
- Why: Total laps is a fixed property of a circuit, not something the user should configure manually

## Step 3 — Removed total_laps validation from validateLapTimeForm
- Modified `frontend/src/utils/validators.js`
- Removed the `total_laps` check from `validateLapTimeForm` (the strategy validator is unchanged as it still uses a user-supplied value)
- Why: The field no longer exists in the form so validating it would always produce false errors
