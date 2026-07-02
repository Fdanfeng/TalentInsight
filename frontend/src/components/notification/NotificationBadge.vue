<template>
  <span class="relative inline-flex cursor-pointer" @click="$emit('toggle')">
    <span class="text-lg">🔔</span>
    <span
      v-if="unreadCount > 0"
      class="absolute -top-1 -right-1 w-4 h-4 bg-red-500 text-white text-[10px] rounded-full flex items-center justify-center font-bold"
    >{{ unreadCount > 99 ? '99+' : unreadCount }}</span>
  </span>
</template>

<script>
export default {
  name: 'NotificationBadge',
  computed: {
    unreadCount() { return this.$store.state.notification.unreadCount },
  },
  mounted() {
    this.$store.dispatch('notification/startPolling')
  },
  beforeDestroy() {
    this.$store.dispatch('notification/stopPolling')
  },
}
</script>
