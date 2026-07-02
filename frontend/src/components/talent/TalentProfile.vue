<template>
  <div>
    <!-- Back Button -->
    <button class="flex items-center text-sm text-blue-600 hover:gap-2 transition-all gap-1 font-semibold mb-4" @click="$emit('back')">
      ← 返回列表
    </button>

    <!-- Loading -->
    <div v-if="loading" class="flex justify-center py-12">
      <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
    </div>

    <template v-else-if="talent">
      <!-- Profile Header -->
      <div class="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm mb-6">
        <div class="flex items-center gap-6">
          <div class="w-24 h-24 rounded-2xl bg-gradient-to-br from-blue-400 to-blue-600 flex items-center justify-center text-white font-bold text-4xl flex-shrink-0">
            {{ talent.name.charAt(0) }}
          </div>
          <div class="flex-1">
            <h4 class="text-2xl font-bold">{{ talent.name }}</h4>
            <p class="text-sm text-gray-500">{{ talent.department || '未分配部门' }} · {{ talent.position || '未设置职位' }}</p>
            <div class="flex gap-2 mt-3">
              <span v-if="talent.performance" class="px-3 py-1 bg-green-100 text-green-700 rounded-full text-xs font-bold">{{ talent.performance }}</span>
              <span v-if="talent.mbti" class="px-3 py-1 bg-purple-100 text-purple-700 rounded-full text-xs font-bold">{{ talent.mbti }}</span>
              <span v-if="talent.level" class="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-xs font-bold">{{ talent.level }}</span>
            </div>
          </div>
          <button
            class="px-4 py-2 bg-blue-600 text-white rounded-xl text-sm font-semibold hover:bg-blue-700 shadow-lg shadow-blue-100 transition-all"
            @click="$emit('edit', talent.id)"
          >
            编辑
          </button>
        </div>

        <!-- Basic Info Grid -->
        <div class="grid grid-cols-3 gap-4 mt-6 pt-6 border-t border-gray-100">
          <div class="text-sm">
            <span class="text-gray-400">邮箱</span>
            <p class="font-medium">{{ talent.email || '-' }}</p>
          </div>
          <div class="text-sm">
            <span class="text-gray-400">电话</span>
            <p class="font-medium">{{ talent.phone || '-' }}</p>
          </div>
          <div class="text-sm">
            <span class="text-gray-400">工号</span>
            <p class="font-medium">{{ talent.employee_id || '-' }}</p>
          </div>
          <div class="text-sm">
            <span class="text-gray-400">入职日期</span>
            <p class="font-medium">{{ talent.joined_at || '-' }}</p>
          </div>
          <div class="text-sm">
            <span class="text-gray-400">MBTI类型</span>
            <p class="font-medium">{{ talent.mbti || '-' }}</p>
          </div>
          <div class="text-sm">
            <span class="text-gray-400">最近绩效</span>
            <p class="font-medium">{{ talent.performance || '-' }}</p>
          </div>
        </div>
        <div v-if="talent.bio" class="mt-4 pt-4 border-t border-gray-100">
          <span class="text-sm text-gray-400">个人简介</span>
          <p class="text-sm mt-1">{{ talent.bio }}</p>
        </div>
        <!-- Tags -->
        <div class="mt-4 pt-4 border-t border-gray-100">
          <div class="flex items-center justify-between mb-2">
            <span class="text-sm text-gray-400">能力标签</span>
          </div>
          <div v-if="talentTags.length > 0" class="flex flex-wrap gap-2">
            <span v-for="tt in talentTags" :key="tt.id" class="px-2.5 py-1 bg-blue-50 text-blue-600 rounded-lg text-xs font-semibold">{{ tt.tag?.name || tt.tag_id }}</span>
          </div>
          <p v-else class="text-xs text-gray-400">暂未标记任何标签</p>
        </div>
      </div>

      <!-- Education -->
      <div class="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm mb-4">
        <h5 class="font-bold mb-4 flex items-center gap-2">
          <span class="text-blue-600">🎓</span> 教育经历
        </h5>
        <div v-if="!talent.educations || talent.educations.length === 0" class="text-center py-4 text-gray-400 text-sm">暂无</div>
        <div v-for="edu in talent.educations" :key="edu.id" class="bg-gray-50 rounded-xl p-4 mb-3">
          <div class="flex justify-between items-start">
            <h6 class="font-bold">{{ edu.school_name }}</h6>
            <span class="text-xs text-gray-500">{{ edu.start_date }} ~ {{ edu.end_date }}</span>
          </div>
          <p class="text-sm text-gray-600">{{ edu.degree }} · {{ edu.major }}</p>
          <p v-if="edu.gpa" class="text-sm text-gray-600">GPA: {{ edu.gpa }}</p>
          <p v-if="edu.description" class="text-xs text-gray-500 mt-1">{{ edu.description }}</p>
        </div>
      </div>

      <!-- Work Experience -->
      <div class="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm mb-4">
        <h5 class="font-bold mb-4 flex items-center gap-2">
          <span class="text-blue-600">💼</span> 工作经历
        </h5>
        <div v-if="!talent.work_experiences || talent.work_experiences.length === 0" class="text-center py-4 text-gray-400 text-sm">暂无</div>
        <div v-for="work in talent.work_experiences" :key="work.id" class="bg-gray-50 rounded-xl p-4 mb-3">
          <div class="flex justify-between items-start">
            <h6 class="font-bold">{{ work.company_name }}</h6>
            <span class="text-xs text-gray-500">{{ work.start_date }} ~ {{ work.end_date }}</span>
          </div>
          <p class="text-sm text-gray-600">{{ work.position }}</p>
          <p v-if="work.description" class="text-xs text-gray-500 mt-1">{{ work.description }}</p>
        </div>
      </div>

      <!-- Project Experience -->
      <div class="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm">
        <h5 class="font-bold mb-4 flex items-center gap-2">
          <span class="text-blue-600">🚀</span> 项目经历
        </h5>
        <div v-if="!talent.project_experiences || talent.project_experiences.length === 0" class="text-center py-4 text-gray-400 text-sm">暂无</div>
        <div v-for="proj in talent.project_experiences" :key="proj.id" class="bg-gray-50 rounded-xl p-4 mb-3">
          <div class="flex justify-between items-start">
            <h6 class="font-bold">{{ proj.project_name }}</h6>
            <span class="text-xs text-gray-500">{{ proj.start_date }} ~ {{ proj.end_date }}</span>
          </div>
          <p class="text-sm text-gray-600">{{ proj.role }}</p>
          <p v-if="proj.description" class="text-xs text-gray-500 mt-1">{{ proj.description }}</p>
          <p v-if="proj.tech_stack" class="text-xs text-blue-600 mt-1">技术栈: {{ proj.tech_stack }}</p>
        </div>
      </div>

      <!-- Scores -->
      <div v-if="talentScores && talentScores.scores.length" class="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm">
        <h5 class="font-bold mb-4 flex items-center gap-2">
          <span class="text-blue-600">📊</span> 能力评分 · 综合 {{ talentScores.overall_score }} 分
        </h5>
        <div class="grid grid-cols-2 gap-4">
          <RadarChart :labels="scoreLabels" :data="scoreValues" :name="talent.name" :height="250" />
          <div class="space-y-2">
            <div v-for="(d, i) in scoreLabels" :key="d" class="flex items-center gap-2">
              <span class="w-16 text-xs text-gray-500 truncate">{{ d }}</span>
              <div class="flex-1 bg-gray-200 rounded-full h-2">
                <div class="bg-blue-600 h-2 rounded-full" :style="{ width: scoreValues[i] + '%' }"></div>
              </div>
              <span class="text-xs font-bold w-8 text-right">{{ scoreValues[i] }}</span>
            </div>
          </div>
        </div>
      </div>
    </template>

    <div v-else class="text-center py-12 text-gray-400">人才数据不存在</div>
  </div>
</template>

<script>
import RadarChart from '@/components/talent/RadarChart.vue'

export default {
  name: 'TalentProfile',
  components: { RadarChart },
  props: {
    talentId: { type: String, required: true },
  },
  data() {
    return {
      loading: false,
      talentScores: null,
    }
  },
  computed: {
    talent() { return this.$store.state.talent.currentTalent },
    talentTags() { return this.$store.state.tag.talentTags },
    scoreLabels() { return this.talentScores?.scores?.map(s => s.dimension_name) || [] },
    scoreValues() { return this.talentScores?.scores?.map(s => s.score) || [] },
  },
  async mounted() {
    this.loading = true
    try {
      await this.$store.dispatch('talent/fetchTalentDetail', this.talentId)
      await this.$store.dispatch('tag/fetchTalentTags', this.talentId)
      const svc = (await import('@/services/scoreService')).scoreService
      this.talentScores = await svc.getTalentScores(this.talentId)
    } catch (err) {
      console.error('Failed to load talent:', err)
      this.talentScores = null
    } finally {
      this.loading = false
    }
  },
}
</script>
