import api from './api'

export const tagService = {
  // Dimensions
  async listDimensions() {
    const { data } = await api.get('/tags/dimensions')
    return data
  },
  async getDimension(id) {
    const { data } = await api.get(`/tags/dimensions/${id}`)
    return data
  },
  async createDimension(data) {
    const { data: result } = await api.post('/tags/dimensions', data)
    return result
  },
  async updateDimension(id, data) {
    const { data: result } = await api.put(`/tags/dimensions/${id}`, data)
    return result
  },
  async deleteDimension(id) {
    await api.delete(`/tags/dimensions/${id}`)
  },

  // Tags
  async listTags(dimensionId) {
    const { data } = await api.get(`/tags/dimensions/${dimensionId}/tags`)
    return data
  },
  async createTag(dimensionId, data) {
    const { data: result } = await api.post(`/tags/dimensions/${dimensionId}/tags`, data)
    return result
  },
  async updateTag(tagId, data) {
    const { data: result } = await api.put(`/tags/${tagId}`, data)
    return result
  },
  async deleteTag(tagId) {
    await api.delete(`/tags/${tagId}`)
  },

  // Talent Tags
  async getTalentTags(talentId) {
    const { data } = await api.get(`/tags/talents/${talentId}`)
    return data
  },
  async assignTalentTags(talentId, tagIds) {
    const { data } = await api.post(`/tags/talents/${talentId}`, { tag_ids: tagIds })
    return data
  },
  async removeTalentTag(talentId, tagId) {
    await api.delete(`/tags/talents/${talentId}/tags/${tagId}`)
  },

  // Stats
  async getStats() {
    const { data } = await api.get('/tags/stats')
    return data
  },
}
