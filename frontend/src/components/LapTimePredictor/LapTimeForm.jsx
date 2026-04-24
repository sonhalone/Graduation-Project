import { useState } from 'react'
import Button from '../Common/Button.jsx'
import { TIRE_COMPOUNDS, DRIVER_CODES, CIRCUITS } from '../../utils/constants.js'
import { validateLapTimeForm } from '../../utils/validators.js'

const DEFAULTS = {
  driver_code: 'VER',
  circuit_id: 'monza',
  tire_compound: 'SOFT',
  tire_age_laps: 5,
  fuel_load_kg: 80,
  track_temp_c: 42,
  air_temp_c: 28,
  lap_number: 12,
  total_laps: 53,
}

export default function LapTimeForm({ onSubmit, loading }) {
  const [values, setValues] = useState(DEFAULTS)
  const [errors, setErrors] = useState({})

  const set = (key) => (e) => setValues((v) => ({ ...v, [key]: e.target.value }))

  const handleSubmit = (e) => {
    e.preventDefault()
    const errs = validateLapTimeForm(values)
    if (Object.keys(errs).length) { setErrors(errs); return }
    setErrors({})
    onSubmit({
      driver_code: values.driver_code,
      circuit_id: values.circuit_id,
      tire_compound: values.tire_compound,
      tire_age_laps: Number(values.tire_age_laps),
      fuel_load_kg: Number(values.fuel_load_kg),
      track_temp_c: Number(values.track_temp_c),
      air_temp_c: Number(values.air_temp_c),
      lap_number: Number(values.lap_number),
      total_laps: Number(values.total_laps),
    })
  }

  return (
    <form onSubmit={handleSubmit}>
      <div className="form-row">
        <div className="form-group">
          <label>Driver</label>
          <select value={values.driver_code} onChange={set('driver_code')}>
            {DRIVER_CODES.map((d) => <option key={d} value={d}>{d}</option>)}
          </select>
          {errors.driver_code && <span style={{ color: 'var(--color-error)', fontSize: 12 }}>{errors.driver_code}</span>}
        </div>

        <div className="form-group">
          <label>Circuit</label>
          <select value={values.circuit_id} onChange={set('circuit_id')}>
            {CIRCUITS.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
        </div>

        <div className="form-group">
          <label>Tire Compound</label>
          <select value={values.tire_compound} onChange={set('tire_compound')}>
            {TIRE_COMPOUNDS.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>

        <div className="form-group">
          <label>Tire Age (laps)</label>
          <input type="number" min="0" max="60" value={values.tire_age_laps} onChange={set('tire_age_laps')} />
          {errors.tire_age_laps && <span style={{ color: 'var(--color-error)', fontSize: 12 }}>{errors.tire_age_laps}</span>}
        </div>

        <div className="form-group">
          <label>Fuel Load (kg)</label>
          <input type="number" min="0" max="110" step="0.1" value={values.fuel_load_kg} onChange={set('fuel_load_kg')} />
        </div>

        <div className="form-group">
          <label>Track Temp (°C)</label>
          <input type="number" min="-10" max="70" step="0.1" value={values.track_temp_c} onChange={set('track_temp_c')} />
        </div>

        <div className="form-group">
          <label>Air Temp (°C)</label>
          <input type="number" min="-10" max="50" step="0.1" value={values.air_temp_c} onChange={set('air_temp_c')} />
        </div>

        <div className="form-group">
          <label>Lap Number</label>
          <input type="number" min="1" max="80" value={values.lap_number} onChange={set('lap_number')} />
        </div>

        <div className="form-group">
          <label>Total Laps</label>
          <input type="number" min="1" max="80" value={values.total_laps} onChange={set('total_laps')} />
        </div>
      </div>

      <Button type="submit" loading={loading}>Predict Lap Time</Button>
    </form>
  )
}
