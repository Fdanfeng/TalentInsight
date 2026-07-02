import api from './api'

export const fileService = {
  async upload(file, talentId = null, fileType = null) {
    const formData = new FormData()
    formData.append('file', file)
    if (talentId) formData.append('talent_id', talentId)
    if (fileType) formData.append('file_type', fileType)
    const { data } = await api.post('/files/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: null, // Caller can override
    })
    return data
  },
  async list(params = {}) {
    const { data } = await api.get('/files', { params })
    return data
  },
  async getTalentFiles(talentId) {
    const { data } = await api.get(`/files/talents/${talentId}`)
    return data
  },
  getDownloadUrl(fileId) {
    return `http://127.0.0.1:8001/api/v1/files/${fileId}/download`
  },
  async deleteFile(fileId) {
    await api.delete(`/files/${fileId}`)
  },
}
