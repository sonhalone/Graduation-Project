import api from './api.js'

export const strategyService = {
  /**
   * Simulate a race strategy and return optimal pit windows
   * @param {Object} payload - StrategyRequest
   * @returns {Promise<Object>}
   */
  async simulate(payload) {
    const { data } = await api.post('/strategies/simulate', payload)
    return data
  },

  /**
   * Compare multiple strategies side-by-side
   * @param {Object} params - { session_id, driver_id, strategies }
   * @returns {Promise<Object>}
   */
  async compare(params) {
    const { data } = await api.get('/strategies/comparison', { params })
    return data
  },
}
