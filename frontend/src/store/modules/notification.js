import { notificationService } from '@/services/notificationService'

const state = {
  notifications: [],
  total: 0,
  unreadCount: 0,
  loading: false,
  polling: null,
}

const getters = {
  notifications: (s) => s.notifications,
  total: (s) => s.total,
  unreadCount: (s) => s.unreadCount,
  isLoading: (s) => s.loading,
}

const mutations = {
  SET_NOTIFICATIONS(state, { items, total }) {
    state.notifications = items
    state.total = total
  },
  SET_UNREAD_COUNT(state, count) { state.unreadCount = count },
  SET_LOADING(state, val) { state.loading = val },
  SET_POLLING(state, interval) {
    if (state.polling) clearInterval(state.polling)
    state.polling = interval
  },
  MARK_READ(state, id) {
    const n = state.notifications.find(n => n.id === id)
    if (n) {
      n.is_read = true
      state.unreadCount = Math.max(0, state.unreadCount - 1)
    }
  },
  MARK_ALL_READ(state) {
    state.notifications.forEach(n => { n.is_read = true })
    state.unreadCount = 0
  },
}

const actions = {
  async fetchNotifications({ commit }, params = {}) {
    commit('SET_LOADING', true)
    try {
      const data = await notificationService.list(params)
      commit('SET_NOTIFICATIONS', data)
    } finally { commit('SET_LOADING', false) }
  },

  async fetchUnreadCount({ commit }) {
    try {
      const { unread_count } = await notificationService.getUnreadCount()
      commit('SET_UNREAD_COUNT', unread_count)
    } catch {}
  },

  async sendNotification({ commit }, data) {
    return await notificationService.send(data)
  },

  async markAsRead({ commit }, id) {
    await notificationService.markAsRead(id)
    commit('MARK_READ', id)
  },

  async markAllRead({ commit }) {
    await notificationService.markAllRead()
    commit('MARK_ALL_READ')
  },

  startPolling({ commit, dispatch }) {
    dispatch('fetchUnreadCount')
    const interval = setInterval(() => {
      dispatch('fetchUnreadCount')
    }, 60000)
    commit('SET_POLLING', interval)
  },

  stopPolling({ commit }) {
    commit('SET_POLLING', null)
  },
}

export default { namespaced: true, state, getters, mutations, actions }
