import { authService } from '@/services/authService'

const state = {
  user: null,
  token: null,
}

const getters = {
  isAuthenticated: (state) => !!state.token,
  currentUser: (state) => state.user,
  isAdmin: (state) => state.user?.role === 'admin',
}

const mutations = {
  SET_TOKEN(state, token) {
    state.token = token
    localStorage.setItem('access_token', token)
  },
  SET_USER(state, user) {
    state.user = user
  },
  CLEAR_AUTH(state) {
    state.token = null
    state.user = null
    localStorage.removeItem('access_token')
  },
}

const actions = {
  async login({ commit }, { username, password }) {
    const response = await authService.login(username, password)
    commit('SET_TOKEN', response.access_token)
    commit('SET_USER', response.user)
    return response
  },

  async fetchCurrentUser({ commit, getters }) {
    if (!getters.isAuthenticated) return
    try {
      const user = await authService.getMe()
      commit('SET_USER', user)
    } catch {
      commit('CLEAR_AUTH')
    }
  },

  async register({ commit }, userData) {
    return await authService.register(userData)
  },

  async updateProfile({ commit }, profileData) {
    const user = await authService.updateMe(profileData)
    commit('SET_USER', user)
    return user
  },

  logout({ commit }) {
    commit('CLEAR_AUTH')
  },

  initAuth({ commit }) {
    const token = localStorage.getItem('access_token')
    if (token) {
      commit('SET_TOKEN', token)
    }
  },
}

export default {
  namespaced: true,
  state,
  getters,
  mutations,
  actions,
}
