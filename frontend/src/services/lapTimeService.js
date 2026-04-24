import api from './api.js'

export const lapTimeService = {
  /**
   * Predict lap time given race parameters
   * @param {Object} payload - LapTimeRequest
   * @returns {Promise<Object>} predicted_lap_time_s, confidence_interval, comparable_laps
   */
  async predict(payload) {
    const { data } = await api.post('/lap-times', payload)
    return data
  },

  /**
   * Retrieve historical lap times for a driver in a session
   * @param {Object} params - { driver_id, session_id, tire_compound? }
   * @returns {Promise<Object>}
   */
  async getHistory(params) {
    const { data } = await api.get('/lap-times/history', { params })
    return data
  },
}
