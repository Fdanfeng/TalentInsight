import { tagService } from '@/services/tagService'

const state = {
  dimensions: [],
  currentDimension: null,
  currentTags: [],
  talentTags: [],
  stats: null,
  loading: false,
}

const getters = {
  dimensions: (s) => s.dimensions,
  currentDimension: (s) => s.currentDimension,
  currentTags: (s) => s.currentTags,
  talentTags: (s) => s.talentTags,
  stats: (s) => s.stats,
  isLoading: (s) => s.loading,
}

const mutations = {
  SET_DIMENSIONS(state, dims) { state.dimensions = dims },
  SET_CURRENT_DIMENSION(state, dim) { state.currentDimension = dim },
  SET_CURRENT_TAGS(state, tags) { state.currentTags = tags },
  SET_TALENT_TAGS(state, tags) { state.talentTags = tags },
  SET_STATS(state, stats) { state.stats = stats },
  SET_LOADING(state, val) { state.loading = val },
  ADD_DIMENSION(state, dim) { state.dimensions.push(dim) },
  UPDATE_DIMENSION(state, dim) {
    const i = state.dimensions.findIndex(d => d.id === dim.id)
    if (i !== -1) state.dimensions.splice(i, 1, dim)
  },
  REMOVE_DIMENSION(state, id) {
    state.dimensions = state.dimensions.filter(d => d.id !== id)
  },
  ADD_TAG(state, tag) { state.currentTags.push(tag) },
  UPDATE_TAG(state, tag) {
    const i = state.currentTags.findIndex(t => t.id === tag.id)
    if (i !== -1) state.currentTags.splice(i, 1, tag)
  },
  REMOVE_TAG(state, id) {
    state.currentTags = state.currentTags.filter(t => t.id !== id)
  },
}

const actions = {
  async fetchDimensions({ commit }) {
    commit('SET_LOADING', true)
    try {
      const dims = await tagService.listDimensions()
      commit('SET_DIMENSIONS', dims)
    } finally { commit('SET_LOADING', false) }
  },

  async createDimension({ commit }, data) {
    const dim = await tagService.createDimension(data)
    commit('ADD_DIMENSION', dim)
    return dim
  },

  async updateDimension({ commit }, { id, data }) {
    const dim = await tagService.updateDimension(id, data)
    commit('UPDATE_DIMENSION', dim)
    return dim
  },

  async deleteDimension({ commit }, id) {
    await tagService.deleteDimension(id)
    commit('REMOVE_DIMENSION', id)
  },

  async fetchTags({ commit }, dimensionId) {
    const tags = await tagService.listTags(dimensionId)
    commit('SET_CURRENT_TAGS', tags)
    return tags
  },

  async createTag({ commit }, { dimensionId, data }) {
    const tag = await tagService.createTag(dimensionId, data)
    commit('ADD_TAG', tag)
    return tag
  },

  async updateTag({ commit }, { tagId, data }) {
    const tag = await tagService.updateTag(tagId, data)
    commit('UPDATE_TAG', tag)
    return tag
  },

  async deleteTag({ commit }, tagId) {
    await tagService.deleteTag(tagId)
    commit('REMOVE_TAG', tagId)
  },

  async fetchTalentTags({ commit }, talentId) {
    const tags = await tagService.getTalentTags(talentId)
    commit('SET_TALENT_TAGS', tags)
    return tags
  },

  async assignTalentTags({ commit }, { talentId, tagIds }) {
    const tags = await tagService.assignTalentTags(talentId, tagIds)
    commit('SET_TALENT_TAGS', tags)
    return tags
  },

  async removeTalentTag({ commit }, { talentId, tagId }) {
    await tagService.removeTalentTag(talentId, tagId)
  },

  async fetchStats({ commit }) {
    const stats = await tagService.getStats()
    commit('SET_STATS', stats)
    return stats
  },
}

export default { namespaced: true, state, getters, mutations, actions }
