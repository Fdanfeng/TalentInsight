<template>
  <div class="flex h-screen overflow-hidden">
    <Sidebar />

    <main class="flex-1 flex flex-col h-full overflow-hidden">
      <div class="flex-1 overflow-hidden flex">
        <!-- Chat Sidebar (Left) -->
        <div class="w-1/3 border-r border-gray-200 flex flex-col bg-white">
          <div class="p-4 border-b border-gray-100 bg-gray-50">
            <div class="flex items-center justify-between">
              <h3 class="font-bold">AI 智能对话助手</h3>
            </div>
            <p class="text-xs text-gray-500">智能对话式人才信息管理</p>
          </div>

          <!-- Messages -->
          <div ref="chatMessages" class="flex-1 overflow-y-auto p-4 space-y-4">
            <div v-for="msg in chatMessages" :key="msg.id">
              <div v-if="msg.type === 'ai'" class="flex items-start gap-3">
                <div class="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center text-white flex-shrink-0 text-xs">AI</div>
                <div class="flex-1">
                  <div class="bg-blue-50 rounded-2xl p-3">
                    <p class="text-sm">{{ msg.content }}</p>
                  </div>
                  <p class="text-xs text-gray-400 mt-1">{{ formatTime(msg.timestamp) }}</p>
                </div>
              </div>
              <div v-else class="flex items-start gap-3 justify-end">
                <div class="flex-1 text-right">
                  <div class="bg-blue-600 text-white rounded-2xl p-3 inline-block max-w-[80%]">
                    <p class="text-sm">{{ msg.content }}</p>
                  </div>
                  <p class="text-xs text-gray-400 mt-1">{{ formatTime(msg.timestamp) }}</p>
                </div>
                <div class="w-8 h-8 bg-gray-200 rounded-full flex items-center justify-center flex-shrink-0 text-xs">👤</div>
              </div>
            </div>
          </div>

          <!-- Chat Input -->
          <div class="p-4 border-t border-gray-100 bg-gray-50">
            <div class="flex flex-wrap gap-2 mb-3">
              <button class="px-3 py-1 bg-gray-200 text-gray-600 rounded-full text-xs hover:bg-gray-300" @click="chatInput='我想了解现在人才信息库完整度'">了解完整度</button>
              <button class="px-3 py-1 bg-gray-200 text-gray-600 rounded-full text-xs hover:bg-gray-300" @click="chatInput='查看人才列表'">查看人才列表</button>
              <button class="px-3 py-1 bg-gray-200 text-gray-600 rounded-full text-xs hover:bg-gray-300" @click="chatInput='我想查看标签体系'">查看标签体系</button>
            </div>
            <div class="w-full border border-gray-200 rounded-2xl overflow-hidden bg-white p-3">
              <textarea
                v-model="chatInput"
                class="w-full mt-2 p-2 text-sm border-0 focus:ring-0 focus:border-0 transition-all outline-none resize-none"
                placeholder="输入您的需求..."
                rows="1"
                @keydown.enter.exact.prevent="sendMessage"
              ></textarea>
              <div class="flex items-center gap-2">
                <div class="flex-1"></div>
                <button
                  class="w-8 h-8 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700 shadow-lg transition-all active:scale-95 flex items-center justify-center"
                  :disabled="!chatInput.trim()"
                  @click="sendMessage"
                >
                  <span class="text-xs">➤</span>
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- Right Panel -->
        <div class="w-2/3 flex flex-col bg-gray-50">
          <div class="p-4 border-b border-gray-200 bg-white">
            <h3 class="font-bold">{{ panelTitle }}</h3>
            <p class="text-sm text-gray-500">{{ panelSubtitle }}</p>
          </div>
          <div class="flex-1 overflow-y-auto p-6">
            <TalentList v-if="panelType === 'talent-list'" @view="viewTalent" @edit="editTalent" @create="createTalent" />
            <TalentProfile v-else-if="panelType === 'talent-profile'" :talent-id="selectedTalentId" @edit="editTalent" @back="panelType = 'talent-list'" />
            <TalentForm v-else-if="panelType === 'talent-form'" :talent-id="selectedTalentId" @saved="onSaved" @cancel="onCancelForm" />
            <TagDimensionList v-else-if="panelType === 'tag-management'" />
            <div v-else-if="panelType === 'file-upload'" class="space-y-6">
              <FileUpload @uploaded="fileUploaded = true" />
              <div v-if="fileUploaded" class="bg-green-50 rounded-xl p-4 text-sm text-green-700 text-center">✅ 上传成功！</div>
            </div>
            <CommunityList v-else-if="panelType === 'community-list'" @view="viewCommunity" @edit="editCommunity" @create="createCommunity" @match="matchCommunity" />
            <CommunityForm v-else-if="panelType === 'community-form'" :community-id="selectedCommunityId" @saved="onCommunitySaved" @cancel="panelType = 'community-list'" />
            <div v-else class="flex items-center justify-center h-full text-gray-400">
              <div class="text-center">
                <span class="text-6xl mb-6">💬</span>
                <h4 class="text-xl font-bold mb-2">AI 智能对话助手</h4>
                <p class="text-gray-500">请在左侧输入您的需求</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script>
import Sidebar from '@/components/common/Sidebar.vue'
import TalentList from '@/components/talent/TalentList.vue'
import TalentProfile from '@/components/talent/TalentProfile.vue'
import TalentForm from '@/components/talent/TalentForm.vue'
import TagDimensionList from '@/components/tag/TagDimensionList.vue'
import FileUpload from '@/components/file/FileUpload.vue'
import CommunityList from '@/components/community/CommunityList.vue'
import CommunityForm from '@/components/community/CommunityForm.vue'

export default {
  name: 'ChatPage',
  components: { Sidebar, TalentList, TalentProfile, TalentForm, TagDimensionList, FileUpload, CommunityList, CommunityForm },
  data() {
    return {
      chatInput: '',
      panelTitle: '人才信息管理',
      panelSubtitle: '请描述您的需求',
      panelType: 'talent-list', // 'talent-list' | 'talent-profile' | 'talent-form' | 'tag-management' | 'file-upload'
      selectedTalentId: null,
      selectedCommunityId: null,
      fileUploaded: false,
    }
  },
  computed: {
    chatMessages() {
      return this.$store.state.chat.messages
    },
  },
  mounted() {
    if (this.chatMessages.length === 0) {
      this.$store.dispatch('chat/sendMessage', {
        type: 'ai',
        content: '您好！我是人才管理AI小助手，请问您有什么需求？',
      })
    }
  },
  methods: {
    sendMessage() {
      const msg = this.chatInput.trim()
      if (!msg) return
      this.$store.dispatch('chat/sendMessage', { type: 'user', content: msg })
      this.chatInput = ''
      this.handleIntent(msg)
    },

    handleIntent(msg) {
      setTimeout(() => {
        if (msg.includes('完整度') || msg.includes('健康度')) {
          this.$store.dispatch('chat/sendMessage', {
            type: 'ai',
            content: '好的，已为您展示人才信息库的整体完整度情况。您可以在右侧面板查看各维度的数据填充率。',
          })
          this.panelTitle = '人才信息库完整度'
          this.panelSubtitle = '当前人才信息库的健康度诊断情况'
        } else if (msg.includes('人才列表') || msg.includes('查看人才')) {
          this.$store.dispatch('chat/sendMessage', {
            type: 'ai',
            content: '已为您打开人才列表。您可以在右侧查看所有人才，点击查看详情或编辑信息。',
          })
          this.panelTitle = '人才信息管理'
          this.panelSubtitle = '管理所有人才信息'
          this.panelType = 'talent-list'
        } else if (msg.includes('标签')) {
          this.$store.dispatch('chat/sendMessage', {
            type: 'ai',
            content: '好的，已为您展示标签体系。您可以在右侧管理标签维度和标签。',
          })
          this.panelTitle = '标签体系管理'
          this.panelSubtitle = '管理标签维度和标签'
          this.panelType = 'tag-management'
          this.$store.dispatch('tag/fetchDimensions')
        } else if (msg.includes('文件') || msg.includes('上传')) {
          this.$store.dispatch('chat/sendMessage', {
            type: 'ai',
            content: '好，已为您打开文件上传面板，您可以直接拖拽文件上传。',
          })
          this.panelTitle = '文件管理'
          this.panelSubtitle = '上传和管理文件'
          this.panelType = 'file-upload'
          this.fileUploaded = false
        } else if (msg.includes('社区')) {
          this.$store.dispatch('chat/sendMessage', {
            type: 'ai',
            content: '好的，已为您展示人才社区列表。您可以查看详情、编辑规则、管理成员。',
          })
          this.panelTitle = '人才社区'
          this.panelSubtitle = '标签化人才社区管理'
          this.panelType = 'community-list'
        } else if (msg.includes('画像') || msg.includes('评分')) {
          this.showPortrait()
        } else {
          this.$store.dispatch('chat/sendMessage', {
            type: 'ai',
            content: '收到您的需求。当前版本支持人才信息管理、标签体系、社区管理和人才画像功能。',
          })
        }
        this.scrollChat()
      }, 600)
    },

    viewTalent(id) {
      this.selectedTalentId = id
      this.panelType = 'talent-profile'
      this.panelTitle = '人才详情'
      this.panelSubtitle = '查看人才完整信息'
    },

    editTalent(id) {
      this.selectedTalentId = id
      this.panelType = 'talent-form'
      this.panelTitle = '编辑人才信息'
      this.panelSubtitle = '修改人才基本信息及相关经历'
    },

    createTalent() {
      this.selectedTalentId = null
      this.panelType = 'talent-form'
      this.panelTitle = '新增人才'
      this.panelSubtitle = '填写新人才的基本信息'
    },

    onSaved() {
      this.panelType = 'talent-list'
      this.panelTitle = '人才信息管理'
      this.panelSubtitle = '管理所有人才信息'
    },

    onCancelForm() {
      this.panelType = 'talent-list'
      this.panelTitle = '人才信息管理'
      this.panelSubtitle = '管理所有人才信息'
    },

    scrollChat() {
      this.$nextTick(() => {
        const el = this.$refs.chatMessages
        if (el) el.scrollTop = el.scrollHeight
      })
    },

    formatTime(ts) {
      const d = new Date(ts)
      return d.getHours() + ':' + String(d.getMinutes()).padStart(2, '0')
    },

    // Community
    viewCommunity(id) { this.selectedCommunityId = id; this.$router.push('/') },
    editCommunity(id) { this.selectedCommunityId = id; this.panelType = 'community-form'; this.panelTitle = '编辑社区' },
    createCommunity() { this.selectedCommunityId = null; this.panelType = 'community-form'; this.panelTitle = '新建社区' },
    onCommunitySaved() { this.panelType = 'community-list'; this.panelTitle = '人才社区' },
    async matchCommunity(id) {
      const r = await this.$store.dispatch('community/matchTalents', id)
      this.$store.dispatch('chat/sendMessage', { type: 'ai', content: `匹配完成：找到 ${r.matched_count} 人，新增 ${r.added_count} 人。` })
    },

    // Portrait
    async showPortrait() {
      await this.$store.dispatch('talent/fetchTalents', { page: 1, page_size: 100 })
      const talents = this.$store.state.talent.talents
      const scoreSvc = (await import('@/services/scoreService')).scoreService
      for (const t of talents) {
        try {
          const scores = await scoreSvc.getTalentScores(t.id)
          if (scores.scores.length > 0 && scores.scores.some(s => s.score > 0)) {
            this.$store.dispatch('chat/sendMessage', {
              type: 'ai',
              content: `好的，${scores.talent_name}有完整评分数据，综合 ${scores.overall_score} 分。您可以在人才详情中查看完整的6维度雷达图。`,
            })
            this.panelType = 'talent-list'
            return
          }
        } catch {}
      }
      this.$store.dispatch('chat/sendMessage', { type: 'ai', content: '暂无评分数据，请先为人才录入评分信息。' })
    },
  },
}
</script>
