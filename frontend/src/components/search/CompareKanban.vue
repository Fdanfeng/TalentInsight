<template>
  <div class="space-y-6">
    <div class="flex gap-3 items-end">
      <div class="flex-1">
        <label class="text-xs text-gray-500 block mb-1">人才A</label>
        <select v-model="talentAId" class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm outline-none">
          <option value="">请选择</option>
          <option v-for="t in talents" :key="t.id" :value="t.id">{{ t.name }} - {{ t.department }}</option>
        </select>
      </div>
      <span class="text-gray-400 text-xl pb-2">vs</span>
      <div class="flex-1">
        <label class="text-xs text-gray-500 block mb-1">人才B</label>
        <select v-model="talentBId" class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm outline-none">
          <option value="">请选择</option>
          <option v-for="t in talents" :key="t.id" :value="t.id">{{ t.name }} - {{ t.department }}</option>
        </select>
      </div>
      <button class="px-6 py-2 bg-blue-600 text-white rounded-xl text-sm font-semibold disabled:opacity-50" :disabled="!talentAId || !talentBId || loading" @click="doCompare">{{ loading ? '分析中...' : '对比' }}</button>
    </div>

    <div v-if="loading" class="text-center py-8"><div class="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div><p class="text-sm text-gray-400 mt-3">AI正在分析两位人才的差异...</p></div>

    <div v-if="result && !loading" class="space-y-4">
      <!-- AI Conclusion -->
      <div class="bg-gray-900 text-white p-6 rounded-2xl">
        <h4 class="font-bold mb-3">🤖 AI分析结论</h4>
        <p class="text-sm leading-relaxed">{{ result.overall_comparison }}</p>
        <p v-if="result.recommendation" class="text-sm text-blue-300 mt-3 font-semibold">💡 {{ result.recommendation }}</p>
      </div>

      <!-- Side by side -->
      <div class="grid grid-cols-2 gap-4">
        <!-- A -->
        <div class="bg-white rounded-2xl border border-gray-200 p-5">
          <h4 class="font-bold text-lg mb-3 text-blue-600">{{ result.talent_a?.name }}</h4>
          <div class="space-y-3">
            <div>
              <p class="text-xs text-gray-400 font-bold uppercase">优势</p>
              <ul class="list-disc pl-4 text-sm mt-1"><li v-for="a in result.a_advantages || []" :key="a">{{ a }}</li></ul>
            </div>
            <div>
              <p class="text-xs text-gray-400 font-bold uppercase">待提升</p>
              <ul class="list-disc pl-4 text-sm mt-1"><li v-for="w in result.a_weaknesses || []" :key="w">{{ w }}</li></ul>
            </div>
            <div v-if="result.suitability?.a_scenarios">
              <p class="text-xs text-gray-400 font-bold uppercase">适合场景</p>
              <div class="flex flex-wrap gap-1 mt-1"><span v-for="s in result.suitability.a_scenarios" :key="s" class="px-2 py-0.5 bg-blue-50 text-blue-600 rounded text-xs">{{ s }}</span></div>
            </div>
          </div>
        </div>
        <!-- B -->
        <div class="bg-white rounded-2xl border border-gray-200 p-5">
          <h4 class="font-bold text-lg mb-3 text-purple-600">{{ result.talent_b?.name }}</h4>
          <div class="space-y-3">
            <div>
              <p class="text-xs text-gray-400 font-bold uppercase">优势</p>
              <ul class="list-disc pl-4 text-sm mt-1"><li v-for="a in result.b_advantages || []" :key="a">{{ a }}</li></ul>
            </div>
            <div>
              <p class="text-xs text-gray-400 font-bold uppercase">待提升</p>
              <ul class="list-disc pl-4 text-sm mt-1"><li v-for="w in result.b_weaknesses || []" :key="w">{{ w }}</li></ul>
            </div>
            <div v-if="result.suitability?.b_scenarios">
              <p class="text-xs text-gray-400 font-bold uppercase">适合场景</p>
              <div class="flex flex-wrap gap-1 mt-1"><span v-for="s in result.suitability.b_scenarios" :key="s" class="px-2 py-0.5 bg-purple-50 text-purple-600 rounded text-xs">{{ s }}</span></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { searchService } from '@/services/searchService'
export default {
  name: 'CompareKanban',
  data() { return { talentAId: '', talentBId: '', result: null, loading: false } },
  computed: { talents() { return this.$store.state.talent.talents } },
  mounted() { this.$store.dispatch('talent/fetchTalents', { page_size: 100 }) },
  methods: {
    async doCompare() {
      this.loading = true; this.result = null
      try { this.result = await searchService.compare(this.talentAId, this.talentBId) }
      catch (e) { alert('对比失败: ' + (e.response?.data?.detail || e.message)) }
      finally { this.loading = false }
    },
  },
}
</script>
