const state = {
  messages: [],
  isProcessing: false,
}

const getters = {
  chatMessages: (state) => state.messages,
  isProcessing: (state) => state.isProcessing,
}

const mutations = {
  ADD_MESSAGE(state, message) {
    state.messages.push(message)
  },
  SET_PROCESSING(state, value) {
    state.isProcessing = value
  },
  CLEAR_MESSAGES(state) {
    state.messages = []
  },
}

const actions = {
  sendMessage({ commit }, { type, content }) {
    const message = {
      id: Date.now().toString(),
      type, // 'user' | 'ai'
      content,
      timestamp: new Date().toISOString(),
    }
    commit('ADD_MESSAGE', message)
  },

  setProcessing({ commit }, value) {
    commit('SET_PROCESSING', value)
  },

  clearMessages({ commit }) {
    commit('CLEAR_MESSAGES')
  },
}

export default {
  namespaced: true,
  state,
  getters,
  mutations,
  actions,
}
