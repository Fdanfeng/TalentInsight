<template>
  <div class="space-y-4">
    <div class="flex gap-3 items-end">
      <div class="flex-1">
        <label class="text-xs text-gray-500 block mb-1">基准人才</label>
        <select v-model="sourceId" class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm outline-none" @change="doSearch">
          <option value="">请选择</option>
          <option v-for="t in talents" :key="t.id" :value="t.id">{{ t.name }}</option>
        </select>
      </div>
    </div>

    <div v-if="loading" class="text-center py-8"><div class="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div></div>

    <div v-if="items.length > 0" class="space-y-3">
      <p class="text-sm text-gray-500">找到 {{ items.length }} 位相似人才</p>
      <div v-for="t in items" :key="t.id" class="bg-white rounded-xl border border-gray-200 p-4 hover:shadow-md transition-all">
        <div class="flex items-center justify-between mb-2">
          <div>
            <h4 class="font-bold text-sm">{{ t.name }}</h4>
            <p class="text-xs text-gray-400">{{ t.department }} · {{ t.position }}</p>
          </div>
          <span class="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-xs font-bold">{{ t.similarity }}% 相似</span>
        </div>
        <div class="flex flex-wrap gap-1 mb-2">
          <span v-for="tag in t.tags" :key="tag" class="px-2 py-0.5 bg-blue-50 text-blue-600 rounded text-[10px]">{{ tag }}</span>
        </div>
        <div class="flex gap-4 text-[10px] text-gray-400">
          <span>标签相似度 {{ t.tag_similarity }}%</span>
          <span v-if="t.score_similarity > 0">评分相似度 {{ t.score_similarity }}%</span>
        </div>
      </div>
    </div>
    <div v-else-if="!loading && sourceId" class="text-center py-8 text-gray-400 text-sm">未找到相似人才</div>
  </div>
</template>

<script>
import { searchService } from '@/services/searchService'
export default {
  name: 'SimilarTalentList',
  data() { return { sourceId: '', items: [], loading: false } },
  computed: { talents() { return this.$store.state.talent.talents } },
  mounted() { this.$store.dispatch('talent/fetchTalents', { page_size: 100 }) },
  methods: {
    async doSearch() {
      if (!this.sourceId) return; this.loading = true
      try { const r = await searchService.similar(this.sourceId); this.items = r.items }
      catch (e) { alert('搜索失败: ' + (e.response?.data?.detail || e.message)) }
      finally { this.loading = false }
    },
  },
}
</script>
