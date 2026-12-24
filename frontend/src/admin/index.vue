<template>
  <div class="dashboard">
    <!-- 统计卡片 -->
    <section class="stat-grid">
      <div v-for="item in statCards" :key="item.label" class="card stat-card">
        <div class="stat-info">
          <p class="stat-label">{{ item.label }}</p>
          <p class="stat-value">{{ item.value }}</p>
          <p class="stat-delta">{{ item.delta }}</p>
        </div>
        <div class="stat-icon">
          <el-icon><component :is="item.icon" /></el-icon>
        </div>
      </div>
    </section>

    <!-- 图表区域 -->
    <section class="chart-row">
      <div class="chart-col">
        <div class="card chart-card">
          <div ref="barRef" class="chart chart--bar"></div>
        </div>

        <div class="card overview-card">
          <div class="card-head">
            <h3 class="card-title">用户概述</h3>
            <span class="delta-up">比上周 +23%</span>
          </div>
          <p class="card-desc">我们为您创建了多个选项，可将它们组合在一起并定制为像素完美的页面。</p>
          <div class="overview-grid">
            <div v-for="(o, i) in overview" :key="i" class="overview-item">
              <p class="overview-value">{{ o.value }}</p>
              <p class="overview-label">{{ o.label }}</p>
            </div>
          </div>
        </div>
      </div>

      <div class="card chart-card">
        <div class="card-head">
          <h3 class="card-title">访问量</h3>
          <div class="tag-row">
            <span class="tag">今年</span>
            <span class="delta-up">增长 +15%</span>
          </div>
        </div>
        <div ref="lineRef" class="chart chart--line"></div>
      </div>
    </section>

    <!-- 底部三列 -->
    <section class="bottom-row">
      <div class="card user-card">
        <div class="card-head head-between">
          <div class="head-titles">
            <h3 class="card-title">新用户</h3>
            <span class="delta-up">这个月新增 +20%</span>
          </div>
          <div class="tabs">
            <button
              v-for="t in tabs"
              :key="t"
              class="tab"
              :class="{ 'tab--active': activeTab === t }"
              @click="activeTab = t"
            >
              {{ t }}
            </button>
          </div>
        </div>

        <div class="user-table">
          <div class="user-row user-row--head">
            <span class="col col--avatar">头像</span>
            <span class="col col--region">地区</span>
            <span class="col col--gender">性别</span>
            <span class="col col--progress">进度</span>
          </div>
          <div v-for="u in newUsers" :key="u.name" class="user-row">
            <span class="col col--avatar">
              <el-avatar :size="28" :style="{ background: u.color }">{{ u.name.charAt(0) }}</el-avatar>
              <em class="user-name">{{ u.name }}</em>
            </span>
            <span class="col col--region">{{ u.region }}</span>
            <span class="col col--gender">{{ u.gender }}</span>
            <span class="col col--progress">
              <span class="progress"><i :style="{ width: u.progress + '%' }" /></span>
              <b class="progress-text">{{ u.progress }}%</b>
            </span>
          </div>
        </div>
      </div>

      <div class="card feed-card">
        <div class="card-head">
          <h3 class="card-title">动态</h3>
          <span class="delta-up">最新 +6</span>
        </div>
        <div class="feed-list">
          <div v-for="(f, i) in feeds" :key="i" class="feed-item">
            <p class="feed-text">
              <strong>{{ f.name }}</strong>
              <span class="feed-action">{{ f.action }}</span>
              <strong>{{ f.target }}</strong>
            </p>
            <span class="feed-time">{{ f.time }}</span>
          </div>
        </div>
      </div>

      <div class="card todo-card">
        <div class="card-head">
          <h3 class="card-title">待办事项</h3>
          <span class="delta-up">待处理 {{ pendingCount }}</span>
        </div>
        <div class="todo-list">
          <label v-for="(t, i) in todos" :key="i" class="todo-item">
            <el-checkbox v-model="t.done" />
            <span class="todo-text" :class="{ done: t.done }">{{ t.text }}</span>
            <span class="todo-time">{{ t.time }}</span>
          </label>
        </div>
      </div>
    </section>
  </div>
</template>

<script>
import { nextTick } from 'vue'
import * as echarts from 'echarts'
import { DataLine, User, Aim, UserFilled } from '@element-plus/icons-vue'

const tabs = ['本月', '上月', '今年']

const statCards = [
  { label: '总访问次数', value: '9120', delta: '较上周 +29%', icon: DataLine },
  { label: '在线访客数', value: '182', delta: '较上周 +10%', icon: User },
  { label: '点击量', value: '9520', delta: '较上周 +12%', icon: Aim },
  { label: '新用户', value: '156', delta: '较上周 +30%', icon: UserFilled }
]

const overview = [
  { value: '32k', label: '总访问量' },
  { value: '128k', label: '总访问量' },
  { value: '1.2k', label: '月访问量' },
  { value: '+5%', label: '周同比' }
]

const newUsers = [
  { name: '小鱼', region: '北京', gender: '女', progress: 60, color: '#4f7cff' },
  { name: '林夏', region: '上海', gender: '女', progress: 45, color: '#8b5cf6' },
  { name: '陈默', region: '广州', gender: '男', progress: 78, color: '#22c55e' },
  { name: '苏晚', region: '杭州', gender: '女', progress: 32, color: '#f59e0b' }
]

const feeds = [
  { name: '小鱼', action: '关注了', target: '郭淳池', time: '10 分钟前' },
  { name: '何小强', action: '发表了文章', target: 'Vue3 + TypeScript + Vite 项目实战笔记', time: '1 小时前' },
  { name: '陈默', action: '评论了', target: '动态规划入门题解', time: '3 小时前' },
  { name: '林夏', action: '点赞了', target: '后台管理系统设计规范', time: '昨天 18:20' }
]

const todos = [
  { text: '回复邮件', time: '上午 10:30', done: false },
  { text: '审核 3 条新提交的题解', time: '今天 14:00', done: false },
  { text: '更新比赛公告', time: '明天 09:00', done: true }
]

export default {
  name: 'AdminDashboard',
  data() {
    return {
      activeTab: '本月',
      tabs,
      overview,
      newUsers: newUsers.map((item) => ({ ...item })),
      feeds,
      todos: todos.map((item) => ({ ...item }))
    }
  },
  computed: {
    pendingCount() {
      return this.todos.filter((item) => !item.done).length
    }
  },
  created() {
    // 图标组件不放进 data，避免被响应式代理
    this.statCards = statCards
  },
  async mounted() {
    await nextTick()
    this.initCharts()
    window.addEventListener('resize', this.handleResize)
  },
  beforeUnmount() {
    window.removeEventListener('resize', this.handleResize)
    this.barChart && this.barChart.dispose()
    this.lineChart && this.lineChart.dispose()
    this.barChart = null
    this.lineChart = null
  },
  methods: {
    initCharts() {
      const barEl = this.$refs.barRef
      const lineEl = this.$refs.lineRef

      if (barEl) {
        this.barChart = echarts.init(barEl)
        this.barChart.setOption({
          grid: { left: 38, right: 10, top: 18, bottom: 26 },
          tooltip: { trigger: 'axis' },
          xAxis: {
            type: 'category',
            data: ['1', '2', '3', '4', '5', '6', '7', '8', '9'],
            axisLine: { show: false },
            axisTick: { show: false },
            axisLabel: { color: '#9aa1ac', fontSize: 12 }
          },
          yAxis: {
            type: 'value',
            max: 210,
            interval: 30,
            axisLine: { show: false },
            axisTick: { show: false },
            axisLabel: { color: '#9aa1ac', fontSize: 12 },
            splitLine: { lineStyle: { color: '#eef1f6', type: 'dashed' } }
          },
          series: [
            {
              type: 'bar',
              barWidth: 16,
              data: [160, 88, 120, 70, 180, 96, 158, 62, 142],
              itemStyle: { color: '#97a4f2', borderRadius: [4, 4, 0, 0] }
            }
          ]
        })
      }

      if (lineEl) {
        this.lineChart = echarts.init(lineEl)
        this.lineChart.setOption({
          grid: { left: 38, right: 14, top: 16, bottom: 26 },
          tooltip: { trigger: 'axis' },
          xAxis: {
            type: 'category',
            boundaryGap: false,
            data: ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月'],
            axisLine: { show: false },
            axisTick: { show: false },
            axisLabel: { color: '#9aa1ac', fontSize: 12 }
          },
          yAxis: {
            type: 'value',
            max: 70,
            interval: 10,
            axisLine: { show: false },
            axisTick: { show: false },
            axisLabel: { color: '#9aa1ac', fontSize: 12 },
            splitLine: { lineStyle: { color: '#eef1f6', type: 'dashed' } }
          },
          series: [
            {
              type: 'line',
              smooth: true,
              symbol: 'none',
              data: [46, 28, 40, 30, 66, 62, 42, 33, 36, 30, 22, 40],
              lineStyle: { width: 2.5, color: '#4f7cff' },
              itemStyle: { color: '#4f7cff' },
              areaStyle: {
                color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                  { offset: 0, color: 'rgba(79, 124, 255, 0.22)' },
                  { offset: 1, color: 'rgba(79, 124, 255, 0)' }
                ])
              }
            }
          ]
        })
      }
    },
    handleResize() {
      this.barChart && this.barChart.resize()
      this.lineChart && this.lineChart.resize()
    }
  }
}
</script>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.card {
  background-color: #fff;
  border: 1px solid #eef0f5;
  border-radius: 12px;
  box-shadow: 0 1px 2px rgba(16, 24, 40, 0.04);
}

/* 统计卡片 */
.stat-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.stat-card {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  padding: 18px 20px;
}

.stat-label {
  margin: 0 0 8px;
  font-size: 13px;
  color: #8a919e;
}

.stat-value {
  margin: 0 0 8px;
  font-size: 24px;
  font-weight: 600;
  line-height: 1.1;
}

.stat-delta {
  margin: 0;
  font-size: 12px;
  color: #9aa1ac;
}

.stat-icon {
  width: 42px;
  height: 42px;
  border-radius: 12px;
  background-color: #eef2ff;
  color: #6d8bff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
}

/* 图表区 */
.chart-row {
  display: grid;
  grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr);
  gap: 16px;
  align-items: stretch;
}

.chart-col {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.chart-card {
  padding: 16px 18px;
  display: flex;
  flex-direction: column;
}

.chart--bar {
  width: 100%;
  height: 216px;
}

.chart--line {
  width: 100%;
  height: 300px;
}

.card-head {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.card-title {
  margin: 0;
  font-size: 15px;
  font-weight: 600;
}

.delta-up {
  font-size: 12px;
  color: #22c55e;
}

.card-desc {
  margin: 0 0 16px;
  font-size: 12px;
  line-height: 1.7;
  color: #9aa1ac;
}

/* 用户概述 */
.overview-card {
  padding: 16px 18px 18px;
}

.overview-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
}

.overview-value {
  margin: 0 0 4px;
  font-size: 20px;
  font-weight: 600;
}

.overview-label {
  margin: 0;
  font-size: 12px;
  color: #9aa1ac;
}

/* 访问量标题行 */
.tag-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.tag {
  font-size: 12px;
  color: #4f7cff;
  background-color: #eef2ff;
  border-radius: 6px;
  padding: 2px 8px;
}

/* 底部三列 */
.bottom-row {
  display: grid;
  grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr) minmax(0, 1fr);
  gap: 16px;
  align-items: stretch;
}

.head-between {
  justify-content: space-between;
}

.head-titles {
  display: flex;
  align-items: center;
  gap: 10px;
}

.tabs {
  display: flex;
  gap: 4px;
  padding: 3px;
  background-color: #f5f7fa;
  border-radius: 8px;
}

.tab {
  border: none;
  background: transparent;
  font-size: 12px;
  color: #6b7280;
  padding: 4px 10px;
  border-radius: 6px;
  cursor: pointer;
  font-family: inherit;
}

.tab--active {
  background-color: #fff;
  color: #1f2430;
  font-weight: 500;
  box-shadow: 0 1px 2px rgba(16, 24, 40, 0.08);
}

.user-card,
.feed-card,
.todo-card {
  padding: 16px 18px 8px;
  display: flex;
  flex-direction: column;
}

.user-table {
  display: flex;
  flex-direction: column;
}

.user-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 11px 0;
  border-top: 1px solid #f3f5f9;
  font-size: 13px;
}

.user-row--head {
  border-top: none;
  color: #9aa1ac;
  font-size: 12px;
  padding-bottom: 8px;
}

.col {
  display: flex;
  align-items: center;
}

.col--avatar {
  flex: 1.6;
  gap: 10px;
  min-width: 0;
}

.col--region {
  flex: 1;
  color: #4b5563;
}

.col--gender {
  flex: 0.7;
  color: #4b5563;
}

.col--progress {
  flex: 1.4;
  gap: 10px;
}

.user-name {
  font-style: normal;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.progress {
  flex: 1;
  height: 6px;
  border-radius: 4px;
  background-color: #f0f2f6;
  overflow: hidden;
}

.progress i {
  display: block;
  height: 100%;
  border-radius: 4px;
  background: linear-gradient(90deg, #97a4f2, #4f7cff);
}

.progress-text {
  font-size: 12px;
  font-weight: 500;
  color: #6b7280;
  width: 34px;
  text-align: right;
}

/* 动态 */
.feed-list {
  display: flex;
  flex-direction: column;
}

.feed-item {
  padding: 10px 0;
  border-top: 1px solid #f3f5f9;
}

.feed-item:first-child {
  border-top: none;
}

.feed-text {
  margin: 0 0 4px;
  font-size: 13px;
  line-height: 1.5;
  color: #1f2430;
}

.feed-text strong {
  font-weight: 500;
}

.feed-action {
  color: #9aa1ac;
  margin: 0 2px;
}

.feed-time {
  font-size: 12px;
  color: #b0b6c0;
}

/* 待办 */
.todo-list {
  display: flex;
  flex-direction: column;
}

.todo-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 0;
  border-top: 1px solid #f3f5f9;
  cursor: pointer;
}

.todo-item:first-child {
  border-top: none;
}

.todo-text {
  flex: 1;
  font-size: 13px;
  color: #1f2430;
}

.todo-text.done {
  color: #b0b6c0;
  text-decoration: line-through;
}

.todo-time {
  font-size: 12px;
  color: #b0b6c0;
}

@media (max-width: 1200px) {
  .chart-row,
  .bottom-row {
    grid-template-columns: minmax(0, 1fr);
  }

  .stat-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 640px) {
  .stat-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  .overview-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
