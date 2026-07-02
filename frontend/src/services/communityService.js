import api from './api'

export const communityService = {
  async list() { const { data } = await api.get('/communities'); return data },
  async get(id) { const { data } = await api.get(`/communities/${id}`); return data },
  async create(form) { const { data } = await api.post('/communities', form); return data },
  async update(id, form) { const { data } = await api.put(`/communities/${id}`, form); return data },
  async delete(id) { await api.delete(`/communities/${id}`) },
  async listMembers(id) { const { data } = await api.get(`/communities/${id}/members`); return data },
  async addMembers(id, talentIds) { const { data } = await api.post(`/communities/${id}/members`, { talent_ids: talentIds }); return data },
  async removeMember(id, talentId) { await api.delete(`/communities/${id}/members/${talentId}`) },
  async matchTalents(id) { const { data } = await api.post(`/communities/${id}/match`); return data },
}
