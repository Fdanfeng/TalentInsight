<template>
  <aside class="w-40 bg-white border-r border-gray-200 flex flex-col flex-shrink-0">
    <div class="p-6">
      <div class="flex items-center gap-2">
        <span class="text-blue-600 text-3xl">⭐</span>
        <h1 class="text-xl font-bold tracking-tight">Talent</h1>
      </div>
    </div>

    <nav class="flex-1 overflow-y-auto px-3 space-y-1 scrollbar-hide">
      <router-link
        to="/"
        class="flex items-center px-3 py-2.5 rounded-lg text-sm transition-all hover:bg-gray-50"
        :class="{ 'sidebar-item-active': $route.path === '/' }"
      >
        <span class="mr-3 text-lg">🏠</span>首页
      </router-link>
      <router-link
        to="/chat"
        class="flex items-center px-3 py-2.5 rounded-lg text-sm transition-all hover:bg-gray-50"
        :class="{ 'sidebar-item-active': $route.path === '/chat' }"
      >
        <span class="mr-3 text-lg">💬</span>对话
      </router-link>
    </nav>

    <div class="px-3 pb-2">
      <!-- Notification bell -->
      <div class="relative inline-flex cursor-pointer p-2 hover:bg-gray-50 rounded-lg transition-all" @click="toggleNotificationPanel">
        <span class="text-lg">🔔</span>
        <span
          v-if="unreadCount > 0"
          class="absolute top-1 right-1 w-4 h-4 bg-red-500 text-white text-[10px] rounded-full flex items-center justify-center font-bold"
        >{{ unreadCount > 99 ? '99+' : unreadCount }}</span>
      </div>
      <NotificationPanel :visible="showNotifPanel" @close="showNotifPanel = false" @toggle="showNotifPanel = !showNotifPanel" />
    </div>

    <div class="p-4 border-t border-gray-100">
      <div class="flex items-center gap-3">
        <div class="w-9 h-9 rounded-full bg-blue-100 border border-blue-200 flex items-center justify-center text-blue-600 text-sm font-bold">
          {{ currentUserInitial }}
        </div>
        <div class="flex-1 overflow-hidden">
          <p class="text-sm font-semibold truncate">{{ displayName }}</p>
          <p class="text-[10px] text-gray-400 truncate">{{ roleLabel }}</p>
        </div>
        <span class="cursor-pointer hover:text-red-500 text-gray-400" @click="handleLogout">⏻</span>
      </div>
    </div>
  </aside>
</template>

<script>
import NotificationPanel from '@/components/notification/NotificationPanel.vue'

export default {
  name: 'SidebarNav',
  components: { NotificationPanel },
  data() {
    return { showNotifPanel: false }
  },
  computed: {
    currentUser() {
      return this.$store.state.auth.user || {}
    },
    displayName() {
      return this.currentUser.display_name || this.currentUser.username || '用户'
    },
    currentUserInitial() {
      const name = this.displayName
      return name ? name.charAt(0).toUpperCase() : '?'
    },
    roleLabel() {
      return this.currentUser.role === 'admin' ? '管理员' : '普通用户'
    },
    unreadCount() {
      return this.$store.state.notification.unreadCount
    },
  },
  mounted() {
    if (this.$store.getters['auth/isAuthenticated']) {
      this.$store.dispatch('notification/startPolling')
    }
  },
  beforeDestroy() {
    this.$store.dispatch('notification/stopPolling')
  },
  methods: {
    toggleNotificationPanel() {
      this.showNotifPanel = !this.showNotifPanel
    },
    handleLogout() {
      this.$store.dispatch('notification/stopPolling')
      this.$store.dispatch('auth/logout')
      this.$router.push('/login')
    },
  },
}
</script>
