<template>
  <div class="details-container">
    <div class="contest-header">
      <div class="header-left">
        <el-icon title="返回题目列表" @click="goBack"><Back /></el-icon>
        <el-icon title="刷新题目" @click="refreshProblem"><Refresh /></el-icon>
      </div>
      <div class="header-right">
        <span v-if="problemData.competition" class="contest-name">{{ problemData.competition.title }}</span>
        <el-avatar :size="32" :src="user_avatar" />
      </div>
    </div>
    <Splitpanes class="custom-theme" style="height: calc(100vh - 60px);">
      <Pane size="30" class="left-pane">
        <el-tabs v-model="activeTab" class="problem-tabs" type="card">
          <el-tab-pane name="题目描述">
            <template #label>
              <div style="display: flex; align-items: center;">
                <el-icon><Document /></el-icon>
                <span style="margin-left: 5px;">题目描述</span>
              </div>
            </template>
            <div v-loading="problemLoading" class="problem-content">
              <el-empty v-if="problemError" description="题目加载失败，请点击右上角刷新重试" />
              <template v-else>
                <div class="problem-header">
                  <a class="problem-title">{{ problemData.title }}</a>
                  <div class="problem-meta">
                    <div class="difficulty-tags">
                      <el-tag size="small" :type="difficultyType" effect="dark" class="difficulty-tag">{{ difficultyLabel }}</el-tag>
                      <el-tag size="small" type="info" effect="plain">通过率: {{ passRate }}%</el-tag>
                      <el-tag v-if="problemData.score !== undefined && problemData.score !== null" size="small" type="warning" effect="plain">
                        分值: {{ problemData.score }}
                      </el-tag>
                      <el-tag v-if="currentTimeLimit" size="small" type="info" effect="plain">
                        时间: {{ currentTimeLimit }} ms
                      </el-tag>
                      <el-tag v-if="currentMemoryLimit" size="small" type="info" effect="plain">
                        内存: {{ currentMemoryLimit }} MB
                      </el-tag>
                    </div>
                    <div class="action-tags">
                      <el-tag size="small" type="info" effect="plain" class="action-tag">
                        <el-icon><Collection /></el-icon>收藏
                      </el-tag>
                      <el-tag size="small" type="info" effect="plain" class="action-tag">
                        <el-icon><Share /></el-icon>分享
                      </el-tag>
                    </div>
                  </div>
                </div>
                <div class="problem-description">
                  <div class="description-item">
                    <div class="item-content markdown-body" v-html="problemData.description"></div>
                  </div>

                  <div class="description-item">
                    <div v-for="(example, index) in problemData.examples" :key="index" class="example-box">
                      <div class="example-header">示例 {{ index + 1 }}:</div>
                      <div class="example-content">
                        <div class="example-input">
                          <div class="example-row">
                            <div class="label">输入:</div>
                            <div class="content code-block" v-html="example.input"></div>
                          </div>
                        </div>
                        <div class="example-output">
                          <div class="example-row">
                            <div class="label">输出:</div>
                            <div class="content code-block" v-html="example.output"></div>
                          </div>
                        </div>
                        <div v-if="example.explanation" class="example-explanation">
                          <div class="example-row">
                            <div class="label">解释:</div>
                            <div class="content code-block" v-html="example.explanation"></div>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>

                  <div v-if="problemData.hint" class="description-item">
                    <div class="constraints">
                      <div class="constraint-title">提示:</div>
                      <div><pre v-html="problemData.hint"></pre></div>
                    </div>
                  </div>
                </div>
              </template>
            </div>
          </el-tab-pane>
          <el-tab-pane name="提交结果" v-if="showResult || isSubmitting">
            <template #label>
              <div style="display: flex; align-items: center;">
                <el-icon><Document /></el-icon>
                <span style="margin-left: 5px;">提交结果</span>
                <el-icon v-if="isSubmitting" class="is-loading"><Loading /></el-icon>
              </div>
            </template>
            <div v-if="isSubmitting" class="loading-container">
              <el-empty :image-size="100" description="正在判题中，请稍候...">
                <el-icon class="is-loading loading-icon"><Loading /></el-icon>
              </el-empty>
            </div>
            <SubmitResult
              v-else
              :visible="showResult"
              :resultData="submitResult"
              :language="language"
              @close="showResult = false"
            />
          </el-tab-pane>
        </el-tabs>
      </Pane>

      <Pane size="70" class="right-pane">
        <splitpanes horizontal>
          <pane min-size="20" style="margin-bottom: 7px !important;">
            <div class="code-editor">
              <div class="editor-header">
                <div class="header-left">
                  <el-select v-model="language" class="language-select" placeholder="选择语言">
                    <el-option
                      v-for="item in languageOptions"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                    />
                  </el-select>
                </div>
                <div class="header-right">
                  <el-button type="primary" @click="handleSubmit" :disabled="isSubmitting || isRunning">提交</el-button>
                  <el-button type="success" @click="handleRun" :disabled="isSubmitting || isRunning">运行</el-button>
                </div>
              </div>
              <div class="monaco-container">
                <MonacoEditor
                  :value="code"
                  :language="language"
                  theme="vs"
                  :options="editorOptions"
                  @change="onChange"
                />
              </div>
            </div>
          </pane>
          <pane min-size="5" class="cs-pane">
            <options
              @update:customInput="updateCustomInput"
              ref="optionsComponent"
              :runResult="runResult"
              :isRunning="isRunning"
            />
          </pane>
        </splitpanes>
      </Pane>
    </Splitpanes>
  </div>
</template>

<script>
import { ElMessage } from 'element-plus'
import competition_problem_api from '@/api/competition/problem'
import problem_api from '@/api/problem/details'
import { Splitpanes, Pane } from 'splitpanes'
import 'splitpanes/dist/splitpanes.css'
import MonacoEditor from '@/components/problem/MonacoEditor.vue'
import options from '@/components/problem/options.vue'
import SubmitResult from '@/components/problem/SubmitResult.vue'
import { Back, Refresh, Collection, Share, Document, Loading } from '@element-plus/icons-vue'
import { useStore } from '../../store/user.js'

export default {
  name: 'CompetitionDetails',
  components: {
    Splitpanes,
    Pane,
    MonacoEditor,
    options,
    Back,
    Refresh,
    Collection,
    Share,
    Document,
    Loading,
    SubmitResult
  },
  setup() {
    const store = useStore()
    return { store }
  },
  data() {
    return {
      user_avatar: this.store.user.avatar,
      problemId: this.$route.params.problem_id,
      competitionId: this.$route.params.competition_id,
      pollTaskId: null,
      runPollTaskId: null,
      problemLoading: false,
      problemError: false,
      problemData: {
        id: this.$route.params.problem_id,
        display_id: '',
        title: '',
        description: '',
        hint: '',
        samples: [],
        examples: [],
        languages: {},
        time_limit: {},
        memory_limit: {},
        difficulty: '1',
        score: null,
        submission_number: 0,
        accepted_number: 0,
        competition: null
      },
      language: 'cpp',
      languages: {},
      code: '#include <iostream>\nusing namespace std;\nint main() {\n    return 0;\n}',
      editorOptions: {
        fontSize: 21,
        tabSize: 4,
        minimap: { enabled: false },
        scrollBeyondLastLine: false,
        automaticLayout: true,
        scrollbar: {
          vertical: 'visible',
          horizontal: 'visible'
        }
      },
      customInput: '',
      showResult: false,
      submitResult: {},
      activeTab: '题目描述',
      isSubmitting: false,
      isRunning: false,
      runResult: null
    }
  },
  computed: {
    languageOptions() {
      return Object.entries(this.languages || {}).map(([value, label]) => ({
        value,
        label: label || value
      }))
    },
    difficultyLabel() {
      const map = { '1': '简单', '2': '中等', '3': '困难' }
      return map[String(this.problemData.difficulty)] || '简单'
    },
    difficultyType() {
      const map = { '1': 'success', '2': 'warning', '3': 'danger' }
      return map[String(this.problemData.difficulty)] || 'success'
    },
    passRate() {
      const total = Number(this.problemData.submission_number) || 0
      const accepted = Number(this.problemData.accepted_number) || 0
      if (total <= 0) return '0.00'
      return ((accepted / total) * 100).toFixed(2)
    },
    currentTimeLimit() {
      return this.problemData.time_limit ? this.problemData.time_limit[this.language] : ''
    },
    currentMemoryLimit() {
      return this.problemData.memory_limit ? this.problemData.memory_limit[this.language] : ''
    }
  },
  created() {
    this.loadProblem()
  },
  methods: {
    loadProblem() {
      this.problemLoading = true
      this.problemError = false
      competition_problem_api.getProblemDetails(this.competitionId, this.problemId)
        .then(response => {
          const data = (response && response.data) || null
          if (!data) {
            this.problemError = true
            return
          }
          this.problemData = {
            ...this.problemData,
            ...data,
            examples: data.samples || []
          }
          this.languages = data.languages || {}
          if (!this.languages[this.language]) {
            const firstLanguage = Object.keys(this.languages)[0]
            if (firstLanguage) this.language = firstLanguage
          }
        })
        .catch(error => {
          this.problemError = true
          ElMessage.error(error?.response?.data?.msg || '获取题目详情失败，请稍后重试')
        })
        .finally(() => {
          this.problemLoading = false
        })
    },
    refreshProblem() {
      this.loadProblem()
    },
    goBack() {
      this.$router.push({
        name: 'problem',
        params: { id: this.competitionId }
      })
    },
    onChange(value) {
      this.code = value
    },
    handleSubmit() {
      if (this.isSubmitting || this.isRunning) return
      if (!this.store.user.isLoggedIn) {
        ElMessage.warning('请先登录后再提交')
        return
      }
      if (!this.code || !this.code.trim()) {
        ElMessage.warning('代码不能为空')
        return
      }
      const contestStatus = this.problemData.competition?.status
      if (contestStatus === 'Upcoming') {
        ElMessage.warning('比赛尚未开始，无法提交')
        return
      }
      if (contestStatus === 'Ended') {
        ElMessage.warning('比赛已结束，无法提交')
        return
      }
      this.isSubmitting = true
      this.showResult = false
      this.activeTab = '提交结果'

      competition_problem_api.submitProblem(this.competitionId, this.problemId, this.code, this.language)
        .then(res => {
          if (res.code === 200 && res.msg === '提交成功' && res.data?.submit_id) {
            this.startPolling(res.data.submit_id)
          } else {
            this.submitResult = { msg: res.msg || '提交失败', data: null }
            this.isSubmitting = false
            this.showResult = true
            ElMessage.error(res.msg || '提交失败')
          }
        })
        .catch(err => {
          ElMessage.error(err?.response?.data?.msg || '提交失败，请稍后重试')
          this.isSubmitting = false
        })
    },
    startPolling(submissionId) {
      this.clearPollingTask()
      const startTime = Date.now()
      const pollResult = () => {
        problem_api.getSubmissionResult(submissionId)
          .then(res => {
            if (!res) return
            if (res.code === 201) {
              if (Date.now() - startTime > 60000) {
                this.clearPollingTask()
                this.isSubmitting = false
                this.submitResult = { msg: '判题超时，请稍后在提交记录中查看', data: null }
                this.showResult = true
                ElMessage.warning('判题超时，请稍后在提交记录中查看')
              }
              return
            }
            this.clearPollingTask()
            this.submitResult = res
            this.isSubmitting = false
            this.showResult = true
            if (res.code === 200) {
              ElMessage.success('答案正确')
            } else if (res.code === 202) {
              ElMessage.error('答案错误')
            } else if (res.code === 203) {
              ElMessage.error('运行超时')
            } else if (res.code === 204) {
              ElMessage.error('编译错误')
            } else {
              ElMessage.error(res.msg || '判题失败')
            }
          })
          .catch(err => {
            this.clearPollingTask()
            this.isSubmitting = false
            ElMessage.error(err?.response?.data?.msg || '获取判题结果失败')
          })
      }
      pollResult()
      this.pollTaskId = setInterval(pollResult, 200)
    },
    clearPollingTask() {
      if (this.pollTaskId) {
        clearInterval(this.pollTaskId)
        this.pollTaskId = null
      }
    },
    handleRun() {
      if (this.isSubmitting || this.isRunning) return
      if (!this.store.user.isLoggedIn) {
        ElMessage.warning('请先登录后再运行代码')
        return
      }
      if (!this.customInput || !this.customInput.trim()) {
        ElMessage.warning('请输入自定义测试用例')
        return
      }
      if (this.isRunning) return
      this.isRunning = true
      this.runResult = null
      const runProblemId = this.problemData.display_id || this.problemData.id || this.problemId
      problem_api.runCode(runProblemId, this.code, this.language, this.store.user.username, this.customInput)
        .then(res => {
          if (res.code === 200 && res.msg === '提交成功' && res.data?.run_id) {
            this.startRunPolling(res.data.run_id)
          } else {
            this.runResult = res
            this.isRunning = false
            ElMessage.error(res.msg || '运行失败')
            this.$refs.optionsComponent?.showResult()
          }
        })
        .catch(err => {
          ElMessage.error(err?.response?.data?.msg || '运行失败，请稍后重试')
          this.isRunning = false
        })
    },
    startRunPolling(runId) {
      this.clearRunPollingTask()
      const pollResult = () => {
        problem_api.getRunResult(runId)
          .then(res => {
            if (!res) return
            if (res.code === 201) return
            this.clearRunPollingTask()
            this.isRunning = false
            this.runResult = res
            this.$refs.optionsComponent?.showResult()
            if (res.code === 200) {
              ElMessage.success('代码运行成功')
            } else if (res.code === 400) {
              ElMessage.error('编译错误')
            } else if (res.code === 401) {
              ElMessage.error('运行错误或超时')
            } else {
              ElMessage.error(res.msg || '运行失败')
            }
          })
          .catch(err => {
            this.clearRunPollingTask()
            this.isRunning = false
            ElMessage.error(err?.response?.data?.msg || '获取运行结果失败')
          })
      }
      pollResult()
      this.runPollTaskId = setInterval(pollResult, 200)
    },
    clearRunPollingTask() {
      if (this.runPollTaskId) {
        clearInterval(this.runPollTaskId)
        this.runPollTaskId = null
      }
    },
    updateCustomInput(value) {
      this.customInput = value
    }
  },
  beforeRouteUpdate(to, from, next) {
    if (to.params.problem_id !== from.params.problem_id) {
      this.problemId = to.params.problem_id
      this.competitionId = to.params.competition_id
      this.activeTab = '题目描述'
      this.showResult = false
      this.submitResult = {}
      this.isSubmitting = false
      this.loadProblem()
    }
    next()
  },
  beforeUnmount() {
    this.clearPollingTask()
    this.clearRunPollingTask()
  }
}
</script>

<style lang="less" scoped>
@import '@/assets/less/details.less';
.problem-tabs {

  :deep(.el-tabs__nav) {
    .el-tabs__item:not(:last-child)::after {
      content: '';
      position: absolute;
      right: 0;
      top: 15%;
      height: 70%;
      width: 1px;
      background-color: #dcdee4;
    }
  }

  :deep(.el-tabs__item) {
    padding: 0 10px;
  }
}

.contest-name {
  font-size: 14px;
  color: #606266;
  font-weight: 500;
}

.example-row {
  display: flex;
  flex-direction: row;
  align-items: flex-start;
  margin-bottom: 5px;
}

.example-row .label {
  min-width: 30px;
  margin-right: 0;
  white-space: nowrap;
  padding-top: 3px;
}

.example-row .content {
  flex: 1;
  overflow-y: auto;
  max-height: none;
  word-break: break-word;
}

.example-explanation {
  margin-top: 8px;
  display: flex;
  flex-direction: column;
}

.constraints {
  margin-top: 20px;

  .constraint-title {
    font-size: 14px;
    color: #262626;
    font-weight: bold;
    margin-bottom: 10px;
  }

  ul {
    list-style-type: disc;
    padding-left: 20px;

    li {
      padding: 5px 0;
      background: none;

      &:before {
        content: none;
      }

      code {
        font-family: 'Menlo', monospace;
        background-color: transparent;
        font-size: 14px;
        color: #333;
      }
    }
  }
}

.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100%;
  padding: 40px 0;
}

.loading-icon {
  font-size: 30px;
  color: #409EFF;
  margin-top: 20px;
}

.is-loading {
  animation: rotating 2s linear infinite;
  margin-left: 5px;
  font-size: 14px;
  color: #409EFF;
}

@keyframes rotating {
  0% {
    transform: rotateZ(0deg);
  }
  100% {
    transform: rotateZ(360deg);
  }
}
</style>

<style>
.el-tabs--card > .el-tabs__header .el-tabs__item:nth-child(2),
.el-tabs--border-card > .el-tabs__header .el-tabs__item:nth-child(2) {
  padding-left: 10 !important;
}

.problem-tabs .el-tabs__nav .el-tabs__item:nth-child(2) {
  padding-left: 10 !important;
}

html body .problem-tabs .el-tabs__header .el-tabs__nav .el-tabs__item:nth-child(2) {
  padding-left: 10px !important;
}

.el-tabs__header {
  margin: 0 !important;
}

.el-tabs--card > .el-tabs__header,
.el-tabs--border-card > .el-tabs__header {
  margin: 0 !important;
}
</style>