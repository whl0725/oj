<template>
  <div class="rankings-content">
    <div v-if="hiddenMessage" class="rank-hidden">
      <el-empty :description="hiddenMessage" />
    </div>
    <template v-else>
    <!-- 上方区域：全员排名图表 -->
    <div class="chart-card">
      <div class="chart-header">
        <span class="chart-title">{{ chartTitle }}</span>
        <div class="chart-mode-switch">
          <button
            type="button"
            :class="{ active: chartMode === 'top' }"
            @click="chartMode = 'top'"
          >前 5 名</button>
          <button
            type="button"
            :class="{ active: chartMode === 'all' }"
            @click="chartMode = 'all'"
          >全员</button>
        </div>
      </div>
      <div v-show="chartSource.length > 0" ref="chartScroll" class="rank-chart-scroll">
        <div
          ref="chartRef"
          class="rank-chart"
          :style="{ width: chartPixelWidth || '100%' }"
        ></div>
      </div>
      <el-empty
        v-if="!loading && chartSource.length === 0"
        description="暂无排名数据"
        :image-size="70"
      />
    </div>

    <!-- 下方区域：复用 Problem List 样式的排名表格 -->
    <div class="content-wrapper rankings-list-area">
      <div class="main-content">
        <div class="problem-header" style="padding: 15px;">
          <div class="header-content">
            <div class="header-left">
              <h2>Rankings</h2>
              <span v-if="rankFrozen" class="frozen-tag">已封榜</span>
            </div>
            <el-button type="primary" size="small" :loading="loading" @click="fetchRankings">刷新</el-button>
          </div>
        </div>
        <div class="problem-list">
          <el-table
            v-loading="loading"
            :data="rankings"
            :style="{ width: tableWidth + 'px' }"
            empty-text="暂无提交记录"
          >
            <el-table-column label="Rank" width="90" align="center">
              <template #default="{ row }">
                <span class="rank-badge" :class="rankClass(row.rank)">{{ row.rank }}</span>
              </template>
            </el-table-column>
            <el-table-column label="User" width="170" prop="username" />
            <el-table-column v-if="ruleType === '0'" label="Solved" width="100" align="center" prop="solved" />
            <el-table-column v-if="ruleType === '0'" label="Penalty" width="110" align="center" prop="penalty" />
            <el-table-column v-if="ruleType !== '0'" label="Score" width="100" align="center" prop="score" />
            <el-table-column v-if="ruleType !== '0'" label="Time(min)" width="110" align="center" prop="total_time" />
            <el-table-column
              v-for="problem in problems"
              :key="problem.id"
              :label="problem.label"
              width="90"
              align="center"
            >
              <template #default="{ row }">
                <el-tooltip :content="resultTooltip(row, problem)" placement="top">
                  <span class="problem-status" :class="statusClass(row.problem_results[problem.id])">
                    {{ resultText(row, problem.id) }}
                  </span>
                </el-tooltip>
              </template>
            </el-table-column>
          </el-table>
        </div>
        <div v-if="total > 0" class="pagination" style="padding-top: 14px;">
          <el-pagination
            background
            layout="total, sizes, prev, pager, next"
            :total="total"
            :page-size="pageSize"
            :page-sizes="[10, 20, 50, 100]"
            :current-page="page"
            @size-change="handleSizeChange"
            @current-change="handlePageChange"
          />
        </div>
      </div>
    </div>
    </template>
  </div>
</template>

<script>
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import rankingsApi from '@/api/competition/rankings'

export default {
  name: 'ContestRankings',
  data() {
    return {
      loading: false,
      rankings: [],
      topRankings: [],
      chartRankings: [],
      problems: [],
      total: 0,
      page: 1,
      pageSize: 20,
      ruleType: '0',
      competitionTitle: '',
      chartMode: 'top',
      chartPixelWidth: '',
      chartInstance: null,
      hiddenMessage: '',
      rankFrozen: false
    }
  },
  computed: {
    ruleLabel() {
      return this.ruleType === '0' ? 'ACM' : 'OI'
    },
    penaltyLabel() {
      return this.ruleType === '0' ? 'Penalty' : 'Time(min)'
    },
    chartTitle() {
      const metric = this.ruleType === '0' ? '通过题数' : '得分'
      return this.chartMode === 'top' ? `前 5 名${metric}排行` : `全员${metric}排行`
    },
    chartSource() {
      const all = this.chartRankings.length > 0 ? this.chartRankings : this.topRankings
      if (this.chartMode === 'top') return all.slice(0, 5)
      return all
    },
    tableWidth() {
      // 基础列：Rank 90 + User 170 + 成绩/罚时两列 210 = 470
      const baseWidth = 470
      const problemWidth = this.problems.length * 90
      return Math.max(1400, baseWidth + problemWidth)
    }
  },
  created() {
    this.fetchRankings()
  },
  mounted() {
    window.addEventListener('resize', this.handleResize)
  },
  beforeUnmount() {
    window.removeEventListener('resize', this.handleResize)
    if (this.chartInstance) {
      this.chartInstance.dispose()
      this.chartInstance = null
    }
  },
  watch: {
    '$route.params.id'() {
      this.page = 1
      this.fetchRankings()
    },
    chartMode() {
      this.$nextTick(() => {
        if (this.$refs.chartScroll) this.$refs.chartScroll.scrollLeft = 0
        this.updateChartWidth()
        this.renderChart()
      })
    }
  },
  methods: {
    // 每屏固定展示 20 人；超过 20 人时按人数拓宽画布，滚动查看剩余用户
    updateChartWidth() {
      const scrollEl = this.$refs.chartScroll
      const chartEl = this.$refs.chartRef
      if (!scrollEl || !chartEl) return
      const containerWidth = scrollEl.clientWidth
      if (!containerWidth) return
      const count = this.chartSource.length
      const width = this.chartMode === 'top' || count <= 20
        ? containerWidth
        : Math.ceil((containerWidth / 20) * count)
      // 直接写 style，确保后续 echarts.resize() 能立即读到新的尺寸
      chartEl.style.width = width + 'px'
      this.chartPixelWidth = width + 'px'
    },
    fetchRankings() {
      this.loading = true
      rankingsApi.getRankings(this.$route.params.id, {
        page: this.page,
        page_size: this.pageSize
      })
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '排行榜加载失败')
            return
          }
          const data = result.data || {}
          this.hiddenMessage = ''
          this.rankings = data.rankings || []
          this.topRankings = data.top_rankings || []
          this.chartRankings = data.chart_rankings || data.top_rankings || data.rankings || []
          this.problems = data.problems || []
          this.total = data.total || 0
          this.rankFrozen = !!data.rank_frozen
          this.ruleType = data.rule_type !== undefined ? String(data.rule_type) : '0'
          this.competitionTitle = data.competition?.title || ''
          if (data.current_page) this.page = data.current_page
          this.$nextTick(() => {
            this.updateChartWidth()
            this.renderChart()
          })
        })
        .catch(error => {
          const status = error?.response?.status
          const message = error?.response?.data?.msg || '排行榜加载失败'
          if (status === 403) {
            // 比赛设为不展示排名
            this.hiddenMessage = message
            this.rankings = []
            this.topRankings = []
            this.chartRankings = []
            this.problems = []
            this.total = 0
            this.rankFrozen = false
            return
          }
          ElMessage.error(message)
        })
        .finally(() => {
          this.loading = false
          this.$nextTick(() => {
            this.updateChartWidth()
            this.renderChart()
          })
        })
    },
    renderChart() {
      const source = this.chartSource
      if (!source || source.length === 0) {
        if (this.chartInstance) {
          this.chartInstance.dispose()
          this.chartInstance = null
        }
        return
      }
      if (!this.$refs.chartRef) return
      // 每次重建实例：保证画布尺寸与图表类型完全按当前模式重新绘制，避免残留旧配置
      if (this.chartInstance) {
        this.chartInstance.dispose()
        this.chartInstance = null
      }
      this.updateChartWidth()
      this.chartInstance = echarts.init(this.$refs.chartRef)
      const isAcm = this.ruleType === '0'
      const metricLabel = isAcm ? '通过题数' : '得分'
      const rankColors = ['#f7c948', '#c0c4cc', '#d99a5b']
      const tooltipFormatter = params => {
        const point = Array.isArray(params) ? params[0] : params
        if (!point || point.dataIndex === undefined) return ''
        const item = source[point.dataIndex]
        if (!item) return ''
        return `第 ${item.rank} 名：${item.username}<br/>通过题数：${item.solved}<br/>得分：${item.score}<br/>用时/罚时：${item.penalty}`
      }

      if (this.chartMode === 'top') {
        // 前 5 名：竖向柱状图
        const values = source.map(item => (isAcm ? item.solved : item.score))
        this.chartInstance.setOption({
          grid: { left: 50, right: 30, top: 40, bottom: 36 },
          tooltip: {
            trigger: 'axis',
            axisPointer: { type: 'shadow' },
            formatter: tooltipFormatter
          },
          xAxis: {
            type: 'category',
            data: source.map(item => `${item.rank}. ${item.username}`),
            axisLine: { lineStyle: { color: '#dcdfe6' } },
            axisTick: { show: false },
            axisLabel: { color: '#606266', fontSize: 13, interval: 0 }
          },
          yAxis: {
            type: 'value',
            name: metricLabel,
            minInterval: 1,
            nameTextStyle: { color: '#909399', fontSize: 12 },
            splitLine: { lineStyle: { color: '#f0f2f5' } },
            axisLine: { show: false },
            axisTick: { show: false },
            axisLabel: { color: '#909399' }
          },
          series: [
            {
              name: metricLabel,
              type: 'bar',
              barMaxWidth: 52,
              data: values.map((value, index) => ({
                value,
                itemStyle: {
                  color: rankColors[index] || '#5b8ff9',
                  borderRadius: [6, 6, 0, 0]
                }
              })),
              label: {
                show: true,
                position: 'top',
                color: '#606266',
                fontSize: 13,
                fontWeight: 600
              }
            }
          ]
        })
      } else {
        // 全员：折线面积图
        const values = source.map(item => (isAcm ? item.solved : item.score))
        const xLabels = source.map(item => `${item.rank}. ${item.username}`)
        this.chartInstance.setOption({
          grid: { left: 50, right: 30, top: 40, bottom: 80 },
          tooltip: {
            trigger: 'axis',
            axisPointer: { type: 'line' },
            formatter: tooltipFormatter
          },
          xAxis: {
            type: 'category',
            boundaryGap: false,
            data: xLabels,
            axisLine: { lineStyle: { color: '#dcdfe6' } },
            axisTick: { show: false },
            axisLabel: {
              color: '#606266',
              fontSize: 11,
              interval: 0,
              rotate: xLabels.length > 10 ? 45 : 0,
              formatter: value => (value.length > 10 ? value.slice(0, 10) + '…' : value)
            }
          },
          yAxis: {
            type: 'value',
            name: metricLabel,
            minInterval: 1,
            nameTextStyle: { color: '#909399', fontSize: 12 },
            splitLine: { lineStyle: { color: '#f0f2f5' } },
            axisLine: { show: false },
            axisTick: { show: false },
            axisLabel: { color: '#909399' }
          },
          series: [
            {
              name: metricLabel,
              type: 'line',
              smooth: 0.2,
              symbol: 'circle',
              symbolSize: 6,
              showSymbol: source.length <= 25,
              lineStyle: { width: 2, color: '#5b8ff9' },
              itemStyle: { color: '#5b8ff9' },
              areaStyle: {
                color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                  { offset: 0, color: 'rgba(91, 143, 249, 0.35)' },
                  { offset: 1, color: 'rgba(91, 143, 249, 0.03)' }
                ])
              },
              data: values.map((value, index) => {
                if (index < 3) {
                  return {
                    value,
                    itemStyle: { color: rankColors[index] },
                    symbolSize: 8
                  }
                }
                return value
              })
            }
          ]
        })
      }
    },
    handleResize() {
      this.updateChartWidth()
      if (this.chartInstance) {
        this.chartInstance.resize()
      }
    },
    handlePageChange(current) {
      this.page = current
      this.fetchRankings()
    },
    handleSizeChange(size) {
      this.pageSize = size
      this.page = 1
      this.fetchRankings()
    },
    resultText(row, problemId) {
      const result = row.problem_results?.[problemId]
      return result?.display || ''
    },
    resultTooltip(row, problem) {
      const title = problem.title || problem.label
      const result = row.problem_results?.[problem.id]
      if (!result || !result.attempts) return title
      const isAcm = this.ruleType === '0'
      if (result.accepted) {
        const parts = [title]
        const timeText = Number(result.accepted_time).toFixed(2)
        if (isAcm) {
          parts.push(`通过用时 ${timeText} 分钟`)
        } else {
          parts.push(`得分 ${result.score}`, `通过用时 ${timeText} 分钟`)
        }
        if (result.wrong_attempts > 0) {
          parts.push(`通过前错误 ${result.wrong_attempts} 次`)
        }
        return parts.join('；')
      }
      if (isAcm) {
        return `${title}；未通过，错误提交 ${result.wrong_attempts} 次`
      }
      return `${title}；未通过，得分 0${result.wrong_attempts > 0 ? `（错误提交 ${result.wrong_attempts} 次）` : ''}`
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

<style lang="less" scoped>
@import '@/assets/less/problem.less';

.rankings-content {
  padding: 15px;
  color: #495060;
}

.chart-card {
  margin-bottom: 16px;
  padding: 14px 16px 8px;
  background: #fff;
  border-radius: 5px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);

  .chart-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
  }

  .chart-title {
    font-size: 18px;
    font-weight: 500;
    color: #495060;
  }

  .chart-mode-switch {
    display: inline-flex;
    border: 1px solid #dcdfe6;
    border-radius: 6px;
    overflow: hidden;

    button {
      padding: 4px 14px;
      border: none;
      background: #fff;
      color: #606266;
      font-size: 13px;
      line-height: 20px;
      cursor: pointer;
      transition: all 0.2s;

      & + button {
        border-left: 1px solid #dcdfe6;
      }

      &:hover {
        color: #409eff;
      }

      &.active {
        background: #409eff;
        color: #fff;
      }
    }
  }
}

.rank-chart-scroll {
  width: 100%;
  overflow-x: auto;
  overflow-y: hidden;
}

.rank-chart {
  height: 340px;
}

.rankings-list-area {
  margin-top: 0;

  .header-left {
    display: flex;
    align-items: baseline;
    gap: 12px;
  }

  .rankings-sub {
    font-size: 14px;
    color: #909399;
  }
}

.rank-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 28px;
  height: 28px;
  border-radius: 50%;
  font-size: 14px;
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

  &.accepted {
    color: #1aaa55;
  }

  &.wrong {
    color: #f56c6c;
  }
}

.frozen-tag {
  display: inline-block;
  height: 22px;
  line-height: 22px;
  padding: 0 8px;
  border-radius: 3px;
  background-color: #f90;
  color: #fff;
  font-size: 13px;
}

.rank-hidden {
  padding: 40px 0;
  background: #fff;
  border-radius: 5px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}
</style>