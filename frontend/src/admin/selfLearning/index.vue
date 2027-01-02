<template>
  <div class="self-learning-admin">
    <!-- 顶部视觉区 -->
    <div class="hero-panel">
      <div class="hero-glow glow-a"></div>
      <div class="hero-glow glow-b"></div>
      <div class="hero-content">
        <div class="hero-badge">
          <el-icon><Cpu /></el-icon>
          <span>SELF-LEARNING LAB</span>
        </div>
        <h1 class="hero-title">自学习控制台</h1>
        <p class="hero-desc">
          自由组合数据库数据、额外添加数据与测试数据，对 Two-Tower 推荐模型进行重新训练、评估与热加载。
        </p>
        <div class="hero-chips">
          <span class="hero-chip">
            <i class="chip-dot" :class="status?.state === 'running' ? 'dot-running' : (status?.state === 'failed' ? 'dot-failed' : 'dot-idle')"></i>
            当前状态：{{ statusText }}
          </span>
          <span class="hero-chip">
            线上模型：{{ modelMeta.n_problems ?? '-' }} 题 / {{ modelMeta.n_users ?? '-' }} 用户
          </span>
          <span class="hero-chip">
            数据库交互 {{ dbStats.interaction_count ?? 0 }} / {{ dbStats.threshold ?? 5000 }}
          </span>
        </div>
      </div>
      <el-button class="hero-refresh" :loading="refreshing" @click="refreshAll">
        <el-icon v-if="!refreshing"><Refresh /></el-icon>
        <span>{{ refreshing ? '刷新中' : '刷新数据' }}</span>
      </el-button>
    </div>

    <!-- 指标卡 -->
    <div class="stat-grid">
      <div class="stat-card stat-db">
        <div class="stat-head">
          <div class="stat-icon"><el-icon><Coin /></el-icon></div>
          <span class="stat-label">数据库训练数据</span>
        </div>
        <div class="stat-value">{{ dbStats.interaction_count ?? 0 }}<span class="unit">条交互</span></div>
        <div class="stat-meta">题目 {{ dbStats.problem_count ?? 0 }} 道</div>
        <div class="mini-progress">
          <div class="mini-bar" :class="dbStats.meets_threshold ? 'bar-ok' : 'bar-warn'" :style="{ width: dbProgress + '%' }"></div>
        </div>
        <div class="stat-foot" :class="dbStats.meets_threshold ? 'text-ok' : 'text-warn'">
          {{ dbStats.meets_threshold ? '已达到训练门槛' : `还差 ${Math.max((dbStats.threshold ?? 5000) - (dbStats.interaction_count ?? 0), 0)} 条达到训练门槛` }}
        </div>
      </div>

      <div class="stat-card stat-extra">
        <div class="stat-head">
          <div class="stat-icon"><el-icon><FolderAdd /></el-icon></div>
          <span class="stat-label">额外添加数据</span>
        </div>
        <div class="stat-value">{{ extraStats.interaction_count ?? 0 }}<span class="unit">条交互</span></div>
        <div class="stat-meta">手动录入或上传 CSV / JSON 训练数据</div>
        <div class="stat-foot muted">作为可选的增强数据源参与训练</div>
      </div>

      <div class="stat-card stat-test">
        <div class="stat-head">
          <div class="stat-icon"><el-icon><DataLine /></el-icon></div>
          <span class="stat-label">测试数据</span>
        </div>
        <div class="stat-value">{{ testStats.interaction_count ?? 0 }}<span class="unit">条交互</span></div>
        <div class="stat-meta">题目 {{ testStats.problem_count ?? 0 }} 道</div>
        <div class="stat-foot muted">读取专用测试数据表 self_learning_test_data</div>
      </div>

      <div class="stat-card stat-model">
        <div class="stat-head">
          <div class="stat-icon"><el-icon><MagicStick /></el-icon></div>
          <span class="stat-label">线上模型</span>
        </div>
        <div class="stat-value">{{ modelMeta.n_problems ?? '-' }}<span class="unit">题</span> / {{ modelMeta.n_users ?? '-' }}<span class="unit">用户</span></div>
        <div class="stat-meta">向量维度 {{ modelMeta.vec_dim ?? '-' }}</div>
        <div class="stat-foot text-ok">HR@10 {{ twoTower['HR@10'] ?? '-' }} · NDCG@10 {{ twoTower['NDCG@10'] ?? '-' }}</div>
      </div>
    </div>

    <div class="main-grid">
      <!-- 训练配置 -->
      <section class="panel train-panel">
        <div class="panel-head">
          <div>
            <div class="panel-title">训练数据源组合</div>
            <div class="panel-sub">数据库数据为必选，可按需叠加额外数据或测试数据</div>
          </div>
          <span class="panel-tag">STEP 01</span>
        </div>

        <div v-if="!dbStats.meets_threshold" class="gate-banner">
          <el-icon><WarningFilled /></el-icon>
          <div>
            <strong>暂未达到训练门槛</strong>
            <div class="gate-desc">数据库当前仅 {{ dbStats.interaction_count ?? 0 }} 条交互数据，需要大于 {{ dbStats.threshold ?? 5000 }} 条后才能重新训练</div>
          </div>
        </div>

        <div class="mode-grid">
          <div
            v-for="option in modeOptions"
            :key="option.value"
            class="mode-card"
            :class="{
              active: selectedMode === option.value,
              disabled: !canEdit || isRunning
            }"
            @click="selectMode(option.value)"
          >
            <div class="mode-top">
              <span class="mode-check"><i></i></span>
              <span class="mode-name">{{ option.label }}</span>
              <span class="mode-badge">{{ option.badge }}</span>
            </div>
            <div class="mode-desc">{{ option.desc }}</div>
            <div class="mode-foot">{{ option.foot }}</div>
          </div>
        </div>

        <div class="train-actions">
          <el-button
            class="train-btn"
            :loading="starting"
            :disabled="!canTrain"
            @click="handleStartTraining"
          >
            <el-icon v-if="!starting"><VideoPlay /></el-icon>
            <span>开始重新训练</span>
          </el-button>
          <div class="train-hint">
            {{ isRunning ? '训练任务运行中，完成后会自动刷新线上模型' : '训练完成后自动覆盖线上模型，并通知 Flask 推荐服务热加载' }}
          </div>
        </div>
      </section>

      <!-- 模型评估 -->
      <aside class="panel model-panel">
        <div class="panel-head">
          <div>
            <div class="panel-title">模型评估指标</div>
            <div class="panel-sub">对比双塔模型与随机基线</div>
          </div>
          <span class="panel-tag">METRICS</span>
        </div>

        <div class="metric-row">
          <div class="metric-item">
            <div class="metric-name">HR@10</div>
            <div class="metric-value">{{ twoTower['HR@10'] ?? '-' }}</div>
            <div class="metric-bar">
              <div class="metric-fill fill-blue" :style="{ width: metricWidth('HR@10') + '%' }"></div>
            </div>
            <div class="metric-base">随机基线 {{ randomMetrics['HR@10'] ?? '-' }}</div>
          </div>
          <div class="metric-item">
            <div class="metric-name">NDCG@10</div>
            <div class="metric-value">{{ twoTower['NDCG@10'] ?? '-' }}</div>
            <div class="metric-bar">
              <div class="metric-fill fill-cyan" :style="{ width: metricWidth('NDCG@10') + '%' }"></div>
            </div>
            <div class="metric-base">随机基线 {{ randomMetrics['NDCG@10'] ?? '-' }}</div>
          </div>
        </div>

        <div class="model-facts">
          <div class="fact-item">
            <span class="fact-label">评估用户数</span>
            <span class="fact-value">{{ twoTower.eval_users ?? '-' }}</span>
          </div>
          <div class="fact-item">
            <span class="fact-label">最新训练 Loss</span>
            <span class="fact-value">{{ lastLoss }}</span>
          </div>
          <div class="fact-item">
            <span class="fact-label">训练轮数</span>
            <span class="fact-value">{{ lossCount }}</span>
          </div>
        </div>

        <div v-if="lastResultSourceCounts" class="source-summary">
          <div class="summary-title">最近一次训练数据构成</div>
          <div class="summary-tags">
            <span v-for="(count, key) in lastResultSourceCounts" :key="key" class="summary-tag">
              {{ sourceLabel(key) }}：{{ count }}
            </span>
          </div>
        </div>
      </aside>
    </div>

    <!-- 训练控制台 -->
    <section class="panel console-panel">
      <div class="panel-head">
        <div>
          <div class="panel-title">训练控制台</div>
          <div class="panel-sub">{{ status.message || '暂无训练任务' }}</div>
        </div>
        <span class="status-pill" :class="statusTagClass">{{ statusText }}</span>
      </div>

      <div class="console-progress">
        <div class="progress-track">
          <div
            class="progress-fill"
            :class="{
              'fill-running': status.state === 'running',
              'fill-success': status.state === 'success',
              'fill-failed': status.state === 'failed'
            }"
            :style="{ width: Number(status.progress || 0) + '%' }"
          ></div>
        </div>
        <div class="progress-text">{{ Number(status.progress || 0) }}%</div>
      </div>

      <div class="console-meta">
        <span v-if="status.sources && status.sources.length">数据源：{{ formatSources(status.sources) }}</span>
        <span v-if="status.started_at">开始：{{ formatTime(status.started_at) }}</span>
        <span v-if="status.finished_at">结束：{{ formatTime(status.finished_at) }}</span>
      </div>

      <div v-if="status.error" class="console-error">失败原因：{{ status.error }}</div>

      <div class="log-terminal">
        <div class="terminal-head">
          <span class="terminal-dot dot-red"></span>
          <span class="terminal-dot dot-yellow"></span>
          <span class="terminal-dot dot-green"></span>
          <span class="terminal-title">training.log</span>
        </div>
        <pre class="log-box">{{ (status.logs || []).length ? (status.logs || []).join('\n') : '暂无训练日志，选择数据源后点击「开始重新训练」查看实时日志。' }}</pre>
      </div>
    </section>

    <!-- 额外数据 -->
    <section class="panel extra-panel">
      <div class="panel-head">
        <div>
          <div class="panel-title">添加额外训练数据</div>
          <div class="panel-sub">
            CSV 格式：<code>handle, problem_id, verdict, timestamp</code>
            （<code>problem_id</code> 为数据库题目 ID，verdict 支持 OK / WRONG_ANSWER / TIME_LIMIT_EXCEEDED 等，timestamp 可省略）
          </div>
        </div>
        <span class="panel-tag">EXTRA DATA</span>
      </div>

      <div class="extra-grid">
        <div class="extra-editor">
          <el-input
            v-model="extraText"
            type="textarea"
            :rows="5"
            resize="none"
            placeholder="示例：&#10;mock_user_0000,21,OK,1700000000&#10;mock_user_0001,22,WRONG_ANSWER,1700000100"
          />
          <div class="extra-actions">
            <el-button type="primary" :loading="uploading" :disabled="!canEdit || !extraText.trim()" @click="submitExtraText">
              添加数据
            </el-button>
            <el-button type="danger" plain :disabled="!canEdit || !(extraStats.interaction_count > 0)" @click="handleClearExtra">
              <el-icon><Delete /></el-icon>
              <span>清空添加的数据</span>
            </el-button>
          </div>
        </div>

        <div class="upload-card">
          <div class="upload-icon"><el-icon><UploadFilled /></el-icon></div>
          <div class="upload-title">上传数据文件</div>
          <div class="upload-desc">支持 CSV 或 JSON 文件，解析后自动追加到额外训练数据</div>
          <el-upload
            class="upload-inline"
            :show-file-list="false"
            :http-request="uploadExtraFile"
            accept=".csv,.json"
            :disabled="!canEdit"
          >
            <el-button :disabled="!canEdit">选择 CSV / JSON 文件</el-button>
          </el-upload>
        </div>
      </div>

      <el-table
        v-if="(extraStats.preview || []).length"
        :data="extraStats.preview"
        size="small"
        class="preview-table"
      >
        <el-table-column label="Handle" prop="handle" min-width="180" />
        <el-table-column label="数据库题目 ID" prop="db_problem_id" width="150" align="center" />
        <el-table-column label="Verdict" prop="verdict" width="190" align="center" />
        <el-table-column label="Timestamp" prop="timestamp" width="170" align="center" />
      </el-table>
    </section>
  </div>
</template>

<script>
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Refresh,
  Cpu,
  Coin,
  FolderAdd,
  DataLine,
  MagicStick,
  VideoPlay,
  UploadFilled,
  Delete,
  WarningFilled
} from '@element-plus/icons-vue'
import { useStore } from '@/store/user'
import selfLearningApi from '@/admin/api/selfLearning'

const SOURCE_LABELS = {
  db: '数据库数据',
  extra: '添加的数据',
  test: '测试数据'
}

export default {
  name: 'AdminSelfLearning',
  components: {
    Refresh,
    Cpu,
    Coin,
    FolderAdd,
    DataLine,
    MagicStick,
    VideoPlay,
    UploadFilled,
    Delete,
    WarningFilled
  },
  data() {
    return {
      refreshing: false,
      starting: false,
      uploading: false,
      selectedMode: 'db',
      modeOptions: [
        {
          value: 'db',
          label: '仅数据库数据',
          badge: '基础',
          desc: '使用当前 OJ 数据库中的真实交互数据重新训练模型',
          foot: '适合日常增量自学习'
        },
        {
          value: 'db,extra',
          label: '数据库 + 添加数据',
          badge: '增强',
          desc: '在数据库数据基础上，加入手动录入或上传的额外训练交互',
          foot: '适合补充特定用户或题目样本'
        },
        {
          value: 'db,test',
          label: '数据库 + 测试数据',
          badge: '对照',
          desc: '数据库数据与专用测试数据表 self_learning_test_data 一起训练',
          foot: '适合离线评估与对比实验'
        },
        {
          value: 'db,extra,test',
          label: '三者一起训练',
          badge: '全量',
          desc: '数据库数据 + 额外添加数据 + 测试数据全部参与训练',
          foot: '适合做完整数据实验'
        }
      ],
      extraText: '',
      overview: null,
      status: {
        state: 'idle',
        progress: 0,
        message: '暂无训练任务',
        logs: [],
        sources: []
      },
      pollTimer: null
    }
  },
  computed: {
    canEdit() {
      return useStore().hasPerm('self_learning', 'edit')
    },
    dbStats() {
      return this.overview?.database || {}
    },
    extraStats() {
      return this.overview?.extra || {}
    },
    testStats() {
      return this.overview?.test || {}
    },
    metrics() {
      return this.overview?.metrics || {}
    },
    modelMeta() {
      return this.overview?.model_meta || {}
    },
    twoTower() {
      return this.metrics?.two_tower || {}
    },
    randomMetrics() {
      return this.metrics?.random || {}
    },
    lastLoss() {
      const history = this.metrics?.loss_history || []
      if (!history.length) return '-'
      return Number(history[history.length - 1]).toFixed(4)
    },
    lossCount() {
      return (this.metrics?.loss_history || []).length || '-'
    },
    dbProgress() {
      const threshold = this.dbStats.threshold || 5000
      const value = this.dbStats.interaction_count || 0
      return Math.min(100, Math.round((value / threshold) * 100))
    },
    lastResultSourceCounts() {
      const counts = this.status?.result?.source_counts
      if (!counts || !Object.keys(counts).length) return null
      return counts
    },
    isRunning() {
      return this.status?.state === 'running'
    },
    canTrain() {
      const selected = this.selectedMode.split(',')
      const extraOk = !selected.includes('extra') || (this.extraStats.interaction_count || 0) > 0
      const testOk = !selected.includes('test') || (this.testStats.interaction_count || 0) > 0
      return (
        this.canEdit &&
        !this.isRunning &&
        !this.starting &&
        this.dbStats.meets_threshold &&
        extraOk &&
        testOk
      )
    },
    statusText() {
      const map = {
        idle: '空闲',
        running: '训练中',
        success: '训练完成',
        failed: '训练失败'
      }
      return map[this.status?.state] || '空闲'
    },
    statusTagClass() {
      const map = {
        running: 'status-running',
        success: 'status-success',
        failed: 'status-failed'
      }
      return map[this.status?.state] || 'status-idle'
    }
  },
  created() {
    this.refreshAll()
  },
  beforeUnmount() {
    this.stopPolling()
  },
  methods: {
    selectMode(value) {
      if (!this.canEdit || this.isRunning) return
      this.selectedMode = value
    },
    sourceLabel(key) {
      return SOURCE_LABELS[key] || key
    },
    metricWidth(key) {
      const modelValue = Number(this.twoTower[key] || 0)
      const baseValue = Number(this.randomMetrics[key] || 0)
      const maxValue = Math.max(modelValue, baseValue, 0.0001)
      return Math.max(4, Math.round((modelValue / maxValue) * 100))
    },
    formatSources(sources) {
      return (sources || []).map((item) => SOURCE_LABELS[item] || item).join(' + ')
    },
    formatTime(value) {
      if (!value) return '-'
      return String(value).replace('T', ' ').slice(0, 19)
    },
    async refreshAll() {
      this.refreshing = true
      try {
        await Promise.all([this.fetchOverview(), this.fetchStatus()])
        if (this.isRunning) {
          this.startPolling()
        }
      } catch (error) {
        ElMessage.error(error?.response?.data?.msg || '获取自学习数据失败')
      } finally {
        this.refreshing = false
      }
    },
    async fetchOverview() {
      const response = await selfLearningApi.getOverview()
      if (response.code === 0) {
        this.overview = response.data
      }
    },
    async fetchStatus() {
      const response = await selfLearningApi.getStatus()
      if (response.code === 0) {
        const prevState = this.status?.state
        this.status = response.data || this.status
        if (prevState === 'running' && this.status.state !== 'running') {
          this.stopPolling()
          await this.fetchOverview()
          if (this.status.state === 'success') {
            ElMessage.success('模型重新训练完成')
          } else if (this.status.state === 'failed') {
            ElMessage.error(this.status.error || '模型训练失败')
          }
        }
      }
    },
    startPolling() {
      if (this.pollTimer) return
      this.pollTimer = setInterval(() => {
        this.fetchStatus().catch(() => {})
      }, 2000)
    },
    stopPolling() {
      if (this.pollTimer) {
        clearInterval(this.pollTimer)
        this.pollTimer = null
      }
    },
    async handleStartTraining() {
      if (!this.canTrain) return
      try {
        await ElMessageBox.confirm(
          `确定使用「${this.formatSources(this.selectedMode.split(','))}」重新训练模型吗？训练期间会占用一定计算资源。`,
          '重新训练确认',
          { type: 'warning', confirmButtonText: '开始训练', cancelButtonText: '取消' }
        )
      } catch (error) {
        return
      }
      this.starting = true
      try {
        const sources = this.selectedMode.split(',')
        const response = await selfLearningApi.startTraining(sources)
        if (response.code === 0) {
          this.status = response.data?.status || {
            state: 'running',
            progress: 1,
            message: '训练任务已启动'
          }
          ElMessage.success('训练任务已启动')
          this.startPolling()
        }
      } catch (error) {
        ElMessage.error(error?.response?.data?.msg || '启动训练失败')
      } finally {
        this.starting = false
      }
    },
    parseExtraResponse(response, successFallback) {
      if (response?.code === 0) {
        ElMessage.success(response.msg || successFallback)
        this.extraText = ''
        this.fetchOverview()
      } else {
        ElMessage.error(response?.msg || '添加数据失败')
      }
    },
    async submitExtraText() {
      if (!this.extraText.trim()) return
      this.uploading = true
      try {
        const response = await selfLearningApi.uploadExtra({ content: this.extraText })
        this.parseExtraResponse(response, '添加数据成功')
      } catch (error) {
        ElMessage.error(error?.response?.data?.msg || '添加数据失败')
      } finally {
        this.uploading = false
      }
    },
    async uploadExtraFile(options) {
      const formData = new FormData()
      formData.append('file', options.file)
      this.uploading = true
      try {
        const response = await selfLearningApi.uploadExtra(formData)
        this.parseExtraResponse(response, '文件上传成功')
        options.onSuccess?.(response)
      } catch (error) {
        ElMessage.error(error?.response?.data?.msg || '文件上传失败')
        options.onError?.(error)
      } finally {
        this.uploading = false
      }
    },
    async handleClearExtra() {
      try {
        await ElMessageBox.confirm('确定清空所有额外添加的训练数据吗？', '清空确认', {
          type: 'warning'
        })
      } catch (error) {
        return
      }
      try {
        const response = await selfLearningApi.clearExtra()
        if (response.code === 0) {
          ElMessage.success('已清空添加的数据')
          this.fetchOverview()
        }
      } catch (error) {
        ElMessage.error(error?.response?.data?.msg || '操作失败')
      }
    }
  }
}
</script>

<style scoped>
.self-learning-admin {
  padding: 20px;
  background: #eef1f7;
  min-height: calc(100vh - 60px);
  box-sizing: border-box;
  color: #1f2430;
}

/* 顶部视觉区 */
.hero-panel {
  position: relative;
  overflow: hidden;
  border-radius: 18px;
  padding: 26px 28px;
  background: linear-gradient(120deg, #101a3a 0%, #1d2d6b 48%, #0e5a66 100%);
  color: #fff;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;
  box-shadow: 0 14px 30px rgba(16, 26, 58, 0.28);
  margin-bottom: 18px;
}

.hero-glow {
  position: absolute;
  border-radius: 50%;
  filter: blur(6px);
  opacity: 0.45;
  pointer-events: none;
}

.glow-a {
  width: 260px;
  height: 260px;
  right: -60px;
  top: -120px;
  background: radial-gradient(circle, rgba(56, 189, 248, 0.75), transparent 68%);
}

.glow-b {
  width: 240px;
  height: 240px;
  left: 32%;
  bottom: -160px;
  background: radial-gradient(circle, rgba(168, 85, 247, 0.6), transparent 70%);
}

.hero-content {
  position: relative;
  z-index: 1;
  max-width: 720px;
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 26px;
  padding: 0 10px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.12);
  border: 1px solid rgba(255, 255, 255, 0.22);
  font-size: 11px;
  letter-spacing: 1.4px;
  color: #c7e6ff;
  margin-bottom: 12px;
}

.hero-title {
  margin: 0 0 8px;
  font-size: 26px;
  font-weight: 700;
  letter-spacing: 0.5px;
}

.hero-desc {
  margin: 0 0 14px;
  font-size: 13px;
  line-height: 22px;
  color: rgba(226, 236, 255, 0.82);
}

.hero-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.hero-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 28px;
  padding: 0 11px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.1);
  font-size: 12px;
  color: #e6f1ff;
}

.chip-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  display: inline-block;
}

.dot-idle {
  background: #94a3b8;
}

.dot-running {
  background: #38bdf8;
  box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.25);
}

.dot-failed {
  background: #f87171;
}

.hero-refresh {
  position: relative;
  z-index: 1;
  height: 38px;
  border: 1px solid rgba(255, 255, 255, 0.28);
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.12);
  color: #fff;
  padding: 0 16px;
  font-size: 13px;
}

.hero-refresh:hover {
  background: rgba(255, 255, 255, 0.2);
  color: #fff;
  border-color: rgba(255, 255, 255, 0.4);
}

/* 指标卡 */
.stat-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin-bottom: 18px;
}

.stat-card {
  background: #fff;
  border-radius: 14px;
  padding: 16px 18px;
  border: 1px solid #e6ebf5;
  box-shadow: 0 4px 14px rgba(31, 36, 48, 0.04);
  transition: transform 0.18s ease, box-shadow 0.18s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 22px rgba(31, 36, 48, 0.08);
}

.stat-head {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
}

.stat-icon {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 15px;
}

.stat-db .stat-icon {
  background: #e8f1ff;
  color: #2563eb;
}

.stat-extra .stat-icon {
  background: #fff1e6;
  color: #ea8a1f;
}

.stat-test .stat-icon {
  background: #ede9fe;
  color: #7c3aed;
}

.stat-model .stat-icon {
  background: #e4fbf4;
  color: #0d9488;
}

.stat-label {
  font-size: 13px;
  color: #6b7588;
}

.stat-value {
  font-size: 25px;
  font-weight: 700;
  color: #141a28;
  line-height: 1.25;
}

.stat-value .unit {
  font-size: 12px;
  font-weight: 400;
  color: #8a94a6;
  margin-left: 4px;
}

.stat-meta {
  margin-top: 6px;
  font-size: 12px;
  color: #6b7588;
}

.mini-progress {
  margin-top: 10px;
  height: 6px;
  border-radius: 999px;
  background: #eef2f8;
  overflow: hidden;
}

.mini-bar {
  height: 100%;
  border-radius: 999px;
  transition: width 0.4s ease;
}

.bar-ok {
  background: linear-gradient(90deg, #22c55e, #14b8a6);
}

.bar-warn {
  background: linear-gradient(90deg, #f59e0b, #f97316);
}

.stat-foot {
  margin-top: 8px;
  font-size: 12px;
}

.stat-foot.muted {
  color: #8a94a6;
}

.text-ok {
  color: #16a34a;
}

.text-warn {
  color: #d97706;
}

/* 主区域 */
.main-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.55fr) minmax(0, 1fr);
  gap: 16px;
  margin-bottom: 16px;
}

.panel {
  background: #fff;
  border-radius: 16px;
  border: 1px solid #e6ebf5;
  padding: 18px 20px;
  box-shadow: 0 4px 14px rgba(31, 36, 48, 0.04);
  margin-bottom: 16px;
}

.main-grid .panel {
  margin-bottom: 0;
}

.panel-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 14px;
}

.panel-title {
  font-size: 16px;
  font-weight: 600;
  color: #141a28;
  margin-bottom: 4px;
}

.panel-sub {
  font-size: 12px;
  color: #8a94a6;
  line-height: 20px;
}

.panel-sub code {
  background: #f1f5fb;
  padding: 1px 5px;
  border-radius: 4px;
  color: #334155;
}

.panel-tag {
  font-size: 10px;
  letter-spacing: 1px;
  color: #7c8aa5;
  background: #f3f6fb;
  border: 1px solid #e6ebf5;
  padding: 3px 8px;
  border-radius: 6px;
  white-space: nowrap;
}

.gate-banner {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 11px 13px;
  border-radius: 10px;
  background: #fff8eb;
  border: 1px solid #ffe2b3;
  color: #b45309;
  margin-bottom: 12px;
  font-size: 13px;
}

.gate-banner .el-icon {
  font-size: 17px;
  margin-top: 1px;
}

.gate-desc {
  font-size: 12px;
  color: #c07b19;
  margin-top: 2px;
}

.mode-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.mode-card {
  border: 1px solid #e4eaf5;
  border-radius: 12px;
  padding: 13px 14px;
  cursor: pointer;
  background: #fbfcff;
  transition: all 0.18s ease;
  position: relative;
}

.mode-card:hover {
  border-color: #b9cdfa;
  background: #f5f9ff;
}

.mode-card.active {
  border-color: #3b82f6;
  background: linear-gradient(180deg, #f5f9ff 0%, #eef5ff 100%);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.12);
}

.mode-card.disabled {
  cursor: not-allowed;
  opacity: 0.62;
}

.mode-top {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 7px;
}

.mode-check {
  width: 16px;
  height: 16px;
  border-radius: 50%;
  border: 1.5px solid #b6c2d8;
  background: #fff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.mode-card.active .mode-check {
  border-color: #2d8cf0;
}

.mode-card.active .mode-check i {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #2d8cf0;
}

.mode-name {
  font-size: 14px;
  font-weight: 600;
  color: #1f2430;
}

.mode-badge {
  margin-left: auto;
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 5px;
  background: #eef2fa;
  color: #5d6b85;
}

.mode-card.active .mode-badge {
  background: #dbeafe;
  color: #1d4ed8;
}

.mode-desc {
  font-size: 12px;
  color: #6b7588;
  line-height: 19px;
}

.mode-foot {
  margin-top: 7px;
  font-size: 11px;
  color: #9aa4b6;
}

.train-actions {
  margin-top: 16px;
  padding-top: 14px;
  border-top: 1px dashed #e6ebf5;
  display: flex;
  align-items: center;
  gap: 14px;
  flex-wrap: wrap;
}

.train-btn {
  height: 42px;
  padding: 0 24px;
  border: none;
  border-radius: 10px;
  background: linear-gradient(90deg, #2563eb, #0f9f8f);
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  gap: 7px;
  box-shadow: 0 8px 18px rgba(37, 99, 235, 0.25);
}

.train-btn:hover {
  background: linear-gradient(90deg, #1d4ed8, #0d9488);
  color: #fff;
}

.train-btn.is-disabled,
.train-btn.is-disabled:hover {
  background: #cbd5e1;
  color: #f8fafc;
  box-shadow: none;
}

.train-hint {
  font-size: 12px;
  color: #8a94a6;
  line-height: 20px;
}

/* 模型指标 */
.metric-row {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 14px;
}

.metric-item {
  background: #f7f9fd;
  border: 1px solid #e8edf7;
  border-radius: 12px;
  padding: 12px 14px;
}

.metric-name {
  font-size: 12px;
  color: #7c8aa5;
}

.metric-value {
  font-size: 24px;
  font-weight: 700;
  color: #141a28;
  margin: 4px 0 8px;
}

.metric-bar {
  height: 6px;
  border-radius: 999px;
  background: #e3e9f3;
  overflow: hidden;
}

.metric-fill {
  height: 100%;
  border-radius: 999px;
}

.fill-blue {
  background: linear-gradient(90deg, #3b82f6, #6366f1);
}

.fill-cyan {
  background: linear-gradient(90deg, #06b6d4, #14b8a6);
}

.metric-base {
  margin-top: 6px;
  font-size: 11px;
  color: #9aa4b6;
}

.model-facts {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
  padding-top: 12px;
  border-top: 1px dashed #e6ebf5;
}

.fact-item {
  background: #fbfcff;
  border-radius: 10px;
  padding: 9px 10px;
  border: 1px solid #edf1f8;
}

.fact-label {
  display: block;
  font-size: 11px;
  color: #8a94a6;
  margin-bottom: 4px;
}

.fact-value {
  font-size: 15px;
  font-weight: 600;
  color: #1f2430;
}

.source-summary {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px dashed #e6ebf5;
}

.summary-title {
  font-size: 12px;
  color: #7c8aa5;
  margin-bottom: 7px;
}

.summary-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.summary-tag {
  font-size: 11px;
  padding: 3px 8px;
  border-radius: 6px;
  background: #eef5ff;
  color: #2563eb;
}

/* 控制台 */
.status-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 26px;
  padding: 0 12px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 500;
  color: #fff;
  white-space: nowrap;
}

.status-idle {
  background: #94a3b8;
}

.status-running {
  background: #2d8cf0;
}

.status-success {
  background: #16a34a;
}

.status-failed {
  background: #dc2626;
}

.console-progress {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 10px;
}

.progress-track {
  flex: 1;
  height: 9px;
  border-radius: 999px;
  background: #e9eef7;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  border-radius: 999px;
  background: linear-gradient(90deg, #3b82f6, #22d3ee);
  transition: width 0.35s ease;
}

.fill-success {
  background: linear-gradient(90deg, #22c55e, #14b8a6);
}

.fill-failed {
  background: linear-gradient(90deg, #ef4444, #f97316);
}

.progress-text {
  width: 42px;
  text-align: right;
  font-size: 13px;
  font-weight: 600;
  color: #334155;
}

.console-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  font-size: 12px;
  color: #7c8aa5;
  margin-bottom: 10px;
}

.console-error {
  font-size: 13px;
  color: #dc2626;
  margin-bottom: 10px;
}

.log-terminal {
  border-radius: 12px;
  overflow: hidden;
  background: #0b1020;
  border: 1px solid #1e2a44;
}

.terminal-head {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 12px;
  background: #131b30;
  border-bottom: 1px solid #1f2b47;
}

.terminal-dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
}

.dot-red {
  background: #ff5f57;
}

.dot-yellow {
  background: #febc2e;
}

.dot-green {
  background: #28c840;
}

.terminal-title {
  margin-left: 6px;
  font-size: 11px;
  color: #8fa3c7;
  letter-spacing: 0.5px;
}

.log-box {
  max-height: 240px;
  overflow: auto;
  margin: 0;
  padding: 14px;
  color: #c9d8f2;
  font-size: 12px;
  line-height: 1.75;
  font-family: Consolas, Monaco, 'Courier New', monospace;
  white-space: pre-wrap;
  word-break: break-all;
}

/* 额外数据 */
.extra-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.55fr) minmax(0, 1fr);
  gap: 14px;
  margin-bottom: 12px;
}

.extra-editor :deep(.el-textarea__inner) {
  border-radius: 10px;
  background: #f8faff;
  border-color: #dfe7f4;
  font-family: Consolas, Monaco, 'Courier New', monospace;
  font-size: 12px;
  line-height: 1.7;
}

.extra-actions {
  margin-top: 10px;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.upload-card {
  border: 1px dashed #c8d6ee;
  border-radius: 12px;
  background: #f8fbff;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 16px;
  gap: 6px;
}

.upload-icon {
  width: 42px;
  height: 42px;
  border-radius: 12px;
  background: #e8f1ff;
  color: #2563eb;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
}

.upload-title {
  font-size: 14px;
  font-weight: 600;
  color: #1f2430;
}

.upload-desc {
  font-size: 12px;
  color: #8a94a6;
  line-height: 19px;
  margin-bottom: 4px;
}

.preview-table {
  border-radius: 10px;
  overflow: hidden;
  border: 1px solid #edf1f8;
}

@media (max-width: 1200px) {
  .stat-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .main-grid,
  .extra-grid {
    grid-template-columns: 1fr;
  }
}
</style>
