import { TIRE_COMPOUNDS, DRIVER_CODES } from './constants.js'

export function validateLapTimeForm(values) {
  const errors = {}
  if (!values.driver_code) errors.driver_code = 'Driver is required'
  else if (!DRIVER_CODES.includes(values.driver_code)) errors.driver_code = 'Invalid driver code'
  if (!values.circuit_id) errors.circuit_id = 'Circuit is required'
  if (!values.tire_compound) errors.tire_compound = 'Tire compound is required'
  else if (!TIRE_COMPOUNDS.includes(values.tire_compound)) errors.tire_compound = 'Invalid compound'
  if (values.tire_age_laps == null || values.tire_age_laps < 0) errors.tire_age_laps = 'Tire age must be ≥ 0'
  if (values.fuel_load_kg == null || values.fuel_load_kg < 0 || values.fuel_load_kg > 110) errors.fuel_load_kg = 'Fuel must be 0–110 kg'
  if (values.track_temp_c == null || values.track_temp_c < -10 || values.track_temp_c > 70) errors.track_temp_c = 'Track temp must be -10 to 70°C'
  if (!values.lap_number || values.lap_number < 1) errors.lap_number = 'Lap number must be ≥ 1'
  if (!values.total_laps || values.total_laps < 1) errors.total_laps = 'Total laps must be ≥ 1'
  return errors
}

export function validateStrategyForm(values) {
  const errors = {}
  if (!values.driver_code) errors.driver_code = 'Driver is required'
  else if (!DRIVER_CODES.includes(values.driver_code)) errors.driver_code = 'Invalid driver code'
  if (!values.circuit_id) errors.circuit_id = 'Circuit is required'
  if (!values.year) errors.year = 'Season is required'
  if (!values.starting_compound || !TIRE_COMPOUNDS.includes(values.starting_compound)) errors.starting_compound = 'Invalid compound'
  if (!values.total_laps || values.total_laps < 1 || values.total_laps > 80) errors.total_laps = 'Total laps must be 1–80'
  if (values.fuel_load_kg == null || values.fuel_load_kg < 0 || values.fuel_load_kg > 110) errors.fuel_load_kg = 'Fuel must be 0–110 kg'
  return errors
}

export function isPositiveInteger(val) {
  return Number.isInteger(Number(val)) && Number(val) > 0
}

export function isInRange(val, min, max) {
  const n = Number(val)
  return !isNaN(n) && n >= min && n <= max
}
