import api from './api'

export const chatService = {
  async sendMessage(message) {
    const { data } = await api.post('/chat/message', { message, attached_file_ids: [] })
    return data
  },
}
