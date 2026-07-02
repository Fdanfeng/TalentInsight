import api from './api'

export const notificationService = {
  async send(data) {
    const { data: result } = await api.post('/notifications', data)
    return result
  },
  async list(params = {}) {
    const { data } = await api.get('/notifications', { params })
    return data
  },
  async getUnreadCount() {
    const { data } = await api.get('/notifications/unread-count')
    return data
  },
  async markAsRead(id) {
    await api.put(`/notifications/${id}/read`)
  },
  async markAllRead() {
    await api.put('/notifications/read-all')
  },
  async getDetail(id) {
    const { data } = await api.get(`/notifications/${id}`)
    return data
  },
}
