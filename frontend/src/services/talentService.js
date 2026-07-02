import api from './api'

export const talentService = {
  // Talent CRUD
  async listTalents(params = {}) {
    const { data } = await api.get('/talents', { params })
    return data
  },

  async getTalent(id) {
    const { data } = await api.get(`/talents/${id}`)
    return data
  },

  async createTalent(talentData) {
    const { data } = await api.post('/talents', talentData)
    return data
  },

  async updateTalent(id, talentData) {
    const { data } = await api.put(`/talents/${id}`, talentData)
    return data
  },

  async deleteTalent(id) {
    await api.delete(`/talents/${id}`)
  },

  // Education
  async addEducation(talentId, data) {
    const { data: result } = await api.post(`/talents/${talentId}/educations`, data)
    return result
  },

  async updateEducation(talentId, educationId, data) {
    const { data: result } = await api.put(`/talents/${talentId}/educations/${educationId}`, data)
    return result
  },

  async deleteEducation(talentId, educationId) {
    await api.delete(`/talents/${talentId}/educations/${educationId}`)
  },

  // Work Experience
  async addWorkExperience(talentId, data) {
    const { data: result } = await api.post(`/talents/${talentId}/work-experiences`, data)
    return result
  },

  async updateWorkExperience(talentId, workId, data) {
    const { data: result } = await api.put(`/talents/${talentId}/work-experiences/${workId}`, data)
    return result
  },

  async deleteWorkExperience(talentId, workId) {
    await api.delete(`/talents/${talentId}/work-experiences/${workId}`)
  },

  // Project Experience
  async addProjectExperience(talentId, data) {
    const { data: result } = await api.post(`/talents/${talentId}/project-experiences`, data)
    return result
  },

  async updateProjectExperience(talentId, projectId, data) {
    const { data: result } = await api.put(`/talents/${talentId}/project-experiences/${projectId}`, data)
    return result
  },

  async deleteProjectExperience(talentId, projectId) {
    await api.delete(`/talents/${talentId}/project-experiences/${projectId}`)
  },
}
