<template>
  <div v-if="visible" class="absolute right-0 top-full mt-2 w-80 bg-white rounded-2xl shadow-xl border border-gray-200 z-50 overflow-hidden">
    <div class="p-4 border-b border-gray-100 flex justify-between items-center">
      <h3 class="font-bold text-sm">通知</h3>
      <button v-if="unreadCount > 0" class="text-xs text-blue-600 hover:underline" @click="markAllRead">全部已读</button>
    </div>

    <div class="max-h-96 overflow-y-auto">
      <div v-if="notifications.length === 0" class="text-center py-8 text-gray-400 text-sm">暂无通知</div>
      <div
        v-for="notif in notifications"
        :key="notif.id"
        class="p-4 border-b border-gray-50 hover:bg-gray-50 cursor-pointer transition-colors"
        :class="{ 'bg-blue-50/50': !notif.is_read }"
        @click="handleClick(notif)"
      >
        <div class="flex items-start gap-2">
          <div v-if="!notif.is_read" class="w-2 h-2 bg-blue-500 rounded-full mt-1.5 flex-shrink-0"></div>
          <div class="flex-1 min-w-0">
            <p class="text-sm font-semibold truncate">{{ notif.title }}</p>
            <p class="text-xs text-gray-500 mt-0.5 line-clamp-2">{{ notif.content }}</p>
            <p class="text-[10px] text-gray-400 mt-1">{{ formatTime(notif.created_at) }}</p>
          </div>
        </div>
      </div>
    </div>

    <div class="p-3 border-t border-gray-100 text-center">
      <span class="text-xs text-blue-600 hover:underline cursor-pointer" @click="$emit('viewAll'); $emit('close')">查看全部通知</span>
    </div>
  </div>
</template>

<script>
export default {
  name: 'NotificationPanel',
  props: { visible: { type: Boolean, default: false } },
  computed: {
    notifications() { return this.$store.state.notification.notifications },
    unreadCount() { return this.$store.state.notification.unreadCount },
  },
  watch: {
    visible(val) {
      if (val) this.$store.dispatch('notification/fetchNotifications', { page_size: 20 })
    },
  },
  methods: {
    async handleClick(notif) {
      if (!notif.is_read) {
        await this.$store.dispatch('notification/markAsRead', notif.id)
      }
      this.$emit('close')
    },
    async markAllRead() {
      await this.$store.dispatch('notification/markAllRead')
    },
    formatTime(ts) {
      const d = new Date(ts)
      const now = new Date()
      const diff = now - d
      if (diff < 60000) return '刚刚'
      if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
      if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
      return d.toLocaleDateString()
    },
  },
}
</script>
