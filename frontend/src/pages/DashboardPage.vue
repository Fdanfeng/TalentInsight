<template>
  <div class="flex h-screen overflow-hidden">
    <!-- Sidebar -->
    <Sidebar />

    <!-- Main Content -->
    <main class="flex-1 flex flex-col h-full overflow-hidden">
      <div class="flex-1 overflow-hidden flex">
        <!-- Centered Chat (initial state) -->
        <div v-if="!isSplitLayout" class="w-full h-full flex flex-col items-center justify-center bg-gray-50">
          <div class="w-full max-w-3xl space-y-8 text-center px-8">
            <div class="space-y-4">
              <h2 class="text-3xl font-bold tracking-tight">你好，我是AI人才管理助手</h2>
              <p class="text-gray-500">告诉我您的人才信息管理需求，我将为您提供专业的支持和建议</p>
            </div>

            <!-- Chat Input -->
            <div class="w-full border border-gray-200 rounded-2xl overflow-hidden bg-white shadow-lg p-4">
              <textarea
                v-model="chatInput"
                class="w-full mt-3 p-3 text-lg border-0 focus:ring-0 focus:border-0 transition-all outline-none resize-none"
                placeholder="描述您的需求，例如：我想了解人才信息库完整度..."
                rows="2"
                @keydown.enter.exact.prevent="sendMessage"
              ></textarea>
              <div class="flex items-center gap-3">
                <div class="flex gap-2">
                  <button class="px-4 py-1.5 bg-blue-50 text-blue-600 rounded-lg text-sm font-medium">
                    AI人才管理
                  </button>
                </div>
                <div class="flex-1"></div>
                <button
                  class="w-10 h-10 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700 shadow-lg shadow-blue-100 transition-all active:scale-95 flex items-center justify-center"
                  :disabled="!chatInput.trim()"
                  @click="sendMessage"
                >
                  <span>➤</span>
                </button>
              </div>
            </div>

            <!-- Function Cards -->
            <div class="mt-8">
              <div class="flex gap-6 mb-4">
                <h3 class="text-sm font-bold text-gray-700">人才工具</h3>
              </div>
              <div class="grid grid-cols-4 gap-4">
                <div class="flex flex-col items-center text-center cursor-pointer hover:scale-105 transition-transform p-4 bg-white rounded-xl shadow-sm border border-gray-100" @click="$router.push('/chat')">
                  <div class="w-12 h-12 bg-purple-100 rounded-xl flex items-center justify-center mb-2">
                    <span class="text-purple-600 text-xl">👥</span>
                  </div>
                  <h4 class="text-sm font-medium text-gray-700">人才信息</h4>
                  <p class="text-xs text-gray-400 mt-1">人才信息管理</p>
                </div>
                <div class="flex flex-col items-center text-center cursor-pointer hover:scale-105 transition-transform p-4 bg-white rounded-xl shadow-sm border border-gray-100" @click="$router.push('/chat')">
                  <div class="w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center mb-2">
                    <span class="text-blue-600 text-xl">🔍</span>
                  </div>
                  <h4 class="text-sm font-medium text-gray-700">人才搜索</h4>
                  <p class="text-xs text-gray-400 mt-1">智能检索人才</p>
                </div>
                <div class="flex flex-col items-center text-center cursor-pointer hover:scale-105 transition-transform p-4 bg-white rounded-xl shadow-sm border border-gray-100">
                  <div class="w-12 h-12 bg-green-100 rounded-xl flex items-center justify-center mb-2">
                    <span class="text-green-600 text-xl">🤝</span>
                  </div>
                  <h4 class="text-sm font-medium text-gray-700">人才社区</h4>
                  <p class="text-xs text-gray-400 mt-1">高潜人才群组</p>
                </div>
                <div class="flex flex-col items-center text-center cursor-pointer hover:scale-105 transition-transform p-4 bg-white rounded-xl shadow-sm border border-gray-100">
                  <div class="w-12 h-12 bg-red-100 rounded-xl flex items-center justify-center mb-2">
                    <span class="text-red-600 text-xl">📋</span>
                  </div>
                  <h4 class="text-sm font-medium text-gray-700">人才培养</h4>
                  <p class="text-xs text-gray-400 mt-1">战略人才规划</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Split Layout: Chat Sidebar + Main Panel -->
        <template v-else>
          <div class="w-1/3 border-r border-gray-200 flex flex-col bg-white">
            <div class="p-4 border-b border-gray-100 bg-gray-50">
              <h3 class="font-bold">AI 人才管理助手</h3>
              <p class="text-xs text-gray-500">智能对话式人才信息管理</p>
            </div>

            <!-- Chat Messages -->
            <div ref="chatMessages" class="flex-1 overflow-y-auto p-4 space-y-4">
              <div v-for="msg in chatMessages" :key="msg.id">
                <!-- AI Message -->
                <div v-if="msg.type === 'ai'" class="flex items-start gap-3">
                  <div class="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center text-white flex-shrink-0 text-xs">AI</div>
                  <div class="flex-1">
                    <div class="bg-blue-50 rounded-2xl p-3">
                      <p class="text-sm">{{ msg.content }}</p>
                    </div>
                    <p class="text-xs text-gray-400 mt-1">{{ formatTime(msg.timestamp) }}</p>
                  </div>
                </div>
                <!-- User Message -->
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

            <!-- Chat Input (Sidebar) -->
            <div class="p-4 border-t border-gray-100 bg-gray-50">
              <div class="flex flex-wrap gap-2 mb-3">
                <button class="px-3 py-1 bg-gray-200 text-gray-600 rounded-full text-xs hover:bg-gray-300" @click="chatInput = '我想了解现在人才信息库完整度'">了解人才信息库完整度</button>
                <button class="px-3 py-1 bg-gray-200 text-gray-600 rounded-full text-xs hover:bg-gray-300" @click="chatInput = '我想查看现在的标签体系'">查看标签体系</button>
                <button class="px-3 py-1 bg-gray-200 text-gray-600 rounded-full text-xs hover:bg-gray-300" @click="chatInput = '请发送通知：更新个人信息'">发送通知</button>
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
                    class="w-8 h-8 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700 shadow-lg shadow-blue-100 transition-all active:scale-95 flex items-center justify-center"
                    :disabled="!chatInput.trim()"
                    @click="sendMessage"
                  >
                    <span class="text-xs">➤</span>
                  </button>
                </div>
              </div>
            </div>
          </div>

          <!-- Main Panel (Right) -->
          <div class="w-2/3 flex flex-col bg-gray-50">
            <div class="p-4 border-b border-gray-200 bg-white">
              <h3 class="font-bold">{{ mainPanelTitle }}</h3>
              <p class="text-sm text-gray-500">{{ mainPanelSubtitle }}</p>
            </div>
            <div class="flex-1 overflow-y-auto p-6">
              <TalentList v-if="mainPanelType === 'talent-list'" @view="viewTalent" @edit="editTalent" />
              <TalentForm v-else-if="mainPanelType === 'talent-form'" :talent-id="selectedTalentId" @saved="onTalentSaved" @cancel="onTalentSaved" />
              <TalentProfile v-else-if="mainPanelType === 'talent-profile'" :talent-id="selectedTalentId" @edit="editTalent" @back="mainPanelType = 'talent-list'" />
              <TagDimensionList v-else-if="mainPanelType === 'tag-management'" />
              <div v-else-if="mainPanelType === 'notification-center'" class="space-y-3 max-w-3xl mx-auto">
                <div v-if="notifItems.length === 0" class="text-center py-12 text-gray-400">暂无通知</div>
                <div v-for="n in notifItems" :key="n.id" class="bg-white rounded-xl border p-4 cursor-pointer hover:shadow-md" :class="n.is_read ? 'border-gray-200' : 'border-blue-200 bg-blue-50/30'" @click="readNotification(n)">
                  <h4 class="font-bold text-sm">{{ n.title }}</h4>
                  <p class="text-sm text-gray-600 mt-1">{{ n.content }}</p>
                  <p class="text-xs text-gray-400 mt-2">{{ formatTime(n.created_at) }}</p>
                </div>
                <button v-if="unreadNotifCount > 0" class="w-full py-2 bg-blue-600 text-white rounded-lg text-sm font-semibold" @click="markAllNotifications">全部已读</button>
              </div>
              <div v-else-if="mainPanelType === 'file-upload'" class="space-y-6">
                <FileUpload @uploaded="onFileUploaded" />
                <div v-if="fileUploaded" class="bg-green-50 rounded-xl p-4 text-sm text-green-700 text-center">✅ 文件上传成功！</div>
              </div>
              <CompareKanban v-else-if="mainPanelType === 'talent-compare'" />
              <SimilarTalentList v-else-if="mainPanelType === 'talent-similar'" />
              <CommunityList v-else-if="mainPanelType === 'community-list'" @view="viewCommunity" @edit="editCommunity" @create="createCommunity" @members="viewCommunity" @match="matchCommunity" />
              <CommunityForm v-else-if="mainPanelType === 'community-form'" :community-id="selectedCommunityId" @saved="onCommunitySaved" @cancel="mainPanelType = 'community-list'" />
              <div v-else-if="mainPanelType === 'community-members'" class="space-y-4">
                <button class="flex items-center text-sm text-blue-600 font-semibold mb-2" @click="mainPanelType = 'community-list'">← 返回社区列表</button>
                <div class="bg-white rounded-2xl border border-gray-200 p-6" v-if="communityDetail">
                  <h4 class="font-bold text-lg mb-1">{{ communityDetail.name }}</h4>
                  <p class="text-sm text-gray-500 mb-4">{{ communityDetail.description }}</p>
                  <div class="grid grid-cols-3 gap-3 mb-6">
                    <div class="bg-blue-50 rounded-xl p-3 text-center"><p class="text-xl font-bold">{{ communityDetail.member_count }}</p><p class="text-[10px] text-gray-500">成员总数</p></div>
                    <div class="bg-green-50 rounded-xl p-3 text-center"><p class="text-xl font-bold">{{ communityDetail.avg_score || '-' }}</p><p class="text-[10px] text-gray-500">平均分</p></div>
                    <div class="bg-amber-50 rounded-xl p-3 text-center"><p class="text-xl font-bold">{{ communityDetail.members?.length || 0 }}</p><p class="text-[10px] text-gray-500">已加载</p></div>
                  </div>
                  <div class="flex items-center justify-between mb-3">
                    <h5 class="font-bold text-sm">社区成员</h5>
                    <button class="px-4 py-1.5 bg-blue-600 text-white rounded-lg text-xs font-semibold" @click="showAddMember = true">+ 添加成员</button>
                  </div>
                  <div v-if="showAddMember" class="bg-blue-50/50 rounded-xl p-4 mb-4 border border-blue-100">
                    <p class="text-sm font-semibold mb-2">选择要添加的人才</p>
                    <div class="flex gap-2">
                      <select v-model="selectedTalentToAdd" class="flex-1 px-3 py-2 border border-gray-200 rounded-lg text-sm outline-none">
                        <option value="">-- 选择人才 --</option>
                        <option v-for="t in allTalentsForSelect" :key="t.id" :value="t.id">{{ t.name }} - {{ t.department }}</option>
                      </select>
                      <button class="px-4 py-2 bg-blue-600 text-white rounded-lg text-xs font-semibold" @click="doAddMember">确定</button>
                      <button class="px-4 py-2 bg-white border rounded-lg text-xs" @click="showAddMember = false">取消</button>
                    </div>
                  </div>
                  <div v-if="!communityDetail.members || communityDetail.members.length === 0" class="text-center py-8 text-gray-400 text-sm">暂无成员</div>
                  <div v-for="m in communityDetail.members" :key="m.id" class="flex items-center gap-3 py-3 border-b border-gray-100 last:border-0">
                    <div class="w-10 h-10 rounded-lg bg-gradient-to-br from-blue-400 to-blue-600 flex items-center justify-center text-white font-bold text-sm flex-shrink-0">{{ m.talent_name.charAt(0) }}</div>
                    <div class="flex-1 min-w-0">
                      <p class="text-sm font-semibold truncate">{{ m.talent_name }}</p>
                      <p class="text-xs text-gray-400">{{ m.talent_department || '-' }} · {{ m.talent_position || '-' }}</p>
                    </div>
                    <span class="text-xs text-gray-400" :class="m.join_reason === 'auto_match' ? 'text-green-600' : ''">{{ m.join_reason === 'auto_match' ? '自动匹配' : '手动添加' }}</span>
                    <button class="text-red-400 hover:text-red-600 text-xs" @click="doRemoveMember(m.talent_id)">移除</button>
                  </div>
                </div>
              </div>
              <div v-else-if="mainPanelType === 'talent-portrait'" class="space-y-6">
                <div class="bg-white rounded-2xl border border-gray-200 p-6">
                  <h4 class="font-bold text-lg mb-1">{{ portraitData.talent_name }} 人才画像</h4>
                  <p class="text-sm text-gray-500 mb-6">6维度能力评分 · 综合 {{ portraitData.overall_score }} 分</p>
                  <div class="grid grid-cols-2 gap-6">
                    <div>
                      <RadarChart v-if="portraitData.labels.length" :labels="portraitData.labels" :data="portraitData.values" :name="portraitData.talent_name" :height="320" />
                    </div>
                    <div class="space-y-3">
                      <div v-for="(d, i) in portraitData.labels" :key="d" class="flex items-center gap-2">
                        <span class="w-20 text-xs text-gray-500 truncate">{{ d }}</span>
                        <div class="flex-1 bg-gray-200 rounded-full h-2">
                          <div class="bg-blue-600 h-2 rounded-full" :style="{ width: portraitData.values[i] + '%' }"></div>
                        </div>
                        <span class="text-xs font-bold w-8 text-right">{{ portraitData.values[i] }}</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              <div v-else class="flex items-center justify-center h-full text-gray-400">
                <div class="text-center">
                  <span class="text-6xl mb-6">💬</span>
                  <h4 class="text-xl font-bold mb-2">欢迎使用人才信息管理AI助手</h4>
                  <p class="text-gray-500">请在左侧输入您的需求，AI助手将为您提供专业的人才信息管理支持</p>
                </div>
              </div>
            </div>
          </div>
        </template>
      </div>
    </main>
  </div>
</template>

<script>
import Sidebar from '@/components/common/Sidebar.vue'
import TalentList from '@/components/talent/TalentList.vue'
import TalentForm from '@/components/talent/TalentForm.vue'
import TalentProfile from '@/components/talent/TalentProfile.vue'
import TagDimensionList from '@/components/tag/TagDimensionList.vue'
import FileUpload from '@/components/file/FileUpload.vue'
import CommunityList from '@/components/community/CommunityList.vue'
import CommunityForm from '@/components/community/CommunityForm.vue'
import RadarChart from '@/components/talent/RadarChart.vue'
import CompareKanban from '@/components/search/CompareKanban.vue'
import SimilarTalentList from '@/components/search/SimilarTalentList.vue'

export default {
  name: 'DashboardPage',
  components: { Sidebar, TalentList, TalentForm, TalentProfile, TagDimensionList, FileUpload, CommunityList, CommunityForm, RadarChart, CompareKanban, SimilarTalentList },
  data() {
    return {
      chatInput: '',
      isSplitLayout: false,
      mainPanelTitle: '主页面',
      mainPanelSubtitle: '请在左侧输入您的需求',
      mainPanelType: 'welcome',
      selectedTalentId: null,
      selectedCommunityId: null,
      fileUploaded: false,
      notifItems: [],
      unreadNotifCount: 0,
      portraitData: { labels: [], values: [], talent_name: '', overall_score: 0 },
      communityDetail: null,
      showAddMember: false,
      selectedTalentToAdd: '',
      allTalentsForSelect: [],
    }
  },
  computed: {
    chatMessages() {
      return this.$store.state.chat.messages
    },
  },
  methods: {
    async sendMessage() {
      const msg = this.chatInput.trim()
      if (!msg) return

      this.$store.dispatch('chat/sendMessage', { type: 'user', content: msg })
      this.chatInput = ''
      if (!this.isSplitLayout) this.isSplitLayout = true

      this.$store.dispatch('chat/setProcessing', true)
      try {
        const { chatService } = await import('@/services/chatService')
        const result = await chatService.sendMessage(msg)
        this.$store.dispatch('chat/sendMessage', { type: 'ai', content: result.ai_message || '好的，我来帮您处理。' })
        this.routeByIntent(result.intent, result.parameters || {}, msg)
      } catch {
        // Fall back to keyword matching
        this.$store.dispatch('chat/sendMessage', { type: 'ai', content: '好的，我来帮您处理。' })
        this.routeByIntent(this.legacyDetect(msg), {}, msg)
      } finally {
        this.$store.dispatch('chat/setProcessing', false)
      }
    },

    legacyDetect(msg) {
      if (msg.includes('标签')) return 'tag_system_view'
      if (msg.includes('通知')) return 'send_notification'
      if (msg.includes('社区')) return 'community_manage'
      if (msg.includes('文件') || msg.includes('上传')) return 'file_import'
      if (msg.includes('画像') || msg.includes('评分')) return 'talent_portrait'
      if (msg.includes('搜索') || msg.includes('对比') || msg.includes('推荐')) return 'talent_search'
      return 'talent_list'
    },

    routeByIntent(intent, params, msg) {
      const routes = {
        talent_list: () => { this.mainPanelTitle = '人才信息管理'; this.mainPanelSubtitle = '管理所有人才信息'; this.mainPanelType = 'talent-list' },
        talent_view: () => { this.mainPanelTitle = '人才详情'; this.mainPanelSubtitle = '查看人才信息'; this.mainPanelType = 'talent-list' },
        talent_edit: () => { this.mainPanelTitle = '编辑人才'; this.mainPanelSubtitle = '修改人才基本信息'; this.mainPanelType = 'talent-list' },
        talent_create: () => { this.mainPanelTitle = '新增人才'; this.mainPanelSubtitle = '创建新人才'; this.mainPanelType = 'talent-list' },
        completeness_overview: () => { this.mainPanelTitle = '完整度概览'; this.mainPanelSubtitle = '人才库健康度'; this.mainPanelType = 'talent-list' },
        tag_system_view: () => { this.mainPanelTitle = '标签体系'; this.mainPanelSubtitle = '标签维度与标签库'; this.mainPanelType = 'tag-management'; this.$store.dispatch('tag/fetchDimensions') },
        tag_system_edit: () => { this.mainPanelTitle = '标签体系'; this.mainPanelSubtitle = '编辑标签体系'; this.mainPanelType = 'tag-management'; this.$store.dispatch('tag/fetchDimensions') },
        send_notification: () => { this.loadNotifications(); this.mainPanelTitle = '通知中心'; this.mainPanelSubtitle = '系统通知'; this.mainPanelType = 'notification-center' },
        file_import: () => { this.mainPanelTitle = '文件管理'; this.mainPanelSubtitle = '上传和管理文件'; this.mainPanelType = 'file-upload'; this.fileUploaded = false },
        talent_search: () => { this.mainPanelTitle = '人才搜索'; this.mainPanelSubtitle = '智能人才检索'; this.mainPanelType = 'talent-search' },
        talent_compare: () => { this.mainPanelTitle = '人才对比'; this.mainPanelSubtitle = '对比分析'; this.mainPanelType = 'talent-compare' },
        similar_recommend: () => { this.mainPanelTitle = '相似推荐'; this.mainPanelSubtitle = '相似人才推荐'; this.mainPanelType = 'talent-similar' },
        talent_portrait: () => { this.loadPortraitForFirstTalent(); return },
        community_manage: () => { this.mainPanelTitle = '人才社区'; this.mainPanelSubtitle = '社区管理'; this.mainPanelType = 'community-list' },
        community_create: () => { this.mainPanelTitle = '新建社区'; this.mainPanelSubtitle = '创建人才社区'; this.mainPanelType = 'community-list' },
      }
      const handler = routes[intent]
      if (handler) handler()
      else routes.talent_list()

      this.$nextTick(() => {
        const el = this.$refs.chatMessages
        if (el) el.scrollTop = el.scrollHeight
      })
    },

    onTalentSaved() {
      this.mainPanelType = 'talent-list'
    },

    viewTalent(id) {
      this.selectedTalentId = id
      this.mainPanelType = 'talent-profile'
      this.mainPanelTitle = '人才详情'
      this.mainPanelSubtitle = '查看人才完整信息'
      this.$store.dispatch('talent/fetchTalentDetail', id)
    },
    editTalent(id) {
      this.selectedTalentId = id
      this.mainPanelType = 'talent-form'
      this.mainPanelTitle = '编辑人才'
      this.mainPanelSubtitle = '修改人才基本信息'
    },

    async loadNotifications() {
      const data = await this.$store.dispatch('notification/fetchNotifications', { page_size: 50 })
      this.notifItems = data?.items || []
      this.unreadNotifCount = this.$store.state.notification.unreadCount
    },
    async readNotification(notif) {
      if (!notif.is_read) {
        await this.$store.dispatch('notification/markAsRead', notif.id)
        this.unreadNotifCount = Math.max(0, this.unreadNotifCount - 1)
      }
    },
    async markAllNotifications() {
      await this.$store.dispatch('notification/markAllRead')
      this.unreadNotifCount = 0
    },

    onFileUploaded() {
      this.fileUploaded = true
    },

    // Community
    async viewCommunity(id) {
      this.selectedCommunityId = id
      this.communityDetail = await this.$store.dispatch('community/fetchDetail', id)
      this.mainPanelType = 'community-members'
      // Load all talents for add-member selector
      await this.$store.dispatch('talent/fetchTalents', { page: 1, page_size: 100 })
      this.allTalentsForSelect = this.$store.state.talent.talents
    },
    editCommunity(id) { this.selectedCommunityId = id; this.mainPanelType = 'community-form' },
    createCommunity() { this.selectedCommunityId = null; this.mainPanelType = 'community-form' },
    onCommunitySaved() { this.mainPanelType = 'community-list' },
    async matchCommunity(id) {
      const r = await this.$store.dispatch('community/matchTalents', id)
      this.$store.dispatch('chat/sendMessage', { type: 'ai', content: `匹配完成：找到 ${r.matched_count} 人，新增 ${r.added_count} 人，已有 ${r.already_members} 人。` })
      // Refresh detail
      this.communityDetail = await this.$store.dispatch('community/fetchDetail', id)
    },
    async doAddMember() {
      if (!this.selectedTalentToAdd) return
      await this.$store.dispatch('community/addMembers', { id: this.selectedCommunityId, talentIds: [this.selectedTalentToAdd] })
      this.showAddMember = false
      this.selectedTalentToAdd = ''
      this.communityDetail = await this.$store.dispatch('community/fetchDetail', this.selectedCommunityId)
    },
    async doRemoveMember(talentId) {
      await this.$store.dispatch('community/removeMember', { id: this.selectedCommunityId, talentId })
      this.communityDetail = await this.$store.dispatch('community/fetchDetail', this.selectedCommunityId)
    },

    // Portrait
    async loadPortraitForFirstTalent() {
      // Fetch all talents, find first one with scores
      await this.$store.dispatch('talent/fetchTalents', { page: 1, page_size: 100 })
      const talents = this.$store.state.talent.talents
      if (talents.length === 0) {
        this.$store.dispatch('chat/sendMessage', { type: 'ai', content: '暂无人才数据，请先录入人才信息。' })
        return
      }
      let found = false
      const scoreSvc = (await import('@/services/scoreService')).scoreService
      for (const t of talents) {
        try {
          const radar = await scoreSvc.getRadarData(t.id)
          const scores = await scoreSvc.getTalentScores(t.id)
          if (scores.scores.length > 0 && scores.scores.some(s => s.score > 0)) {
            this.portraitData = {
              labels: radar.dimensions,
              values: radar.values,
              talent_name: radar.talent_name,
              overall_score: scores.overall_score,
            }
            this.mainPanelType = 'talent-portrait'
            this.mainPanelTitle = '人才画像'
            this.mainPanelSubtitle = radar.talent_name + ' · 6维度能力评分'
            this.$store.dispatch('chat/sendMessage', {
              type: 'ai',
              content: `好的，已为您展示${radar.talent_name}的人才画像。综合评分 ${scores.overall_score} 分。`,
            })
            found = true
            break
          }
        } catch { /* skip talents without scores */ }
      }
      if (!found) {
        this.$store.dispatch('chat/sendMessage', { type: 'ai', content: '暂无评分数据，请先为人才录入评分信息。' })
      }
    },

    formatTime(ts) {
      const d = new Date(ts)
      return d.getHours() + ':' + String(d.getMinutes()).padStart(2, '0')
    },
  },
}
</script>
