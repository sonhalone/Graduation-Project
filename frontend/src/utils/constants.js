export const TIRE_COMPOUNDS = ['SOFT', 'MEDIUM', 'HARD', 'INTER', 'WET']

export const STRATEGY_TYPES = ['ONE_STOP', 'TWO_STOP', 'THREE_STOP']

export const RANKING_METRICS = [
  { value: 'RACE_PACE', label: 'Race Pace' },
  { value: 'QUALIFYING_PACE', label: 'Qualifying Pace' },
  { value: 'CONSISTENCY', label: 'Consistency' },
]

export const TELEMETRY_CHANNELS = ['speed', 'throttle', 'brake', 'gear', 'rpm']

export const DRIVER_CODES = [
  'VER', 'HAM', 'LEC', 'SAI', 'NOR', 'PIA', 'RUS', 'ALO',
  'STR', 'GAS', 'OCO', 'HUL', 'BOT', 'ZHO', 'TSU', 'LAW',
  'ALB', 'SAR', 'MAG', 'KVY',
]

export const CIRCUITS = [
  { id: 'bahrain', name: 'Bahrain International Circuit' },
  { id: 'jeddah', name: 'Jeddah Corniche Circuit' },
  { id: 'albert_park', name: 'Albert Park' },
  { id: 'suzuka', name: 'Suzuka Circuit' },
  { id: 'shanghai', name: 'Shanghai International Circuit' },
  { id: 'miami', name: 'Miami International Autodrome' },
  { id: 'imola', name: 'Autodromo Enzo e Dino Ferrari' },
  { id: 'monaco', name: 'Circuit de Monaco' },
  { id: 'montreal', name: 'Circuit Gilles Villeneuve' },
  { id: 'barcelona', name: 'Circuit de Barcelona-Catalunya' },
  { id: 'spielberg', name: 'Red Bull Ring' },
  { id: 'silverstone', name: 'Silverstone Circuit' },
  { id: 'hungaroring', name: 'Hungaroring' },
  { id: 'spa', name: 'Circuit de Spa-Francorchamps' },
  { id: 'zandvoort', name: 'Circuit Zandvoort' },
  { id: 'monza', name: 'Autodromo Nazionale Monza' },
  { id: 'baku', name: 'Baku City Circuit' },
  { id: 'singapore', name: 'Marina Bay Street Circuit' },
  { id: 'austin', name: 'Circuit of The Americas' },
  { id: 'mexico_city', name: 'Autodromo Hermanos Rodriguez' },
  { id: 'interlagos', name: 'Autodromo Jose Carlos Pace' },
  { id: 'las_vegas', name: 'Las Vegas Street Circuit' },
  { id: 'lusail', name: 'Lusail International Circuit' },
  { id: 'yas_marina', name: 'Yas Marina Circuit' },
]

export const SEASONS = [2021, 2022, 2023, 2024]

export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'
