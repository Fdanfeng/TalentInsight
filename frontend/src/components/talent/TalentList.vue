<template>
  <div>
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div>
        <h4 class="text-lg font-bold">人才列表</h4>
        <p class="text-sm text-gray-500">共 {{ total }} 位人才</p>
      </div>
      <button
        class="px-4 py-2 bg-blue-600 text-white rounded-xl text-sm font-semibold hover:bg-blue-700 shadow-lg shadow-blue-100 transition-all"
        @click="$emit('create')"
      >
        + 新增人才
      </button>
    </div>

    <!-- Filters -->
    <div class="flex gap-4 mb-4">
      <input
        v-model="searchName"
        type="text"
        class="flex-1 px-4 py-2 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none"
        placeholder="搜索姓名..."
        @input="debounceSearch"
      />
      <select
        v-model="searchDepartment"
        class="px-4 py-2 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none"
        @change="fetchData"
      >
        <option value="">全部部门</option>
        <option value="产品开发部">产品开发部</option>
        <option value="研发部">研发部</option>
        <option value="用户体验部">用户体验部</option>
        <option value="技术研发部">技术研发部</option>
        <option value="财务管理中心">财务管理中心</option>
        <option value="销售部">销售部</option>
      </select>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="flex justify-center py-12">
      <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
    </div>

    <!-- Empty State -->
    <div v-else-if="talents.length === 0" class="text-center py-12 text-gray-400">
      <span class="text-5xl mb-4 block">📭</span>
      <p>暂无人才数据</p>
      <p class="text-sm mt-1">点击"新增人才"开始添加</p>
    </div>

    <!-- Talent Cards -->
    <div v-else class="space-y-3">
      <div
        v-for="talent in talents"
        :key="talent.id"
        class="bg-white rounded-2xl border border-gray-200 p-5 hover:shadow-lg transition-all cursor-pointer"
        @click="$emit('view', talent.id)"
      >
        <div class="flex items-center gap-4">
          <div class="w-12 h-12 rounded-xl bg-gradient-to-br from-blue-400 to-blue-600 flex items-center justify-center text-white font-bold text-lg flex-shrink-0">
            {{ talent.name.charAt(0) }}
          </div>
          <div class="flex-1 min-w-0">
            <h5 class="font-bold truncate">{{ talent.name }}</h5>
            <p class="text-sm text-gray-500 truncate">{{ talent.department || '未分配部门' }} · {{ talent.position || '未设置职位' }}</p>
          </div>
          <div class="text-right flex-shrink-0">
            <div v-if="talent.performance" class="text-sm font-semibold" :class="performanceColor(talent.performance)">
              {{ talent.performance }}
            </div>
            <div class="text-xs text-gray-400">{{ talent.level || '-' }}</div>
          </div>
        </div>
        <div class="flex gap-2 mt-3">
          <span v-if="talent.mbti" class="px-2 py-1 bg-purple-50 text-purple-600 rounded-lg text-xs font-semibold">{{ talent.mbti }}</span>
          <span v-if="talent.employee_id" class="px-2 py-1 bg-gray-100 text-gray-600 rounded-lg text-xs">{{ talent.employee_id }}</span>
          <div class="flex-1"></div>
          <button
            class="px-3 py-1 border border-gray-200 rounded-lg text-xs font-semibold hover:border-blue-400 hover:text-blue-600 transition-all"
            @click.stop="$emit('edit', talent.id)"
          >
            编辑
          </button>
        </div>
      </div>

      <!-- Pagination -->
      <div v-if="total > pageSize" class="flex justify-center gap-2 pt-4">
        <button
          class="px-3 py-1 border rounded-lg text-sm disabled:opacity-30"
          :disabled="currentPage <= 1"
          @click="changePage(currentPage - 1)"
        >
          上一页
        </button>
        <span class="px-3 py-1 text-sm text-gray-500">第 {{ currentPage }} / {{ totalPages }} 页</span>
        <button
          class="px-3 py-1 border rounded-lg text-sm disabled:opacity-30"
          :disabled="currentPage >= totalPages"
          @click="changePage(currentPage + 1)"
        >
          下一页
        </button>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'TalentList',
  data() {
    return {
      searchName: '',
      searchDepartment: '',
      currentPage: 1,
      pageSize: 20,
      searchTimer: null,
    }
  },
  computed: {
    talents() {
      return this.$store.state.talent.talents
    },
    total() {
      return this.$store.state.talent.total
    },
    loading() {
      return this.$store.state.talent.loading
    },
    totalPages() {
      return Math.max(1, Math.ceil(this.total / this.pageSize))
    },
  },
  mounted() {
    this.fetchData()
  },
  methods: {
    fetchData() {
      this.$store.dispatch('talent/fetchTalents', {
        page: this.currentPage,
        page_size: this.pageSize,
        name: this.searchName || undefined,
        department: this.searchDepartment || undefined,
      })
    },
    debounceSearch() {
      clearTimeout(this.searchTimer)
      this.searchTimer = setTimeout(() => {
        this.currentPage = 1
        this.fetchData()
      }, 300)
    },
    changePage(page) {
      this.currentPage = page
      this.fetchData()
    },
    performanceColor(perf) {
      if (perf === 'A+') return 'text-green-600'
      if (perf === 'A') return 'text-blue-600'
      if (perf === 'B') return 'text-yellow-600'
      return 'text-gray-500'
    },
  },
}
</script>
