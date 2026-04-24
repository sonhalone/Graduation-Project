/**
 * Debounce a function call
 */
export function debounce(fn, delay) {
  let timer
  return (...args) => {
    clearTimeout(timer)
    timer = setTimeout(() => fn(...args), delay)
  }
}

/**
 * Clamp a value between min and max
 */
export function clamp(value, min, max) {
  return Math.min(Math.max(value, min), max)
}

/**
 * Deep clone a plain object/array (JSON-safe only)
 */
export function deepClone(obj) {
  return JSON.parse(JSON.stringify(obj))
}

/**
 * Build a query string from a plain object
 */
export function toQueryString(params) {
  return Object.entries(params)
    .filter(([, v]) => v != null && v !== '')
    .map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(v)}`)
    .join('&')
}

/**
 * Return tire compound color variable name
 */
export function tireColor(compound) {
  const map = {
    SOFT: 'var(--tire-soft)',
    MEDIUM: 'var(--tire-medium)',
    HARD: 'var(--tire-hard)',
    INTER: 'var(--tire-inter)',
    WET: 'var(--tire-wet)',
  }
  return map[compound] ?? 'var(--color-text-muted)'
}

/**
 * Sort an array of objects by a given key (ascending)
 */
export function sortBy(arr, key) {
  return [...arr].sort((a, b) => (a[key] > b[key] ? 1 : -1))
}
