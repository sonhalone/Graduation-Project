import api from './api.js'

export const rankingService = {
  async getDriverRankings(params) {
    const { data } = await api.get('/rankings/drivers', { params })
    return data
  },

  async getConstructorRankings(params) {
    const { data } = await api.get('/rankings/constructors', { params })
    return data
  },

  async getDriverStats(driverId) {
    const { data } = await api.get(`/rankings/drivers/${driverId}/stats`)
    return data
  },
}
