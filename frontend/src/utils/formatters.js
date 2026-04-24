/**
 * Format lap time in seconds to MM:SS.mmm display string
 * @param {number} seconds
 * @returns {string}
 */
export function formatLapTime(seconds) {
  if (seconds == null || isNaN(seconds)) return '--:--'
  const mins = Math.floor(seconds / 60)
  const secs = (seconds % 60).toFixed(3).padStart(6, '0')
  return `${mins}:${secs}`
}

/**
 * Format a race time (large seconds value) to H:MM:SS
 * @param {number} seconds
 * @returns {string}
 */
export function formatRaceTime(seconds) {
  if (seconds == null || isNaN(seconds)) return '--'
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  const s = Math.floor(seconds % 60)
  return `${h}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
}

/**
 * Format a delta (signed seconds) for display, e.g. "+0.423"
 * @param {number} delta
 * @returns {string}
 */
export function formatDelta(delta) {
  if (delta == null || isNaN(delta)) return '--'
  const sign = delta >= 0 ? '+' : '-'
  return `${sign}${Math.abs(delta).toFixed(3)}`
}

/**
 * Format a confidence value (0–1) as a percentage string
 * @param {number} confidence
 * @returns {string}
 */
export function formatConfidence(confidence) {
  if (confidence == null || isNaN(confidence)) return '--'
  return `${Math.round(confidence * 100)}%`
}

/**
 * Format a number with fixed decimal places
 * @param {number} value
 * @param {number} decimals
 * @returns {string}
 */
export function formatNumber(value, decimals = 2) {
  if (value == null || isNaN(value)) return '--'
  return Number(value).toFixed(decimals)
}

/**
 * Format fuel load in kg
 * @param {number} kg
 * @returns {string}
 */
export function formatFuel(kg) {
  if (kg == null) return '--'
  return `${formatNumber(kg, 1)} kg`
}

/**
 * Format temperature in Celsius
 * @param {number} temp
 * @returns {string}
 */
export function formatTemp(temp) {
  if (temp == null) return '--'
  return `${formatNumber(temp, 1)}°C`
}

/**
 * Format a tire compound label with proper casing
 * @param {string} compound
 * @returns {string}
 */
export function formatCompound(compound) {
  if (!compound) return '--'
  return compound.charAt(0) + compound.slice(1).toLowerCase()
}
