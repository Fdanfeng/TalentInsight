import { communityService } from '@/services/communityService'

const state = { communities: [], current: null, members: [], loading: false }
const getters = {
  communities: s => s.communities, current: s => s.current,
  members: s => s.members, loading: s => s.loading,
}
const mutations = {
  SET_COMMUNITIES(s, v) { s.communities = v },
  SET_CURRENT(s, v) { s.current = v },
  SET_MEMBERS(s, v) { s.members = v },
  SET_LOADING(s, v) { s.loading = v },
}

const actions = {
  async fetchAll({ commit }) {
    commit('SET_LOADING', true)
    try { commit('SET_COMMUNITIES', await communityService.list()) } finally { commit('SET_LOADING', false) }
  },
  async fetchDetail({ commit }, id) {
    const c = await communityService.get(id)
    commit('SET_CURRENT', c)
    commit('SET_MEMBERS', c.members || [])
    return c
  },
  async create({ commit, dispatch }, data) {
    await communityService.create(data)
    await dispatch('fetchAll')
  },
  async update({ commit, dispatch }, { id, data }) {
    await communityService.update(id, data)
    await dispatch('fetchAll')
  },
  async remove({ dispatch }, id) {
    await communityService.delete(id)
    await dispatch('fetchAll')
  },
  async addMembers({ commit, dispatch }, { id, talentIds }) {
    const members = await communityService.addMembers(id, talentIds)
    commit('SET_MEMBERS', members)
  },
  async removeMember({ dispatch }, { id, talentId }) {
    await communityService.removeMember(id, talentId)
    await dispatch('fetchDetail', id)
  },
  async matchTalents({ dispatch }, id) {
    const result = await communityService.matchTalents(id)
    await dispatch('fetchDetail', id)
    return result
  },
}

export default { namespaced: true, state, getters, mutations, actions }
