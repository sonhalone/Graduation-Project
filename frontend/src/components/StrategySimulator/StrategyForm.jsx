import { useState } from 'react'
import Button from '../Common/Button.jsx'
import { TIRE_COMPOUNDS, DRIVER_CODES, CIRCUITS, SEASONS } from '../../utils/constants.js'
import { validateStrategyForm } from '../../utils/validators.js'

const DEFAULTS = {
  driver_code: 'LEC',
  circuit_id: 'monza',
  year: 2024,
  total_laps: 53,
  starting_compound: 'MEDIUM',
  fuel_load_kg: 110,
  track_temp_c: 35,
  air_temp_c: 26,
}

export default function StrategyForm({ onSubmit, loading }) {
  const [values, setValues] = useState(DEFAULTS)
  const [errors, setErrors] = useState({})

  const set = (key) => (e) => setValues((v) => ({ ...v, [key]: e.target.value }))

  const handleSubmit = (e) => {
    e.preventDefault()
    const errs = validateStrategyForm(values)
    if (Object.keys(errs).length) { setErrors(errs); return }
    setErrors({})
    onSubmit({
      driver_code: values.driver_code,
      circuit_id: values.circuit_id,
      year: Number(values.year),
      total_laps: Number(values.total_laps),
      starting_compound: values.starting_compound,
      fuel_load_kg: Number(values.fuel_load_kg),
      track_temp_c: Number(values.track_temp_c),
      air_temp_c: Number(values.air_temp_c),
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
          {errors.circuit_id && <span style={{ color: 'var(--color-error)', fontSize: 12 }}>{errors.circuit_id}</span>}
        </div>

        <div className="form-group">
          <label>Season</label>
          <select value={values.year} onChange={set('year')}>
            {SEASONS.map((y) => <option key={y} value={y}>{y}</option>)}
          </select>
        </div>

        <div className="form-group">
          <label>Starting Compound</label>
          <select value={values.starting_compound} onChange={set('starting_compound')}>
            {TIRE_COMPOUNDS.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>

        <div className="form-group">
          <label>Total Laps</label>
          <input type="number" min="1" max="80" value={values.total_laps} onChange={set('total_laps')} />
          {errors.total_laps && <span style={{ color: 'var(--color-error)', fontSize: 12 }}>{errors.total_laps}</span>}
        </div>

        <div className="form-group">
          <label>Fuel Load (kg)</label>
          <input type="number" min="0" max="110" step="0.5" value={values.fuel_load_kg} onChange={set('fuel_load_kg')} />
          {errors.fuel_load_kg && <span style={{ color: 'var(--color-error)', fontSize: 12 }}>{errors.fuel_load_kg}</span>}
        </div>

        <div className="form-group">
          <label>Track Temp (°C)</label>
          <input type="number" min="-10" max="70" step="0.5" value={values.track_temp_c} onChange={set('track_temp_c')} />
        </div>

        <div className="form-group">
          <label>Air Temp (°C)</label>
          <input type="number" min="-10" max="50" step="0.5" value={values.air_temp_c} onChange={set('air_temp_c')} />
        </div>
      </div>

      <Button type="submit" loading={loading}>Simulate Strategy</Button>
    </form>
  )
}
