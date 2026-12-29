<template>
  <div class="problem-edit">
    <div class="page-head">
      <el-button class="back-btn" @click="goBack">返回</el-button>
      <el-button
        v-if="canEdit"
        type="primary"
        class="toolbar-btn"
        :loading="saving"
        @click="submit"
      >
        保存
      </el-button>
    </div>

    <div class="card" v-loading="loading">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="96px">
        <div class="section-title">基本信息</div>
        <div class="form-grid">
          <el-form-item label="显示 ID" prop="_id">
            <el-input v-model="form._id" placeholder="如 1001，需唯一" />
          </el-form-item>
          <el-form-item label="标题" prop="title">
            <el-input v-model="form.title" maxlength="120" placeholder="请输入题目标题" />
          </el-form-item>
          <el-form-item label="难度">
            <el-select v-model="form.difficulty">
              <el-option label="简单" value="1" />
              <el-option label="中等" value="2" />
              <el-option label="困难" value="3" />
            </el-select>
          </el-form-item>
          <el-form-item label="模式">
            <el-select v-model="form.mode">
              <el-option label="OI" value="OI" />
              <el-option label="ACM" value="ACM" />
            </el-select>
          </el-form-item>
          <el-form-item label="来源">
            <el-input v-model="form.source" maxlength="120" placeholder="如 洛谷 P1001" />
          </el-form-item>
          <el-form-item label="状态">
            <el-checkbox v-model="form.visible">前台可见</el-checkbox>
            <el-checkbox v-model="form.is_public">公开题目</el-checkbox>
          </el-form-item>
        </div>

        <el-form-item label="标签">
          <div class="tag-row">
            <el-select
              v-model="form.tag_ids"
              class="tag-select"
              multiple
              filterable
              placeholder="选择标签"
            >
              <el-option v-for="tag in tags" :key="tag.id" :label="tag.name" :value="tag.id" />
            </el-select>
            <el-input
              v-model="newTagName"
              class="tag-input"
              maxlength="50"
              placeholder="新标签名称"
              @keyup.enter="addTag"
            />
            <el-button class="small-btn" :loading="tagSaving" @click="addTag">新增标签</el-button>
          </div>
        </el-form-item>

        <div class="section-title">语言与限制</div>
        <el-form-item label="支持语言" prop="languages">
          <div class="lang-table">
            <div class="lang-row lang-head">
              <span>启用</span>
              <span>语言</span>
              <span>时间限制（ms）</span>
              <span>内存限制（MB）</span>
            </div>
            <div v-for="lang in languageOptions" :key="lang.value" class="lang-row">
              <el-checkbox
                :model-value="isLangEnabled(lang.value)"
                @change="(value) => toggleLanguage(lang.value, value)"
              />
              <span class="lang-name">{{ lang.label }}</span>
              <el-input
                v-model="limits[lang.value].time"
                :disabled="!isLangEnabled(lang.value)"
                placeholder="1000"
              />
              <el-input
                v-model="limits[lang.value].memory"
                :disabled="!isLangEnabled(lang.value)"
                placeholder="256"
              />
            </div>
          </div>
        </el-form-item>

        <div class="section-title">题目描述</div>
        <el-form-item label="描述" prop="description">
          <RichEditor v-model="form.description" />
        </el-form-item>

        <div class="section-title">
          示例
          <el-button text class="inline-add" @click="addSample">+ 添加示例</el-button>
        </div>
        <div v-if="!form.samples.length" class="empty-tip">暂无示例，可点击“添加示例”补充</div>
        <div v-for="(sample, index) in form.samples" :key="index" class="sample-item">
          <div class="sample-head">
            <span>示例 {{ index + 1 }}</span>
            <el-button text class="remove-sample" @click="removeSample(index)">删除</el-button>
          </div>
          <div class="sample-body">
            <el-input v-model="sample.input" type="textarea" :rows="3" placeholder="输入示例" />
            <el-input v-model="sample.output" type="textarea" :rows="3" placeholder="输出示例" />
          </div>
        </div>

        <div class="section-title">提示</div>
        <el-form-item label="提示">
          <el-input
            v-model="form.hint"
            type="textarea"
            :rows="3"
            placeholder="可选，展示在题目详情页"
          />
        </el-form-item>

        <div class="section-title">测试用例</div>
        <el-form-item label="测试用例">
          <div class="testcase-box">
            <div class="testcase-info">
              当前已有 <b>{{ testcaseCount }}</b> 个测试点
              <span class="form-tip">上传 ZIP 压缩包后将整体覆盖现有测试用例</span>
            </div>
            <template v-if="isEdit">
              <div class="testcase-upload">
                <el-upload
                  v-model:file-list="fileList"
                  action="#"
                  accept=".zip"
                  :auto-upload="false"
                  :limit="1"
                  :on-exceed="handleExceed"
                >
                  <el-button class="small-btn">选择压缩包</el-button>
                </el-upload>
                <el-button
                  type="primary"
                  class="small-btn"
                  :loading="uploading"
                  :disabled="!fileList.length"
                  @click="uploadTestcases"
                >
                  上传测试用例
                </el-button>
              </div>
              <div class="form-tip">
                压缩包内支持 .json 文件（[{"input": "...", "output": "..."}]），或成对的 .in / .out 文件
              </div>
            </template>
            <div v-else class="form-tip">保存题目后可在编辑页上传测试用例压缩包</div>
          </div>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script>
import { ElMessage } from 'element-plus'
import { useStore } from '@/store/user'
import problemApi from '@/admin/api/problem'
import RichEditor from '@/admin/components/RichEditor.vue'

const DEFAULT_LANGUAGES = [
  { value: 'c', label: 'C' },
  { value: 'cpp', label: 'C++' },
  { value: 'java', label: 'Java' },
  { value: 'python', label: 'Python' },
  { value: 'golang', label: 'Go' }
]

const createLimits = () => {
  const limits = {}
  DEFAULT_LANGUAGES.forEach((lang) => {
    limits[lang.value] = { time: '1000', memory: '256' }
  })
  return limits
}

export default {
  name: 'AdminProblemEdit',
  components: { RichEditor },
  computed: {
    isEdit() {
      return this.$route.name === 'admin-problem-edit'
    },
    canEdit() {
      return useStore().hasPerm('problem', 'edit')
    }
  },
  data() {
    return {
      loading: false,
      saving: false,
      uploading: false,
      tags: [],
      newTagName: '',
      tagSaving: false,
      fileList: [],
      testcaseCount: 0,
      languageOptions: DEFAULT_LANGUAGES.map((item) => ({ ...item })),
      limits: createLimits(),
      form: {
        _id: '',
        title: '',
        difficulty: '1',
        mode: 'OI',
        source: '',
        visible: true,
        is_public: true,
        description: '',
        hint: '',
        samples: [],
        tag_ids: [],
        languages: ['cpp']
      },
      rules: {
        _id: [{ required: true, message: '请输入题目显示 ID', trigger: 'blur' }],
        title: [{ required: true, message: '请输入题目标题', trigger: 'blur' }],
        languages: [
          {
            validator: (rule, value, callback) => {
              if (!value || !value.length) {
                callback(new Error('请至少选择一种语言'))
                return
              }
              callback()
            },
            trigger: 'change'
          }
        ]
      }
    }
  },
  mounted() {
    this.fetchTags()
    if (this.isEdit) {
      this.fetchDetail()
    }
  },
  methods: {
    goBack() {
      this.$router.push('/admin/problems')
    },

    isLangEnabled(code) {
      return this.form.languages.includes(code)
    },

    toggleLanguage(code, enabled) {
      if (enabled) {
        if (!this.limits[code]) {
          this.limits[code] = { time: '1000', memory: '256' }
        }
        if (!this.isLangEnabled(code)) this.form.languages.push(code)
      } else {
        this.form.languages = this.form.languages.filter((item) => item !== code)
      }
      this.$refs.formRef?.validateField('languages')
    },

    addSample() {
      this.form.samples.push({ input: '', output: '' })
    },

    removeSample(index) {
      this.form.samples.splice(index, 1)
    },

    async fetchTags() {
      try {
        const res = await problemApi.getTags()
        const result = res || {}
        if (result.code !== 0) {
          ElMessage.error(result.msg || '标签加载失败')
          return
        }
        this.tags = result.data?.tags || []
      } catch (error) {
        ElMessage.error('标签加载失败，请检查后端接口是否已实现')
      }
    },

    async addTag() {
      const name = this.newTagName.trim()
      if (!name) {
        ElMessage.warning('请输入标签名称')
        return
      }
      this.tagSaving = true
      try {
        const res = await problemApi.createTag(name)
        const result = res || {}
        if (result.code !== 0) {
          ElMessage.error(result.msg || '标签创建失败')
          return
        }
        const tag = result.data?.tag
        this.newTagName = ''
        await this.fetchTags()
        if (tag?.id && !this.form.tag_ids.includes(tag.id)) {
          this.form.tag_ids.push(tag.id)
        }
        ElMessage.success('标签已创建')
      } catch (error) {
        ElMessage.error('标签创建失败，请检查后端接口是否已实现')
      } finally {
        this.tagSaving = false
      }
    },

    async fetchDetail() {
      this.loading = true
      try {
        const res = await problemApi.getProblem(this.$route.params.id)
        const result = res || {}
        if (result.code !== 0) {
          ElMessage.error(result.msg || '题目加载失败')
          return
        }
        this.applyProblem(result.data?.problem || {})
      } catch (error) {
        ElMessage.error('题目加载失败，请检查后端接口是否已实现')
      } finally {
        this.loading = false
      }
    },

    applyProblem(problem) {
      this.form._id = problem._id || ''
      this.form.title = problem.title || ''
      this.form.difficulty = problem.difficulty || '1'
      this.form.mode = problem.mode || 'OI'
      this.form.source = problem.source || ''
      this.form.visible = !!problem.visible
      this.form.is_public = !!problem.is_public
      this.form.description = problem.description || ''
      this.form.hint = problem.hint || ''
      this.form.tag_ids = (problem.tags || []).map((tag) => tag.id)
      this.form.samples = Array.isArray(problem.samples)
        ? problem.samples.map((item) => ({
          input: typeof item?.input === 'string' ? item.input : '',
          output: typeof item?.output === 'string' ? item.output : ''
        }))
        : []
      this.testcaseCount = problem.testcase_count || 0

      const languageCodes = problem.languages && typeof problem.languages === 'object'
        ? Object.keys(problem.languages)
        : []
      const known = new Set(this.languageOptions.map((item) => item.value))
      languageCodes.forEach((code) => {
        if (!known.has(code)) {
          this.languageOptions.push({ value: code, label: code })
          known.add(code)
        }
        if (!this.limits[code]) {
          this.limits[code] = { time: '1000', memory: '256' }
        }
        const time = problem.time_limit?.[code]
        const memory = problem.memory_limit?.[code]
        if (time !== undefined && time !== null) this.limits[code].time = String(time)
        if (memory !== undefined && memory !== null) this.limits[code].memory = String(memory)
      })
      this.form.languages = languageCodes
    },

    buildPayload() {
      const languages = {}
      const timeLimit = {}
      const memoryLimit = {}
      this.form.languages.forEach((code) => {
        const limit = this.limits[code] || {}
        languages[code] = code
        timeLimit[code] = String(limit.time || '1000')
        memoryLimit[code] = String(limit.memory || '256')
      })

      return {
        _id: this.form._id.trim(),
        title: this.form.title.trim(),
        description: this.form.description,
        hint: this.form.hint,
        source: this.form.source,
        difficulty: this.form.difficulty,
        mode: this.form.mode,
        visible: this.form.visible,
        is_public: this.form.is_public,
        tag_ids: this.form.tag_ids,
        samples: this.form.samples
          .filter((item) => (item.input || '').trim() || (item.output || '').trim())
          .map((item) => ({ input: item.input, output: item.output })),
        languages,
        time_limit: timeLimit,
        memory_limit: memoryLimit
      }
    },

    submit() {
      const formRef = this.$refs.formRef
      if (!formRef) return
      formRef.validate(async (valid) => {
        if (!valid) return
        this.saving = true
        try {
          const payload = this.buildPayload()
          const res = this.isEdit
            ? await problemApi.updateProblem(this.$route.params.id, payload)
            : await problemApi.createProblem(payload)
          const result = res || {}
          if (result.code !== 0) {
            ElMessage.error(result.msg || '保存失败')
            return
          }
          if (this.isEdit) {
            ElMessage.success('题目已更新')
            this.fetchDetail()
          } else {
            ElMessage.success('题目已创建，可继续上传测试用例')
            this.$router.push(`/admin/problems/edit/${result.data.id}`)
          }
        } catch (error) {
          ElMessage.error('保存失败，请检查后端接口是否已实现')
        } finally {
          this.saving = false
        }
      })
    },

    handleExceed() {
      ElMessage.warning('一次只能上传一个压缩包，请先移除已选择的文件')
    },

    async uploadTestcases() {
      const file = this.fileList[0]?.raw
      if (!file) {
        ElMessage.warning('请先选择 ZIP 压缩包')
        return
      }
      if (!/\.zip$/i.test(file.name)) {
        ElMessage.warning('请选择 ZIP 格式的压缩包')
        return
      }
      this.uploading = true
      try {
        const res = await problemApi.uploadTestcases(this.$route.params.id, file)
        const result = res || {}
        if (result.code !== 0) {
          ElMessage.error(result.msg || '测试用例上传失败')
          return
        }
        this.testcaseCount = result.data?.count ?? 0
        this.fileList = []
        ElMessage.success(result.msg || '测试用例已上传')
      } catch (error) {
        ElMessage.error('测试用例上传失败，请检查后端接口是否已实现')
      } finally {
        this.uploading = false
      }
    }
  }
}
</script>

<style scoped>
.problem-edit {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: 100%;
  min-height: 0;
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Arial, sans-serif;
}

.page-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.back-btn {
  height: 40px;
  padding: 0 18px;
  font-size: 15px;
  border-radius: 8px;
}

.toolbar-btn {
  height: 40px;
  padding: 0 22px;
  font-size: 15px;
  font-weight: 500;
  border-radius: 8px;
}

.card {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  background-color: #fff;
  border: 1px solid #eef0f5;
  border-radius: 12px;
  box-shadow: 0 1px 2px rgba(16, 24, 40, 0.04);
  padding: 18px 24px 28px;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 8px 0 18px;
  padding-left: 10px;
  border-left: 3px solid #2f6bff;
  font-size: 16px;
  font-weight: 600;
  color: #1f2430;
}

.inline-add {
  color: #2f6bff;
  font-size: 14px;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  column-gap: 28px;
}

.form-tip {
  margin-left: 10px;
  font-size: 12px;
  color: #9aa1ac;
}

:deep(.el-form-item) {
  margin-bottom: 16px;
}

:deep(.el-form-item__label) {
  font-size: 15px;
}

.tag-row {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
}

.tag-select {
  flex: 1;
  min-width: 0;
}

.tag-input {
  width: 180px;
  flex-shrink: 0;
}

.small-btn {
  height: 36px;
  padding: 0 16px;
  font-size: 14px;
  border-radius: 8px;
}

.lang-table {
  width: 100%;
  border: 1px solid #eef0f5;
  border-radius: 10px;
  overflow: hidden;
}

.lang-row {
  display: grid;
  grid-template-columns: 70px 100px minmax(0, 1fr) minmax(0, 1fr);
  align-items: center;
  gap: 14px;
  padding: 10px 16px;
  border-bottom: 1px solid #f4f6fa;
}

.lang-row:last-child {
  border-bottom: none;
}

.lang-head {
  background-color: #fafbfd;
  font-size: 14px;
  color: #6b7280;
}

.lang-name {
  font-size: 15px;
  color: #1f2430;
}

.empty-tip {
  margin: 0 0 16px 96px;
  font-size: 14px;
  color: #9aa1ac;
}

.sample-item {
  margin: 0 0 16px 96px;
  padding: 14px 16px;
  border: 1px solid #eef0f5;
  border-radius: 10px;
  background-color: #fbfcfe;
}

.sample-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
  font-size: 15px;
  font-weight: 500;
  color: #1f2430;
}

.remove-sample {
  color: #ef4444;
}

.sample-body {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.testcase-box {
  width: 100%;
  padding: 14px 16px;
  border: 1px dashed #d8def0;
  border-radius: 10px;
  background-color: #fbfcff;
}

.testcase-info {
  margin-bottom: 12px;
  font-size: 15px;
  color: #1f2430;
}

.testcase-upload {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 10px;
}

:deep(.el-upload-list) {
  margin: 0;
}
</style>
