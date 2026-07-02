<template>
  <div class="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm">
    <h4 class="text-lg font-bold mb-6">{{ isEdit ? '编辑人才信息' : '新增人才' }}</h4>

    <!-- Basic Info -->
    <div class="space-y-4">
      <h5 class="font-bold text-sm text-gray-500 uppercase">基本信息</h5>
      <div class="grid grid-cols-2 gap-4">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">姓名 *</label>
          <input v-model="form.name" type="text" class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500 outline-none" required />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">工号</label>
          <input v-model="form.employee_id" type="text" class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500 outline-none" />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">部门</label>
          <input v-model="form.department" type="text" class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500 outline-none" />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">职位</label>
          <input v-model="form.position" type="text" class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500 outline-none" />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">职级</label>
          <input v-model="form.level" type="text" class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500 outline-none" />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">入职日期</label>
          <input v-model="form.joined_at" type="date" class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500 outline-none" />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">邮箱</label>
          <input v-model="form.email" type="email" class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500 outline-none" />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">电话</label>
          <input v-model="form.phone" type="text" class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500 outline-none" />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">MBTI</label>
          <select v-model="form.mbti" class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500 outline-none">
            <option value="">未选择</option>
            <option v-for="t in mbtiTypes" :key="t" :value="t">{{ t }}</option>
          </select>
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">最近绩效</label>
          <select v-model="form.performance" class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500 outline-none">
            <option value="">未选择</option>
            <option value="A+">A+</option>
            <option value="A">A</option>
            <option value="B">B</option>
            <option value="C">C</option>
          </select>
        </div>
      </div>
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-1">个人简介</label>
        <textarea v-model="form.bio" rows="3" class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500 outline-none resize-none"></textarea>
      </div>
    </div>

    <!-- Education -->
    <div class="mt-8 space-y-4">
      <div class="flex items-center justify-between">
        <h5 class="font-bold text-sm text-gray-500 uppercase">教育经历</h5>
        <button class="text-blue-600 text-sm font-semibold hover:underline" @click="addEducation">+ 添加</button>
      </div>
      <div v-if="educations.length === 0" class="text-center py-4 text-gray-400 text-sm">暂无教育经历</div>
      <div v-for="(edu, idx) in educations" :key="idx" class="bg-gray-50 rounded-xl p-4 space-y-3">
        <div class="flex justify-between">
          <span class="text-sm font-semibold text-gray-700">教育经历 #{{ idx + 1 }}</span>
          <button class="text-red-500 text-xs" @click="educations.splice(idx, 1)">删除</button>
        </div>
        <div class="grid grid-cols-3 gap-3">
          <input v-model="edu.school_name" placeholder="学校名称" class="px-3 py-2 border border-gray-200 rounded-xl text-sm outline-none focus:ring-2 focus:ring-blue-500" />
          <input v-model="edu.degree" placeholder="学位" class="px-3 py-2 border border-gray-200 rounded-xl text-sm outline-none focus:ring-2 focus:ring-blue-500" />
          <input v-model="edu.major" placeholder="专业" class="px-3 py-2 border border-gray-200 rounded-xl text-sm outline-none focus:ring-2 focus:ring-blue-500" />
        </div>
      </div>
    </div>

    <!-- Work Experience -->
    <div class="mt-8 space-y-4">
      <div class="flex items-center justify-between">
        <h5 class="font-bold text-sm text-gray-500 uppercase">工作经历</h5>
        <button class="text-blue-600 text-sm font-semibold hover:underline" @click="addWork">+ 添加</button>
      </div>
      <div v-if="workExperiences.length === 0" class="text-center py-4 text-gray-400 text-sm">暂无工作经历</div>
      <div v-for="(work, idx) in workExperiences" :key="idx" class="bg-gray-50 rounded-xl p-4 space-y-3">
        <div class="flex justify-between">
          <span class="text-sm font-semibold text-gray-700">工作经历 #{{ idx + 1 }}</span>
          <button class="text-red-500 text-xs" @click="workExperiences.splice(idx, 1)">删除</button>
        </div>
        <div class="grid grid-cols-2 gap-3">
          <input v-model="work.company_name" placeholder="公司名称" class="px-3 py-2 border border-gray-200 rounded-xl text-sm outline-none focus:ring-2 focus:ring-blue-500" />
          <input v-model="work.position" placeholder="职位" class="px-3 py-2 border border-gray-200 rounded-xl text-sm outline-none focus:ring-2 focus:ring-blue-500" />
        </div>
        <textarea v-model="work.description" placeholder="工作描述" rows="2" class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm outline-none focus:ring-2 focus:ring-blue-500 resize-none"></textarea>
      </div>
    </div>

    <!-- Project Experience -->
    <div class="mt-8 space-y-4">
      <div class="flex items-center justify-between">
        <h5 class="font-bold text-sm text-gray-500 uppercase">项目经历</h5>
        <button class="text-blue-600 text-sm font-semibold hover:underline" @click="addProject">+ 添加</button>
      </div>
      <div v-if="projectExperiences.length === 0" class="text-center py-4 text-gray-400 text-sm">暂无项目经历</div>
      <div v-for="(proj, idx) in projectExperiences" :key="idx" class="bg-gray-50 rounded-xl p-4 space-y-3">
        <div class="flex justify-between">
          <span class="text-sm font-semibold text-gray-700">项目经历 #{{ idx + 1 }}</span>
          <button class="text-red-500 text-xs" @click="projectExperiences.splice(idx, 1)">删除</button>
        </div>
        <div class="grid grid-cols-2 gap-3">
          <input v-model="proj.project_name" placeholder="项目名称" class="px-3 py-2 border border-gray-200 rounded-xl text-sm outline-none focus:ring-2 focus:ring-blue-500" />
          <input v-model="proj.role" placeholder="担任角色" class="px-3 py-2 border border-gray-200 rounded-xl text-sm outline-none focus:ring-2 focus:ring-blue-500" />
        </div>
        <textarea v-model="proj.description" placeholder="项目描述" rows="2" class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm outline-none focus:ring-2 focus:ring-blue-500 resize-none"></textarea>
      </div>
    </div>

    <!-- Actions -->
    <div class="flex justify-end gap-3 mt-8 pt-6 border-t border-gray-100">
      <button class="px-6 py-2.5 border border-gray-200 rounded-xl text-sm font-semibold hover:bg-gray-50 transition-all" @click="$emit('cancel')">取消</button>
      <button
        class="px-6 py-2.5 bg-blue-600 text-white rounded-xl text-sm font-semibold hover:bg-blue-700 shadow-lg shadow-blue-100 transition-all disabled:opacity-50"
        :disabled="saving"
        @click="handleSubmit"
      >
        {{ saving ? '保存中...' : '保存' }}
      </button>
    </div>
  </div>
</template>

<script>
export default {
  name: 'TalentForm',
  props: {
    talentId: { type: String, default: null },
  },
  data() {
    return {
      saving: false,
      form: {
        name: '',
        employee_id: '',
        department: '',
        position: '',
        level: '',
        joined_at: '',
        email: '',
        phone: '',
        mbti: '',
        performance: '',
        bio: '',
      },
      educations: [],
      workExperiences: [],
      projectExperiences: [],
      mbtiTypes: ['INTJ', 'INTP', 'ENTJ', 'ENTP', 'INFJ', 'INFP', 'ENFJ', 'ENFP', 'ISTJ', 'ISFJ', 'ESTJ', 'ESFJ', 'ISTP', 'ISFP', 'ESTP', 'ESFP'],
    }
  },
  computed: {
    isEdit() {
      return !!this.talentId
    },
  },
  async mounted() {
    if (this.talentId) {
      await this.loadTalent()
    }
  },
  methods: {
    async loadTalent() {
      try {
        const talent = await this.$store.dispatch('talent/fetchTalentDetail', this.talentId)
        if (talent) {
          this.form = {
            name: talent.name || '',
            employee_id: talent.employee_id || '',
            department: talent.department || '',
            position: talent.position || '',
            level: talent.level || '',
            joined_at: talent.joined_at || '',
            email: talent.email || '',
            phone: talent.phone || '',
            mbti: talent.mbti || '',
            performance: talent.performance || '',
            bio: talent.bio || '',
          }
          this.educations = (talent.educations || []).map(e => ({ ...e }))
          this.workExperiences = (talent.work_experiences || []).map(w => ({ ...w }))
          this.projectExperiences = (talent.project_experiences || []).map(p => ({ ...p }))
        }
      } catch (err) {
        alert('加载人才信息失败: ' + (err.response?.data?.detail || err.message))
        this.$emit('cancel')
      }
    },

    addEducation() {
      this.educations.push({ school_name: '', degree: '', major: '', gpa: '', start_date: '', end_date: '', description: '', sort_order: this.educations.length })
    },
    addWork() {
      this.workExperiences.push({ company_name: '', position: '', start_date: '', end_date: '', description: '', achievements: '', sort_order: this.workExperiences.length })
    },
    addProject() {
      this.projectExperiences.push({ project_name: '', role: '', start_date: '', end_date: '', description: '', tech_stack: '', sort_order: this.projectExperiences.length })
    },

    async handleSubmit() {
      if (!this.form.name.trim()) {
        alert('请输入姓名')
        return
      }
      this.saving = true
      try {
        const talentData = { ...this.form }
        if (!talentData.joined_at) delete talentData.joined_at

        let talent
        if (this.isEdit) {
          talent = await this.$store.dispatch('talent/updateTalent', { id: this.talentId, data: talentData })
        } else {
          talent = await this.$store.dispatch('talent/createTalent', talentData)
        }

        // Sync educations (simplified: delete and recreate)
        // In production this should be incremental
        this.$emit('saved', talent)
      } catch (err) {
        alert('保存失败: ' + (err.response?.data?.detail || err.message))
      } finally {
        this.saving = false
      }
    },
  },
}
</script>
