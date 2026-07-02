import { talentService } from '@/services/talentService'

const state = {
  talents: [],
  total: 0,
  currentTalent: null,
  loading: false,
}

const getters = {
  talentList: (state) => state.talents,
  totalTalents: (state) => state.total,
  currentTalent: (state) => state.currentTalent,
  isLoading: (state) => state.loading,
}

const mutations = {
  SET_TALENTS(state, { items, total }) {
    state.talents = items
    state.total = total
  },
  SET_CURRENT_TALENT(state, talent) {
    state.currentTalent = talent
  },
  SET_LOADING(state, loading) {
    state.loading = loading
  },
  ADD_TALENT(state, talent) {
    state.talents.unshift(talent)
    state.total++
  },
  UPDATE_TALENT(state, talent) {
    const idx = state.talents.findIndex(t => t.id === talent.id)
    if (idx !== -1) {
      state.talents.splice(idx, 1, talent)
    }
    if (state.currentTalent?.id === talent.id) {
      state.currentTalent = talent
    }
  },
  REMOVE_TALENT(state, id) {
    state.talents = state.talents.filter(t => t.id !== id)
    state.total--
    if (state.currentTalent?.id === id) {
      state.currentTalent = null
    }
  },
}

const actions = {
  async fetchTalents({ commit }, params = {}) {
    commit('SET_LOADING', true)
    try {
      const data = await talentService.listTalents(params)
      commit('SET_TALENTS', data)
    } finally {
      commit('SET_LOADING', false)
    }
  },

  async fetchTalentDetail({ commit }, id) {
    commit('SET_LOADING', true)
    try {
      const talent = await talentService.getTalent(id)
      commit('SET_CURRENT_TALENT', talent)
      return talent
    } finally {
      commit('SET_LOADING', false)
    }
  },

  async createTalent({ commit }, data) {
    const talent = await talentService.createTalent(data)
    commit('ADD_TALENT', talent)
    return talent
  },

  async updateTalent({ commit }, { id, data }) {
    const talent = await talentService.updateTalent(id, data)
    commit('UPDATE_TALENT', talent)
    return talent
  },

  async deleteTalent({ commit }, id) {
    await talentService.deleteTalent(id)
    commit('REMOVE_TALENT', id)
  },

  async addEducation({ commit }, { talentId, data }) {
    return await talentService.addEducation(talentId, data)
  },

  async updateEducation({ commit }, { talentId, educationId, data }) {
    return await talentService.updateEducation(talentId, educationId, data)
  },

  async deleteEducation({ commit }, { talentId, educationId }) {
    return await talentService.deleteEducation(talentId, educationId)
  },

  async addWorkExperience({ commit }, { talentId, data }) {
    return await talentService.addWorkExperience(talentId, data)
  },

  async updateWorkExperience({ commit }, { talentId, workId, data }) {
    return await talentService.updateWorkExperience(talentId, workId, data)
  },

  async deleteWorkExperience({ commit }, { talentId, workId }) {
    return await talentService.deleteWorkExperience(talentId, workId)
  },

  async addProjectExperience({ commit }, { talentId, data }) {
    return await talentService.addProjectExperience(talentId, data)
  },

  async updateProjectExperience({ commit }, { talentId, projectId, data }) {
    return await talentService.updateProjectExperience(talentId, projectId, data)
  },

  async deleteProjectExperience({ commit }, { talentId, projectId }) {
    return await talentService.deleteProjectExperience(talentId, projectId)
  },
}

export default {
  namespaced: true,
  state,
  getters,
  mutations,
  actions,
}
