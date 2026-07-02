<template>
  <div>
    <!-- Drop Zone -->
    <div
      class="border-2 border-dashed rounded-xl p-8 text-center transition-all cursor-pointer"
      :class="isDragging ? 'border-blue-400 bg-blue-50' : 'border-gray-200 hover:border-blue-300 hover:bg-gray-50'"
      @dragover.prevent="isDragging = true"
      @dragleave="isDragging = false"
      @drop.prevent="handleDrop"
      @click="$refs.fileInput.click()"
    >
      <span class="text-3xl block mb-2">📁</span>
      <p class="text-sm text-gray-600">拖拽文件到此处或<span class="text-blue-600">点击上传</span></p>
      <p class="text-xs text-gray-400 mt-1">支持 PDF、Word、图片等，最大 10MB</p>
      <input ref="fileInput" type="file" class="hidden" @change="handleFileSelect" />
    </div>

    <!-- Upload Queue -->
    <div v-if="files.length > 0" class="mt-4 space-y-2">
      <div v-for="(f, idx) in files" :key="idx" class="bg-white border border-gray-200 rounded-lg p-3 flex items-center gap-3">
        <span class="text-2xl">{{ f.icon }}</span>
        <div class="flex-1 min-w-0">
          <p class="text-sm font-medium truncate">{{ f.file.name }}</p>
          <p class="text-xs text-gray-400">{{ formatSize(f.file.size) }}</p>
          <!-- Progress Bar -->
          <div v-if="f.status === 'uploading'" class="w-full bg-gray-200 rounded-full h-1.5 mt-1">
            <div class="bg-blue-600 h-1.5 rounded-full transition-all" :style="{ width: f.progress + '%' }"></div>
          </div>
          <p v-else-if="f.status === 'done'" class="text-xs text-green-600 mt-1">✅ 上传成功</p>
          <p v-else-if="f.status === 'error'" class="text-xs text-red-600 mt-1">❌ {{ f.error }}</p>
        </div>
        <button v-if="f.status !== 'uploading'" class="text-gray-400 hover:text-red-500 text-sm" @click="files.splice(idx, 1)">✕</button>
      </div>
    </div>
  </div>
</template>

<script>
import { fileService } from '@/services/fileService'

export default {
  name: 'FileUpload',
  props: {
    talentId: { type: String, default: null },
    fileType: { type: String, default: null },
  },
  data() {
    return {
      files: [],
      isDragging: false,
    }
  },
  methods: {
    handleDrop(e) {
      this.isDragging = false
      const dropped = e.dataTransfer.files
      if (dropped.length) this.queueFiles(dropped)
    },
    handleFileSelect(e) {
      const selected = e.target.files
      if (selected.length) this.queueFiles(selected)
      e.target.value = ''
    },
    queueFiles(fileList) {
      for (const file of fileList) {
        const entry = {
          file,
          icon: this.fileIcon(file.name),
          status: 'pending',
          progress: 0,
          error: null,
        }
        this.files.push(entry)
        this.uploadFile(entry)
      }
    },
    async uploadFile(entry) {
      entry.status = 'uploading'
      try {
        await fileService.upload(entry.file, this.talentId, this.fileType)
        entry.status = 'done'
        entry.progress = 100
        this.$emit('uploaded')
      } catch (err) {
        entry.status = 'error'
        entry.error = err.response?.data?.detail || '上传失败'
      }
    },
    fileIcon(name) {
      const ext = name.split('.').pop().toLowerCase()
      const map = { pdf: '📄', doc: '📝', docx: '📝', xls: '📊', xlsx: '📊', ppt: '📽️', pptx: '📽️', jpg: '🖼️', jpeg: '🖼️', png: '🖼️', gif: '🖼️', txt: '📃' }
      return map[ext] || '📎'
    },
    formatSize(bytes) {
      if (bytes < 1024) return bytes + ' B'
      if (bytes < 1048576) return (bytes / 1024).toFixed(1) + ' KB'
      return (bytes / 1048576).toFixed(1) + ' MB'
    },
  },
}
</script>
