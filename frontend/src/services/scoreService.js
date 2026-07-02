import api from './api'

export const scoreService = {
  async getDimensions() { const { data } = await api.get('/scores/dimensions'); return data },
  async getTalentScores(id) { const { data } = await api.get(`/scores/talents/${id}`); return data },
  async getRadarData(id) { const { data } = await api.get(`/scores/talents/${id}/radar`); return data },
  async updateTalentScores(id, scores) { const { data } = await api.post(`/scores/talents/${id}`, scores); return data },
  async getOverview() { const { data } = await api.get('/scores/overview'); return data },
}
