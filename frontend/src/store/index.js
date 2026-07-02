import Vue from 'vue'
import Vuex from 'vuex'
import auth from './modules/auth'
import talent from './modules/talent'
import chat from './modules/chat'
import tag from './modules/tag'
import notification from './modules/notification'
import community from './modules/community'

Vue.use(Vuex)

export default new Vuex.Store({
  modules: {
    auth, talent, chat, tag, notification, community,
  },
})
