<template>
  <div class="flex h-screen overflow-hidden">
    <Sidebar />
    <main class="flex-1 flex flex-col h-full overflow-hidden bg-gray-50">
      <div class="p-6 border-b border-gray-200 bg-white flex justify-between items-center">
        <div>
          <h3 class="text-lg font-bold">通知中心</h3>
          <p class="text-sm text-gray-500">{{ total }} 条通知</p>
        </div>
        <button v-if="unreadCount > 0" class="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm font-semibold hover:bg-blue-700" @click="markAllRead">全部已读</button>
      </div>
      <div class="flex-1 overflow-y-auto p-6">
        <div v-if="loading" class="flex justify-center py-12">
          <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        </div>
        <div v-else-if="notifications.length === 0" class="text-center py-12 text-gray-400">
          <span class="text-5xl block mb-4">🔔</span>
          <p>暂无通知</p>
        </div>
        <div v-else class="space-y-3 max-w-4xl mx-auto">
          <div
            v-for="notif in notifications"
            :key="notif.id"
            class="bg-white rounded-xl border p-5 hover:shadow-md transition-all cursor-pointer"
            :class="notif.is_read ? 'border-gray-200' : 'border-blue-200 bg-blue-50/30'"
            @click="handleClick(notif)"
          >
            <div class="flex items-start gap-3">
              <div v-if="!notif.is_read" class="w-2 h-2 bg-blue-500 rounded-full mt-2 flex-shrink-0"></div>
              <div class="flex-1">
                <h4 class="font-bold text-sm">{{ notif.title }}</h4>
                <p class="text-sm text-gray-600 mt-1">{{ notif.content }}</p>
                <p class="text-xs text-gray-400 mt-2">{{ formatTime(notif.created_at) }}</p>
              </div>
            </div>
          </div>
        </div>
        <!-- Pagination -->
        <div v-if="total > pageSize" class="flex justify-center gap-2 pt-4">
          <button class="px-3 py-1 border rounded-lg text-sm disabled:opacity-30" :disabled="page <= 1" @click="changePage(-1)">上一页</button>
          <span class="px-3 py-1 text-sm text-gray-500">第 {{ page }} / {{ totalPages }} 页</span>
          <button class="px-3 py-1 border rounded-lg text-sm disabled:opacity-30" :disabled="page >= totalPages" @click="changePage(1)">下一页</button>
        </div>
      </div>
    </main>
  </div>
</template>

<script>
import Sidebar from '@/components/common/Sidebar.vue'

export default {
  name: 'NotificationPage',
  components: { Sidebar },
  data() {
    return { page: 1, pageSize: 20 }
  },
  computed: {
    notifications() { return this.$store.state.notification.notifications },
    total() { return this.$store.state.notification.total },
    loading() { return this.$store.state.notification.loading },
    unreadCount() { return this.$store.state.notification.unreadCount },
    totalPages() { return Math.max(1, Math.ceil(this.total / this.pageSize)) },
  },
  mounted() { this.fetchData() },
  methods: {
    fetchData() {
      this.$store.dispatch('notification/fetchNotifications', { page: this.page, page_size: this.pageSize })
    },
    changePage(delta) {
      this.page += delta
      this.fetchData()
    },
    async handleClick(notif) {
      if (!notif.is_read) {
        await this.$store.dispatch('notification/markAsRead', notif.id)
      }
    },
    async markAllRead() {
      await this.$store.dispatch('notification/markAllRead')
    },
    formatTime(ts) {
      return new Date(ts).toLocaleString()
    },
  },
}
</script>
