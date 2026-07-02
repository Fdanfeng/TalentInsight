<template>
  <div class="bg-white rounded-2xl border border-gray-200 p-6">
    <h4 class="text-lg font-bold mb-4">{{ isEdit ? '编辑社区' : '新建社区' }}</h4>

    <div class="space-y-4">
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">社区名称 *</label>
        <input v-model="form.name" class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm outline-none focus:ring-2 focus:ring-blue-500" />
      </div>
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">描述</label>
        <textarea v-model="form.description" rows="2" class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm outline-none focus:ring-2 focus:ring-blue-500 resize-none"></textarea>
      </div>

      <!-- Access Rules -->
      <div>
        <div class="flex items-center justify-between mb-2">
          <label class="text-sm font-medium text-gray-700">准入规则</label>
          <button class="text-blue-600 text-xs font-semibold" @click="addCondition">+ 添加条件</button>
        </div>
        <div v-if="conditions.length === 0" class="text-center py-4 text-gray-400 text-sm bg-gray-50 rounded-xl">暂无条件，所有人才均可手动添加</div>
        <div v-for="(cond, idx) in conditions" :key="idx" class="flex items-center gap-2 mb-2">
          <select v-model="cond.type" class="px-2 py-1.5 border border-gray-200 rounded-lg text-xs outline-none">
            <option value="tag_has">拥有标签</option>
            <option value="tag_not_has">不包含标签</option>
            <option value="department_eq">部门等于</option>
            <option value="performance_eq">绩效等于</option>
          </select>
          <input v-model="cond.value" placeholder="值" class="flex-1 px-2 py-1.5 border border-gray-200 rounded-lg text-xs outline-none focus:ring-2 focus:ring-blue-500" />
          <button class="text-red-400 text-xs" @click="conditions.splice(idx, 1)">✕</button>
        </div>
        <div v-if="conditions.length > 0" class="mt-2">
          <label class="text-xs text-gray-500 mr-2">逻辑</label>
          <select v-model="form.access_rule.logic" class="px-2 py-1 border border-gray-200 rounded-lg text-xs outline-none">
            <option value="AND">AND（全部满足）</option>
            <option value="OR">OR（任一满足）</option>
          </select>
        </div>
      </div>

      <label class="flex items-center gap-2 text-sm">
        <input type="checkbox" v-model="form.match_enabled" class="rounded" />
        <span>启用自动匹配</span>
      </label>

      <div class="flex justify-end gap-3 pt-4 border-t border-gray-100">
        <button class="px-6 py-2 border border-gray-200 rounded-xl text-sm font-semibold" @click="$emit('cancel')">取消</button>
        <button class="px-6 py-2 bg-blue-600 text-white rounded-xl text-sm font-semibold hover:bg-blue-700 disabled:opacity-50" :disabled="!form.name || saving" @click="handleSubmit">{{ saving ? '保存中...' : '保存' }}</button>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'CommunityForm',
  props: { communityId: { type: String, default: null } },
  data() {
    return {
      saving: false,
      form: { name: '', description: '', access_rule: { logic: 'AND', conditions: [] }, match_enabled: true },
    }
  },
  computed: {
    isEdit() { return !!this.communityId },
    conditions() { return this.form.access_rule.conditions },
  },
  async mounted() {
    if (this.communityId) {
      const c = await this.$store.dispatch('community/fetchDetail', this.communityId)
      this.form = {
        name: c.name || '',
        description: c.description || '',
        access_rule: c.access_rule || { logic: 'AND', conditions: [] },
        match_enabled: c.match_enabled,
      }
    }
  },
  methods: {
    addCondition() { this.form.access_rule.conditions.push({ type: 'tag_has', value: '' }) },
    async handleSubmit() {
      if (!this.form.name.trim()) return
      this.saving = true
      try {
        if (this.isEdit) {
          await this.$store.dispatch('community/update', { id: this.communityId, data: this.form })
        } else {
          await this.$store.dispatch('community/create', this.form)
        }
        this.$emit('saved')
      } catch (err) { alert('保存失败: ' + (err.response?.data?.detail || err.message)) }
      finally { this.saving = false }
    },
  },
}
</script>
