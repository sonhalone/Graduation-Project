import api from './api.js'

export const telemetryService = {
  async getTelemetry(params) {
    const { data } = await api.get('/telemetry', { params })
    return data
  },

  async compareTelemetry(params) {
    const { data } = await api.get('/telemetry/compare', { params })
    return data
  },
}
