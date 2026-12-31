<template>
  <div class="competition-data" v-loading="loading">
    <div class="page-head">
      <el-button class="back-btn" @click="goBack">返回</el-button>
      <el-button class="toolbar-btn" :loading="loading" @click="fetchData">刷新</el-button>
    </div>

    <template v-if="competition.id">
      <div class="card summary-card">
        <div class="summary-header">
          <div class="summary-title">{{ competition.title }}</div>
          <div class="summary-tags">
            <span class="tag-item rule-tag">{{ competition.rule_text || (isAcm ? 'ACM' : 'OI') }}</span>
            <span class="tag-item number-tag">{{ numberText(competition.start_time) }} ~ {{ numberText(competition.end_time) }}</span>
            <span class="tag-item rank-tag">{{ rankModeText }}</span>
          </div>
        </div>
        <div class="stat-grid">
          <div class="stat-item">
            <div class="stat-value">{{ overview.participant_count ?? 0 }}</div>
            <div class="stat-label">参赛人数</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ overview.submission_count ?? 0 }}</div>
            <div class="stat-label">提交总数</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ overview.accepted_count ?? 0 }}</div>
            <div class="stat-label">通过提交</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ overview.ac_rate ?? 0 }}%</div>
            <div class="stat-label">通过率</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ overview.problem_count ?? 0 }}</div>
            <div class="stat-label">题目数</div>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="section-title">题目统计</div>
        <el-table :data="problems" empty-text="暂无题目数据" style="width: 100%">
          <el-table-column label="题号" width="90" align="center">
            <template #default="{ row }">{{ row.label }}</template>
          </el-table-column>
          <el-table-column label="标题" min-width="240" align="left" show-overflow-tooltip>
            <template #default="{ row }">{{ row.title }}</template>
          </el-table-column>
          <el-table-column label="分值" width="90" align="center">
            <template #default="{ row }">{{ row.score }}</template>
          </el-table-column>
          <el-table-column label="提交数" width="100" align="center">
            <template #default="{ row }">{{ row.submission_count }}</template>
          </el-table-column>
          <el-table-column label="通过数" width="100" align="center">
            <template #default="{ row }">{{ row.accepted_count }}</template>
          </el-table-column>
          <el-table-column label="通过率" width="110" align="center">
            <template #default="{ row }">{{ row.ac_rate }}%</template>
          </el-table-column>
        </el-table>
      </div>

      <div class="card">
        <div class="section-title">最终排名</div>
        <el-table :data="rankings" empty-text="暂无提交记录" style="width: 100%">
          <el-table-column label="排名" width="80" align="center" fixed="left">
            <template #default="{ row }">
              <span class="rank-badge" :class="rankClass(row.rank)">{{ row.rank }}</span>
            </template>
          </el-table-column>
          <el-table-column label="用户" width="160" align="center" fixed="left" show-overflow-tooltip>
            <template #default="{ row }">{{ row.username }}</template>
          </el-table-column>
          <el-table-column v-if="isAcm" label="通过题数" width="100" align="center">
            <template #default="{ row }">{{ row.solved }}</template>
          </el-table-column>
          <el-table-column v-if="isAcm" label="罚时(min)" width="110" align="center">
            <template #default="{ row }">{{ row.penalty }}</template>
          </el-table-column>
          <el-table-column v-if="!isAcm" label="总分" width="100" align="center">
            <template #default="{ row }">{{ row.score }}</template>
          </el-table-column>
          <el-table-column v-if="!isAcm" label="用时(min)" width="110" align="center">
            <template #default="{ row }">{{ row.total_time }}</template>
          </el-table-column>
          <el-table-column
            v-for="problem in problems"
            :key="problem.id"
            :label="problem.label"
            width="100"
            align="center"
          >
            <template #default="{ row }">
              <span class="problem-status" :class="statusClass(row.problem_results[problem.id])">
                {{ resultText(row, problem.id) }}
              </span>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </template>

    <div v-else-if="!loading" class="card empty-card">
      <el-empty description="暂无比赛数据" />
    </div>
  </div>
</template>

<script>
import { ElMessage } from 'element-plus'
import competitionApi from '@/admin/api/competition'
import { formatDate } from '@/utils/format.js'

export default {
  name: 'AdminCompetitionData',
  data() {
    return {
      loading: false,
      competition: {},
      overview: {},
      problems: [],
      rankings: []
    }
  },
  computed: {
    isAcm() {
      return String(this.competition.rule_type ?? '0') === '0'
    },
    rankModeText() {
      const mode = this.competition.rank_display_mode
      if (mode === 'hidden') return '不展示排名'
      if (mode === 'freeze') {
        const freeze = this.competition.rank_freeze_time
        return freeze ? `定时封榜（${formatDate(freeze)}）` : '定时封榜'
      }
      return '实时展示排名'
    }
  },
  mounted() {
    this.fetchData()
  },
  methods: {
    numberText(value) {
      return value ? formatDate(value) : '-'
    },

    goBack() {
      this.$router.push('/admin/competition')
    },

    fetchData() {
      this.loading = true
      competitionApi.getCompetitionData(this.$route.params.id)
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '比赛数据加载失败')
            return
          }
          const data = result.data || {}
          this.competition = data.competition || {}
          this.overview = data.overview || {}
          this.problems = data.problems || []
          this.rankings = data.rankings || []
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '比赛数据加载失败')
        })
        .finally(() => {
          this.loading = false
        })
    },

    resultText(row, problemId) {
      const result = row.problem_results?.[problemId]
      return result?.display || ''
    },

    statusClass(result) {
      if (!result || !result.display) return 'empty'
      return result.accepted ? 'accepted' : 'wrong'
    },

    rankClass(rank) {
      if (rank === 1) return 'rank-gold'
      if (rank === 2) return 'rank-silver'
      if (rank === 3) return 'rank-bronze'
      return ''
    }
  }
}
</script>

<style scoped>
.competition-data {
  display: flex;
  flex-direction: column;
  gap: 16px;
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
  padding: 0 20px;
  font-size: 15px;
  font-weight: 500;
  border-radius: 8px;
}

.card {
  background-color: #fff;
  border: 1px solid #eef0f5;
  border-radius: 12px;
  box-shadow: 0 1px 2px rgba(16, 24, 40, 0.04);
  padding: 8px 0 16px;
}

.summary-card {
  padding: 18px 24px 20px;
}

.summary-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  padding-bottom: 16px;
  border-bottom: 1px solid #f0f2f6;
}

.summary-title {
  font-size: 20px;
  font-weight: 600;
  color: #1f2430;
}

.summary-tags {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.tag-item {
  display: inline-block;
  height: 22px;
  line-height: 22px;
  padding: 0 8px;
  border-radius: 3px;
  color: #fff;
  font-size: 14px;
  text-align: center;
}

.rule-tag {
  background-color: #722ed1;
}

.number-tag {
  background-color: #2d8cf0;
}

.rank-tag {
  background-color: #b45309;
}

.stat-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 16px;
  padding-top: 18px;
}

.stat-item {
  text-align: center;
  padding: 14px 8px;
  border-radius: 10px;
  background-color: #fafbfd;
  border: 1px solid #f0f2f6;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #1f2430;
  line-height: 1.3;
}

.stat-label {
  margin-top: 6px;
  font-size: 14px;
  color: #6b7280;
}

.section-title {
  padding: 12px 20px 6px;
  font-size: 16px;
  font-weight: 600;
  color: #1f2430;
}

.empty-card {
  padding: 24px 0;
}

:deep(.el-table th.el-table__cell) {
  background-color: #fafbfd;
  color: #6b7280;
  font-weight: 500;
  font-size: 16px;
}

:deep(.el-table) {
  --el-table-border-color: #f0f2f6;
  font-size: 15px;
  font-family: inherit;
}

.rank-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 26px;
  height: 26px;
  border-radius: 50%;
  font-size: 13px;
  font-weight: 600;
  color: #606266;
}

.rank-gold {
  color: #fff;
  background: linear-gradient(135deg, #f7c948, #e6a100);
}

.rank-silver {
  color: #fff;
  background: linear-gradient(135deg, #c0c4cc, #909399);
}

.rank-bronze {
  color: #fff;
  background: linear-gradient(135deg, #e0a070, #b87333);
}

.problem-status {
  font-size: 14px;
  font-weight: 600;
}

.problem-status.accepted {
  color: #1aaa55;
}

.problem-status.wrong {
  color: #f56c6c;
}

@media (max-width: 900px) {
  .stat-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
