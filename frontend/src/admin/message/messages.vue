<template>
  <div class="message-admin">
    <div class="page-head">
      <div class="head-tools">
        <div class="head-search">
          <el-input
            v-model="keyword"
            class="search-input"
            placeholder="搜索留言内容 / 用户"
            clearable
            @keyup.enter="handleSearch"
            @clear="handleSearch"
          />
          <el-select v-model="pinnedFilter" class="filter-select" placeholder="全部状态" clearable @change="handleSearch">
            <el-option label="全部状态" value="" />
            <el-option label="已置顶" value="1" />
            <el-option label="未置顶" value="0" />
          </el-select>
          <el-button class="toolbar-btn" @click="handleSearch">搜索</el-button>
        </div>
      </div>
    </div>

    <div class="card">
      <el-table v-loading="loading" :data="list" empty-text="暂无留言" style="width: 100%">
        <el-table-column label="ID" width="90" align="center">
          <template #default="{ row }">{{ row.id }}</template>
        </el-table-column>
        <el-table-column label="留言内容" min-width="360" align="center" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="title-cell" :class="{ clickable: canEdit }" @click="openEdit(row)">{{ row.content }}</span>
          </template>
        </el-table-column>
        <el-table-column label="留言用户" width="160" align="center" show-overflow-tooltip>
          <template #default="{ row }">{{ row.author || '-' }}</template>
        </el-table-column>
        <el-table-column label="置顶" width="100" align="center">
          <template #default="{ row }">
            <el-switch
              :model-value="row.is_pinned"
              :loading="row.toggling"
              :disabled="!canEdit"
              @change="(value) => togglePinned(row, value)"
            />
          </template>
        </el-table-column>
        <el-table-column label="留言时间" width="180" align="center">
          <template #default="{ row }">
            {{ row.created_at ? formatDate(row.created_at) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" align="center">
          <template #default="{ row }">
            <el-button v-if="canEdit" class="action-btn action-edit" @click="openEdit(row)">编辑</el-button>
            <el-button v-if="canDelete" class="action-btn action-delete" @click="removeMessage(row)">删除</el-button>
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

    <el-dialog v-model="dialogVisible" title="编辑留言" width="520px">
      <el-form :model="form" label-width="88px">
        <el-form-item label="留言内容" required>
          <el-input
            v-model="form.content"
            type="textarea"
            :rows="5"
            maxlength="200"
            show-word-limit
            resize="none"
            placeholder="请输入留言内容"
          />
        </el-form-item>
        <el-form-item label="是否置顶">
          <el-switch v-model="form.is_pinned" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submitForm">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ElMessage, ElMessageBox } from 'element-plus'
import { useStore } from '@/store/user'
import messageApi from '@/admin/api/message'
import { formatDate } from '@/utils/format.js'

const EMPTY_FORM = {
  id: null,
  content: '',
  is_pinned: false
}

export default {
  name: 'AdminMessages',
  computed: {
    canEdit() {
      return useStore().hasPerm('message', 'edit')
    },
    canDelete() {
      return useStore().hasPerm('message', 'delete')
    }
  },
  data() {
    return {
      list: [],
      total: 0,
      page: 1,
      pageSize: 10,
      keyword: '',
      pinnedFilter: '',
      loading: false,
      dialogVisible: false,
      saving: false,
      form: { ...EMPTY_FORM }
    }
  },
  mounted() {
    this.fetchList()
  },
  methods: {
    formatDate,

    fetchList() {
      this.loading = true
      messageApi.getMessages({
        page: this.page,
        size: this.pageSize,
        keyword: this.keyword.trim(),
        is_pinned: this.pinnedFilter || ''
      })
        .then(res => {
          const result = res || {}
          if (result.code !== 200 && result.code !== 0) {
            ElMessage.error(result.msg || '留言列表加载失败')
            return
          }
          const data = result.data || {}
          this.list = (data.notes || []).map((item) => ({ ...item, toggling: false }))
          this.total = data.total || 0
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '留言列表加载失败')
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

    openEdit(row) {
      if (!this.canEdit) return
      this.form = {
        id: row.id,
        content: row.content || '',
        is_pinned: !!row.is_pinned
      }
      this.dialogVisible = true
    },

    submitForm() {
      const content = (this.form.content || '').trim()
      if (!content) {
        ElMessage.warning('请输入留言内容')
        return
      }
      if (content.length > 200) {
        ElMessage.warning('留言内容不能超过 200 个字符')
        return
      }
      this.saving = true
      messageApi.updateMessage(this.form.id, {
        content,
        is_pinned: this.form.is_pinned
      })
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '保存失败')
            return
          }
          ElMessage.success(result.msg || '保存成功')
          this.dialogVisible = false
          this.fetchList()
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '保存失败')
        })
        .finally(() => {
          this.saving = false
        })
    },

    togglePinned(row, value) {
      const previous = row.is_pinned
      row.is_pinned = value
      row.toggling = true
      messageApi.updateMessagePinned(row.id, value)
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            row.is_pinned = previous
            ElMessage.error(result.msg || '状态更新失败')
            return
          }
          ElMessage.success(result.msg || (value ? '留言已置顶' : '已取消置顶'))
          this.fetchList()
        })
        .catch(error => {
          row.is_pinned = previous
          ElMessage.error(error?.response?.data?.msg || '状态更新失败')
        })
        .finally(() => {
          row.toggling = false
        })
    },

    removeMessage(row) {
      ElMessageBox.confirm('确定删除该条留言吗？删除后不可恢复。', '删除确认', {
        type: 'warning',
        confirmButtonText: '删除',
        cancelButtonText: '取消'
      })
        .then(() => messageApi.deleteMessage(row.id))
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '删除失败')
            return
          }
          ElMessage.success('留言已删除')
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
.message-admin {
  display: flex;
  flex-direction: column;
  gap: 16px;
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Arial, sans-serif;
}

.page-head {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 16px;
}

.head-tools {
  display: flex;
  align-items: center;
  flex-shrink: 0;
  gap: 10px;
}

.head-search {
  display: flex;
  align-items: center;
  gap: 10px;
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