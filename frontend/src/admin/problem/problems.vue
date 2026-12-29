<template>
  <div class="problem-admin">
    <div class="page-head">
      <div class="head-search">
        <el-input
          v-model="keyword"
          class="search-input"
          placeholder="搜索题目标题 / ID"
          clearable
          @keyup.enter="handleSearch"
          @clear="handleSearch"
        />
        <el-select v-model="difficulty" class="filter-select" placeholder="全部难度" clearable @change="handleSearch">
          <el-option label="全部难度" value="" />
          <el-option label="简单" value="1" />
          <el-option label="中等" value="2" />
          <el-option label="困难" value="3" />
        </el-select>
        <el-button class="toolbar-btn" @click="handleSearch">搜索</el-button>
      </div>
      <div class="head-actions">
        <el-button v-if="canEdit" type="primary" class="toolbar-btn" @click="openCreate">新建题目</el-button>
      </div>
    </div>

    <div class="card">
      <el-table v-loading="loading" :data="list" empty-text="暂无题目" style="width: 100%">
        <el-table-column label="ID" width="90" align="center">
          <template #default="{ row }">{{ row._id }}</template>
        </el-table-column>
        <el-table-column label="标题" min-width="240" align="center" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="title-cell" :class="{ clickable: canEdit }" @click="openEdit(row)">{{ row.title }}</span>
          </template>
        </el-table-column>
        <el-table-column label="难度" width="100" align="center">
          <template #default="{ row }">
            <span v-if="row.difficulty == '1'" class="tag-item easy">Easy</span>
            <span v-else-if="row.difficulty == '2'" class="tag-item med">Med</span>
            <span v-else-if="row.difficulty == '3'" class="tag-item hard">Hard</span>
            <span v-else class="muted">-</span>
          </template>
        </el-table-column>
        <el-table-column label="模式" width="100" align="center">
          <template #default="{ row }">
            <span v-if="row.mode" class="tag-item mode-tag" :class="'mode-' + String(row.mode).toLowerCase()">{{ row.mode }}</span>
            <span v-else class="muted">-</span>
          </template>
        </el-table-column>
        <el-table-column label="标签" min-width="160" align="center">
          <template #default="{ row }">
            <template v-if="row.tags && row.tags.length">
              <span v-for="tag in row.tags" :key="tag.id" class="problem-tag">{{ tag.name }}</span>
            </template>
            <span v-else class="muted">-</span>
          </template>
        </el-table-column>
        <el-table-column label="通过 / 提交" width="130" align="center">
          <template #default="{ row }">
            {{ row.accepted_number ?? 0 }} / {{ row.submission_number ?? 0 }}
          </template>
        </el-table-column>
        <el-table-column label="可见" width="90" align="center">
          <template #default="{ row }">
            <el-switch
              :model-value="row.visible"
              :loading="row.toggling"
              :disabled="!canEdit"
              :before-change="() => beforeVisibleChange(row)"
              @change="(value) => toggleVisible(row, value)"
            />
          </template>
        </el-table-column>
        <el-table-column label="更新时间" width="170" align="center">
          <template #default="{ row }">
            {{ formatDate(row.last_update_time || row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" align="center">
          <template #default="{ row }">
            <el-button v-if="canEdit" class="action-btn action-edit" @click="openEdit(row)">编辑</el-button>
            <el-button v-if="canDelete" class="action-btn action-delete" @click="removeProblem(row)">删除</el-button>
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
import problemApi from '@/admin/api/problem'
import { formatDate } from '@/utils/format.js'

export default {
  name: 'AdminProblems',
  computed: {
    canEdit() {
      return useStore().hasPerm('problem', 'edit')
    },
    canDelete() {
      return useStore().hasPerm('problem', 'delete')
    }
  },
  data() {
    return {
      list: [],
      total: 0,
      page: 1,
      pageSize: 10,
      keyword: '',
      difficulty: '',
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
      problemApi.getProblems({
        page: this.page,
        size: this.pageSize,
        keyword: this.keyword.trim(),
        difficulty: this.difficulty
      })
        .then(res => {
          if (res.code !== 200 && res.code !== 0) {
            ElMessage.error(res.msg || '题目列表加载失败')
            return
          }
          const data = res.data || {}
          this.list = (data.problems || []).map((item) => ({ ...item, toggling: false }))
          this.total = data.total || 0
        })
        .catch(error => {
          console.error(error)
          ElMessage.error('题目列表加载失败，请检查后端接口是否已实现')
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
      this.$router.push('/admin/problems/create')
    },

    openEdit(row) {
      if (!this.canEdit) return
      this.$router.push(`/admin/problems/edit/${row.id}`)
    },

    beforeVisibleChange(row) {
      // 只有从不可见切到可见时才校验测试用例
      if (!row.visible && !(row.testcase_count > 0)) {
        ElMessage.warning('该题目没有对应的测试用例，无法设为可见')
        return false
      }
      return true
    },

    toggleVisible(row, value) {
      const previous = row.visible
      row.visible = value
      row.toggling = true
      problemApi.updateProblemVisible(row.id, value)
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

    removeProblem(row) {
      ElMessageBox.confirm(`确定删除题目「${row.title}」吗？删除后不可恢复。`, '删除确认', {
        type: 'warning',
        confirmButtonText: '删除',
        cancelButtonText: '取消'
      })
        .then(() => problemApi.deleteProblem(row.id))
        .then(res => {
          const result = res || {}
          if (result.code !== 0) {
            ElMessage.error(result.msg || '删除失败')
            return
          }
          ElMessage.success('题目已删除')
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
.problem-admin {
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
  text-transform: capitalize;
  border: none;
}

.tag-item.med {
  min-width: 42px;
}

.tag-item.easy {
  background-color: #19be6b;
}

.tag-item.hard {
  background-color: #f90;
}

.mode-tag {
  background-color: #595959;
}

.mode-tag.mode-oi {
  background-color: #b45309;
}

.mode-tag.mode-acm {
  background-color: #722ed1;
}

.problem-tag {
  display: inline-block;
  margin-right: 10px;
  background: transparent;
  border: none;
  color: #1f2430;
  font-size: 16px;
}

.muted {
  color: #9aa1ac;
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

.action-delete {
  color: #fff;
  background-color: #ef4444;
}

.action-delete:hover {
  color: #fff;
  background-color: #dc2626;
}

</style>
