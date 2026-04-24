import api from './api.js'

export const recommendationService = {
  async getRecommendations(params) {
    const { data } = await api.get('/recommendations', { params })
    return data
  },
}
