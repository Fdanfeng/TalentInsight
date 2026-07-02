<template>
  <div class="flex gap-6 h-full">
    <!-- Left: Dimension List -->
    <div class="w-1/3 bg-white rounded-2xl border border-gray-200 flex flex-col overflow-hidden">
      <div class="p-4 border-b border-gray-100 flex justify-between items-center">
        <h3 class="font-bold text-sm">标签维度</h3>
        <button class="text-blue-600 hover:bg-blue-50 p-1 rounded-lg text-lg leading-none" @click="showAddDim = true">+</button>
      </div>

      <!-- Add Dimension Form -->
      <div v-if="showAddDim" class="p-3 border-b border-gray-100 bg-blue-50/50">
        <input v-model="newDimName" placeholder="维度名称" class="w-full px-3 py-1.5 border border-gray-200 rounded-lg text-sm mb-2 outline-none focus:ring-2 focus:ring-blue-500" @keydown.enter="createDimension" />
        <div class="flex gap-2">
          <button class="px-3 py-1 bg-blue-600 text-white rounded-lg text-xs font-semibold" @click="createDimension">确定</button>
          <button class="px-3 py-1 bg-white border rounded-lg text-xs" @click="showAddDim = false; newDimName = ''">取消</button>
        </div>
      </div>

      <div class="flex-1 overflow-y-auto p-4 space-y-2 scrollbar-hide">
        <div
          v-for="dim in dimensions"
          :key="dim.id"
          class="p-3 rounded-xl flex items-center justify-between cursor-pointer transition-all text-sm"
          :class="selectedDimId === dim.id ? 'bg-blue-50 text-blue-700 border border-blue-100' : 'bg-white text-gray-600 border border-transparent hover:bg-gray-50'"
          @click="selectDimension(dim)"
        >
          <span class="font-medium">{{ dim.name }}</span>
          <span class="text-xs px-2 py-0.5 rounded-full" :class="selectedDimId === dim.id ? 'bg-blue-200' : 'bg-gray-200 text-gray-400'">{{ dim.tag_count }}</span>
        </div>
        <div v-if="dimensions.length === 0" class="text-center py-8 text-gray-400 text-sm">暂无维度，点击 + 创建</div>
      </div>
    </div>

    <!-- Right: Tags under selected dimension -->
    <div class="flex-1 bg-white rounded-2xl border border-gray-200 flex flex-col">
      <template v-if="selectedDimId">
        <div class="p-4 border-b border-gray-100 flex justify-between items-center">
          <h3 class="font-bold">{{ currentDimName }} - 标签列表</h3>
          <button class="px-4 py-1.5 bg-blue-600 text-white rounded-lg text-xs font-semibold shadow-sm" @click="showAddTag = true">+ 新增标签</button>
        </div>

        <!-- Add Tag Form -->
        <div v-if="showAddTag" class="p-3 border-b border-gray-100 bg-blue-50/50">
          <div class="flex gap-2">
            <input v-model="newTagName" placeholder="标签名称" class="flex-1 px-3 py-1.5 border border-gray-200 rounded-lg text-sm outline-none focus:ring-2 focus:ring-blue-500" @keydown.enter="createTag" />
            <input v-model="newTagDesc" placeholder="描述（可选）" class="flex-1 px-3 py-1.5 border border-gray-200 rounded-lg text-sm outline-none focus:ring-2 focus:ring-blue-500" />
          </div>
          <div class="flex gap-2 mt-2">
            <button class="px-3 py-1 bg-blue-600 text-white rounded-lg text-xs font-semibold" @click="createTag">确定</button>
            <button class="px-3 py-1 bg-white border rounded-lg text-xs" @click="showAddTag = false; newTagName = ''; newTagDesc = ''">取消</button>
          </div>
        </div>

        <!-- Tags Table -->
        <div class="flex-1 overflow-y-auto p-4">
          <table v-if="currentTags.length > 0" class="w-full text-left">
            <thead>
              <tr class="text-xs text-gray-400 font-bold border-b">
                <th class="pb-3">标签名称</th>
                <th class="pb-3">描述</th>
                <th class="pb-3 w-20">操作</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-100">
              <tr v-for="tag in currentTags" :key="tag.id">
                <td class="py-3 pr-4">
                  <span class="px-3 py-1 bg-blue-50 text-blue-600 rounded-lg font-bold text-xs">{{ tag.name }}</span>
                </td>
                <td class="py-3 pr-4 text-sm text-gray-600">{{ tag.description || '-' }}</td>
                <td class="py-3">
                  <button class="text-red-400 hover:text-red-600 text-xs" @click="handleDeleteTag(tag.id)">删除</button>
                </td>
              </tr>
            </tbody>
          </table>
          <div v-else class="text-center py-12 text-gray-400 text-sm">暂无标签</div>
        </div>
      </template>
      <div v-else class="flex-1 flex items-center justify-center text-gray-400 text-sm">
        请在左侧选择一个标签维度
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'TagDimensionList',
  data() {
    return {
      selectedDimId: null,
      currentDimName: '',
      showAddDim: false,
      showAddTag: false,
      newDimName: '',
      newTagName: '',
      newTagDesc: '',
    }
  },
  computed: {
    dimensions() { return this.$store.state.tag.dimensions },
    currentTags() { return this.$store.state.tag.currentTags },
  },
  mounted() {
    this.$store.dispatch('tag/fetchDimensions')
  },
  methods: {
    async selectDimension(dim) {
      this.selectedDimId = dim.id
      this.currentDimName = dim.name
      await this.$store.dispatch('tag/fetchTags', dim.id)
    },
    async createDimension() {
      if (!this.newDimName.trim()) return
      const dim = await this.$store.dispatch('tag/createDimension', { name: this.newDimName.trim() })
      this.newDimName = ''
      this.showAddDim = false
      await this.selectDimension(dim)
    },
    async createTag() {
      if (!this.newTagName.trim()) return
      await this.$store.dispatch('tag/createTag', {
        dimensionId: this.selectedDimId,
        data: { name: this.newTagName.trim(), description: this.newTagDesc.trim() },
      })
      this.newTagName = ''
      this.newTagDesc = ''
      this.showAddTag = false
    },
    async handleDeleteTag(id) {
      if (!confirm('确定删除此标签？')) return
      await this.$store.dispatch('tag/deleteTag', id)
    },
  },
}
</script>
