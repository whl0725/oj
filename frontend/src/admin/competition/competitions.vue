<template>
  <div class="competition-admin">
    <div class="page-head">
      <div class="head-search">
        <el-input
          v-model="keyword"
          class="search-input"
          placeholder="搜索比赛标题 / ID"
          clearable
          @keyup.enter="handleSearch"
          @clear="handleSearch"
        />
        <el-select v-model="ruleType" class="filter-select" placeholder="全部赛制" clearable @change="handleSearch">
          <el-option label="全部赛制" value="" />
          <el-option label="ACM" value="0" />
          <el-option label="OI" value="1" />
        </el-select>
        <el-select v-model="status" class="filter-select" placeholder="全部状态" clearable @change="handleSearch">
          <el-option label="全部状态" value="" />
          <el-option label="未开始" value="upcoming" />
          <el-option label="进行中" value="underway" />
          <el-option label="已结束" value="ended" />
        </el-select>
        <el-button class="toolbar-btn" @click="handleSearch">搜索</el-button>
      </div>
      <div class="head-actions">
        <el-button v-if="canEdit" type="primary" class="toolbar-btn" @click="openCreate">新建比赛</el-button>
      </div>
    </div>

    <div class="card">
      <el-table v-loading="loading" :data="list" empty-text="暂无比赛" style="width: 100%">
        <el-table-column label="标题" width="240" fixed="left" align="center" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="title-cell" :class="{ clickable: canEdit }" @click="openEdit(row)">{{ row.title }}</span>
          </template>
        </el-table-column>
        <el-table-column label="赛制" width="90" fixed="left" align="center">
          <template #default="{ row }">
            <span class="tag-item" :class="String(row.rule_type) === '0' ? 'rule-acm' : 'rule-oi'">
              {{ row.rule_text || (String(row.rule_type) === '0' ? 'ACM' : 'OI') }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="类型" width="110" align="center">
          <template #default="{ row }">
            <span class="tag-item" :class="String(row.contest_type) === '1' ? 'type-protected' : 'type-public'">
              {{ String(row.contest_type) === '1' ? '密码保护' : '公开' }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <span class="tag-item" :class="'status-' + row.status">{{ row.status_text || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="开始时间" width="170" align="center">
          <template #default="{ row }">{{ formatDate(row.start_time) }}</template>
        </el-table-column>
        <el-table-column label="结束时间" width="170" align="center">
          <template #default="{ row }">{{ formatDate(row.end_time) }}</template>
        </el-table-column>
        <el-table-column label="题目数" width="90" align="center">
          <template #default="{ row }">{{ row.problem_count ?? 0 }}</template>
        </el-table-column>
        <el-table-column label="提交数" width="90" align="center">
          <template #default="{ row }">{{ row.submission_count ?? 0 }}</template>
        </el-table-column>
        <el-table-column label="可见" width="90" align="center">
          <template #default="{ row }">
            <el-switch
              :model-value="row.visible"
              :loading="row.toggling"
              :disabled="!canEdit"
              @change="(value) => toggleVisible(row, value)"
            />
          </template>
        </el-table-column>
        <el-table-column label="是否宣传" width="100" align="center">
          <template #default="{ row }">
            <el-switch
              :model-value="row.is_promoted"
              :loading="row.promoting"
              :disabled="!canEdit"
              @change="(value) => togglePromoted(row, value)"
            />
          </template>
        </el-table-column>
        <el-table-column label="创建者" width="130" align="center" show-overflow-tooltip>
          <template #default="{ row }">{{ row.created_by?.username || '-' }}</template>
        </el-table-column>
        <el-table-column label="创建时间" width="170" align="center">
          <template #default="{ row }">{{ formatDate(row.create_time) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="420" fixed="right" align="center">
          <template #default="{ row }">
            <el-button class="action-btn action-problem" @click="openProblems(row)">题目</el-button>
            <el-button class="action-btn action-announcement" @click="openAnnouncements(row)">公告</el-button>
            <el-button v-if="row.status === 'ended'" class="action-btn action-data" @click="openData(row)">数据</el-button>
            <el-button v-if="canEdit" class="action-btn action-edit" @click="openEdit(row)">编辑</el-button>
            <el-button v-if="canDelete" class="action-btn action-delete" @click="removeCompetition(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pager">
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

<script>
import { ElMessage, ElMessageBox } from 'element-plus'
import { useStore } from '@/store/user'
import competitionApi from '@/admin/api/competition'
import { formatDate } from '@/utils/format.js'

export default {
  name: 'AdminCompetitions',
  computed: {
    canEdit() {
      return useStore().hasPerm('competition', 'edit')
    },
    canDelete() {
      return useStore().hasPerm('competition', 'delete')
    }
  },
  data() {
    return {
      list: [],
      total: 0,
      page: 1,
      pageSize: 10,
      keyword: '',
      ruleType: '',
      status: '',
      loading: false
    }
  },
  mounted() {
    this.fetchList()
  },
  methods: {
    formatDate,

    fetchList() {
      this.loading = true
      competitionApi.getCompetitions({
        page: this.page,
        size: this.pageSize,
        keyword: this.keyword.trim(),
        rule_type: this.ruleType || '',
        status: this.status || ''
      })
        .then(res => {
          const result = res || {}
          if (result.code !== 200 && result.code !== 0) {
            ElMessage.error(result.msg || '比赛列表加载失败')
            return
          }
          const data = result.data || {}
          this.list = (data.competitions || []).map((item) => ({ ...item, toggling: false, promoting: false }))
          this.total = data.total || 0
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '比赛列表加载失败')
        })
        .finally(() => {
          this.loading = false
        })
    },

    handleSearch() {
      this.page = 1
      this.fetchList()
    },

    handlePageChange(current) {
      this.page = current
      this.fetchList()
    },

    handleSizeChange(size) {
      this.pageSize = size
      this.page = 1
      this.fetchList()
    },

    openCreate() {
      this.$router.push('/admin/competition/create')
    },

    openEdit(row) {
      if (!this.canEdit) return
      this.$router.push(`/admin/competition/edit/${row.id}`)
    },

    openData(row) {
      this.$router.push(`/admin/competition/data/${row.id}`)
    },

    openProblems(row) {
      this.$router.push(`/admin/competition/problems/${row.id}`)
    },

    openAnnouncements(row) {
      this.$router.push(`/admin/competition/announcements/${row.id}`)
    },

    toggleVisible(row, value) {
      const previous = row.visible
      row.visible = value
      row.toggling = true
      competitionApi.updateCompetitionVisible(row.id, value)
        .then(res => {
          const result = res || {}
          if (result.code !== 0) {
            row.visible = previous
            ElMessage.error(result.msg || '状态更新失败')
            return
          }
          ElMessage.success(value ? '已设为可见' : '已设为不可见')
        })
        .catch(error => {
          row.visible = previous
          ElMessage.error(error?.response?.data?.msg || '状态更新失败')
        })
        .finally(() => {
          row.toggling = false
        })
    },

    togglePromoted(row, value) {
      const previous = row.is_promoted
      row.is_promoted = value
      row.promoting = true
      competitionApi.updateCompetitionPromoted(row.id, value)
        .then(res => {
          const result = res || {}
          if (result.code !== 0) {
            row.is_promoted = previous
            ElMessage.error(result.msg || '状态更新失败')
            return
          }
          ElMessage.success(value ? '已开启首页宣传' : '已关闭首页宣传')
        })
        .catch(error => {
          row.is_promoted = previous
          ElMessage.error(error?.response?.data?.msg || '状态更新失败')
        })
        .finally(() => {
          row.promoting = false
        })
    },

    removeCompetition(row) {
      ElMessageBox.confirm(`确定删除比赛「${row.title}」吗？删除后不可恢复。`, '删除确认', {
        type: 'warning',
        confirmButtonText: '删除',
        cancelButtonText: '取消'
      })
        .then(() => competitionApi.deleteCompetition(row.id))
        .then(res => {
          const result = res || {}
          if (result.code !== 0) {
            ElMessage.error(result.msg || '删除失败')
            return
          }
          ElMessage.success('比赛已删除')
          if (this.list.length === 1 && this.page > 1) this.page -= 1
          this.fetchList()
        })
        .catch(error => {
          if (error === 'cancel' || error === 'close') return
          ElMessage.error(error?.response?.data?.msg || '删除失败')
        })
    }
  }
}
</script>

<style scoped>
.competition-admin {
  display: flex;
  flex-direction: column;
  gap: 16px;
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Arial, sans-serif;
}

.page-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 16px;
}

.head-search,
.head-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.head-actions {
  flex-shrink: 0;
}

.search-input {
  width: 260px;
}

.filter-select {
  width: 140px;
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

.title-cell {
  font-size: 16px;
  font-weight: 500;
  color: #1f2430;
}

.title-cell.clickable {
  cursor: pointer;
}

.title-cell.clickable:hover {
  color: #2f6bff;
}

.tag-item {
  display: inline-block;
  min-width: 30px;
  height: 22px;
  line-height: 22px;
  padding: 0 8px;
  border-radius: 3px;
  box-sizing: border-box;
  background-color: #2d8cf0;
  color: #fff;
  font-size: 14px;
  text-align: center;
  border: none;
}

.rule-acm {
  background-color: #722ed1;
}

.rule-oi {
  background-color: #b45309;
}

.type-public {
  background-color: #19be6b;
}

.type-protected {
  background-color: #f90;
}

.status-upcoming {
  background-color: #2d8cf0;
}

.status-underway {
  background-color: #19be6b;
}

.status-ended {
  background-color: #9aa1ac;
}

.pager {
  display: flex;
  justify-content: flex-end;
  padding-top: 16px;
}

:deep(.el-table th.el-table__cell) {
  background-color: #fafbfd;
  color: #6b7280;
  font-weight: 500;
  font-size: 16px;
}

:deep(.el-table) {
  --el-table-border-color: #f0f2f6;
  font-size: 16px;
  font-family: inherit;
}

.action-btn {
  height: 32px;
  padding: 0 14px;
  font-size: 14px;
  font-weight: 500;
  border: none;
  border-radius: 8px;
  transition: background-color 0.2s ease;
}

.action-btn + .action-btn {
  margin-left: 8px;
}

.action-edit {
  color: #fff;
  background-color: #2f6bff;
}

.action-edit:hover {
  color: #fff;
  background-color: #1f57e6;
}

.action-problem {
  color: #fff;
  background-color: #2d8cf0;
}

.action-problem:hover {
  color: #fff;
  background-color: #1f7ad8;
}

.action-announcement {
  color: #fff;
  background-color: #722ed1;
}

.action-announcement:hover {
  color: #fff;
  background-color: #5b21b6;
}

.action-data {
  color: #fff;
  background-color: #19be6b;
}

.action-data:hover {
  color: #fff;
  background-color: #16a35c;
}

.action-delete {
  color: #fff;
  background-color: #ef4444;
}

.action-delete:hover {
  color: #fff;
  background-color: #dc2626;
}
</style>
