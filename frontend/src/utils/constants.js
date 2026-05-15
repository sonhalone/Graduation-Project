export const TIRE_COMPOUNDS = ['SOFT', 'MEDIUM', 'HARD', 'INTER', 'WET']

export const STRATEGY_TYPES = ['ONE_STOP', 'TWO_STOP', 'THREE_STOP']

export const RANKING_METRICS = [
  { value: 'RACE_PACE', label: 'Race' },
  { value: 'QUALIFYING_PACE', label: 'Qualifying' },
]

export const TELEMETRY_CHANNELS = ['speed', 'throttle', 'brake', 'gear', 'rpm']

export const DRIVER_CODES = [
  'VER', 'HAM', 'LEC', 'SAI', 'NOR', 'PIA', 'RUS', 'ALO',
  'STR', 'GAS', 'OCO', 'HUL', 'BOT', 'ZHO', 'TSU', 'LAW',
  'ALB', 'SAR', 'MAG', 'KVY',
]

export const CIRCUITS = [
  { id: 'bahrain', name: 'Bahrain International Circuit', total_laps: 57 },
  { id: 'jeddah', name: 'Jeddah Corniche Circuit', total_laps: 50 },
  { id: 'albert_park', name: 'Albert Park', total_laps: 58 },
  { id: 'suzuka', name: 'Suzuka Circuit', total_laps: 53 },
  { id: 'shanghai', name: 'Shanghai International Circuit', total_laps: 56 },
  { id: 'miami', name: 'Miami International Autodrome', total_laps: 57 },
  { id: 'imola', name: 'Autodromo Enzo e Dino Ferrari', total_laps: 63 },
  { id: 'monaco', name: 'Circuit de Monaco', total_laps: 78 },
  { id: 'montreal', name: 'Circuit Gilles Villeneuve', total_laps: 70 },
  { id: 'barcelona', name: 'Circuit de Barcelona-Catalunya', total_laps: 66 },
  { id: 'spielberg', name: 'Red Bull Ring', total_laps: 71 },
  { id: 'silverstone', name: 'Silverstone Circuit', total_laps: 52 },
  { id: 'hungaroring', name: 'Hungaroring', total_laps: 70 },
  { id: 'spa', name: 'Circuit de Spa-Francorchamps', total_laps: 44 },
  { id: 'zandvoort', name: 'Circuit Zandvoort', total_laps: 72 },
  { id: 'monza', name: 'Autodromo Nazionale Monza', total_laps: 53 },
  { id: 'baku', name: 'Baku City Circuit', total_laps: 51 },
  { id: 'singapore', name: 'Marina Bay Street Circuit', total_laps: 62 },
  { id: 'austin', name: 'Circuit of The Americas', total_laps: 56 },
  { id: 'mexico_city', name: 'Autodromo Hermanos Rodriguez', total_laps: 71 },
  { id: 'interlagos', name: 'Autodromo Jose Carlos Pace', total_laps: 71 },
  { id: 'las_vegas', name: 'Las Vegas Street Circuit', total_laps: 50 },
  { id: 'lusail', name: 'Lusail International Circuit', total_laps: 57 },
  { id: 'yas_marina', name: 'Yas Marina Circuit', total_laps: 58 },
]

export const SEASONS = Array.from({ length: 26 }, (_, i) => 2025 - i) // 2025 → 2000

export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'
