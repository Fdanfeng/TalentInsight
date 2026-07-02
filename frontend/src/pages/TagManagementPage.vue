<template>
  <div class="flex h-screen overflow-hidden">
    <Sidebar />
    <main class="flex-1 flex flex-col h-full overflow-hidden bg-gray-50">
      <div class="p-6 border-b border-gray-200 bg-white">
        <h3 class="text-lg font-bold">标签体系管理</h3>
        <p class="text-sm text-gray-500">管理标签维度、标签及人才标签关联</p>
      </div>
      <div class="flex-1 overflow-hidden p-6">
        <TagDimensionList />
      </div>
    </main>
  </div>
</template>

<script>
import Sidebar from '@/components/common/Sidebar.vue'
import TagDimensionList from '@/components/tag/TagDimensionList.vue'

export default {
  name: 'TagManagementPage',
  components: { Sidebar, TagDimensionList },
}
</script>
