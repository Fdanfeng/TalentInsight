<template>
  <div class="space-y-4">
    <div class="flex justify-between items-center">
      <h3 class="text-lg font-bold">人才社区</h3>
      <button class="px-4 py-2 bg-blue-600 text-white rounded-xl text-sm font-semibold hover:bg-blue-700 shadow-sm" @click="$emit('create')">+ 新建社区</button>
    </div>

    <div v-if="loading" class="text-center py-12"><div class="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div></div>
    <div v-else-if="communities.length === 0" class="text-center py-12 text-gray-400">暂无社区</div>

    <div v-for="c in communities" :key="c.id" class="bg-white rounded-2xl border border-gray-200 p-5 hover:shadow-md transition-all cursor-pointer" @click="$emit('view', c.id)">
      <div class="flex items-center justify-between">
        <div>
          <h4 class="font-bold">{{ c.name }}</h4>
          <p class="text-sm text-gray-500 mt-0.5">{{ c.description || '暂无描述' }}</p>
        </div>
        <span class="px-2 py-1 rounded-full text-[10px] font-bold" :class="c.match_enabled ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-500'">{{ c.match_enabled ? '自动匹配' : '手动' }}</span>
      </div>
      <div class="grid grid-cols-3 gap-3 mt-4">
        <div class="bg-gray-50 rounded-lg p-2 text-center">
          <p class="text-lg font-bold">{{ c.member_count }}</p>
          <p class="text-[10px] text-gray-400">成员</p>
        </div>
        <div class="bg-gray-50 rounded-lg p-2 text-center">
          <p class="text-lg font-bold">{{ c.avg_score || '-' }}</p>
          <p class="text-[10px] text-gray-400">平均分</p>
        </div>
        <div class="bg-gray-50 rounded-lg p-2 text-center">
          <p class="text-lg font-bold">{{ c.access_rule?.conditions?.length || 0 }}</p>
          <p class="text-[10px] text-gray-400">准入条件</p>
        </div>
      </div>
      <div class="flex gap-2 mt-3" @click.stop>
        <button class="px-3 py-1 border border-gray-200 rounded-lg text-xs hover:border-blue-400 hover:text-blue-600" @click="$emit('edit', c.id)">编辑</button>
        <button class="px-3 py-1 border border-gray-200 rounded-lg text-xs hover:border-blue-400 hover:text-blue-600" @click="$emit('members', c.id)">成员</button>
        <button class="px-3 py-1 border border-gray-200 rounded-lg text-xs hover:text-green-600" @click="$emit('match', c.id)" v-if="c.match_enabled">匹配</button>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'CommunityList',
  computed: {
    communities() { return this.$store.state.community.communities },
    loading() { return this.$store.state.community.loading },
  },
  mounted() { this.$store.dispatch('community/fetchAll') },
}
</script>
