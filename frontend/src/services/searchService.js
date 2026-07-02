import api from './api'

export const searchService = {
  async naturalSearch(query) { const { data } = await api.post('/search/natural', { query }); return data },
  async compare(aId, bId) { const { data } = await api.post('/search/compare', { talent_a_id: aId, talent_b_id: bId }); return data },
  async similar(talentId) { const { data } = await api.post(`/search/similar/${talentId}`); return data },
}
