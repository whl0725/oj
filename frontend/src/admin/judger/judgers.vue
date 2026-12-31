<template>
  <div class="judger-admin">
    <div class="page-head">
      <div class="head-notice">
        <div class="notice-track">
          <span>判题机在项目启动时就已经配置，如需改动，请谨慎处理！创建新的判题机时会自动发生心跳连接，无须自主添加</span>
          <span class="notice-gap">判题机在项目启动时就已经配置，如需改动，请谨慎处理！创建新的判题机时会自动发生心跳连接，无须自主添加</span>
        </div>
      </div>
      <div class="head-tools">
        <div class="head-search">
          <el-input
            v-model="keyword"
            class="search-input"
            placeholder="搜索判题机名称 / IP"
            clearable
            @keyup.enter="handleSearch"
            @clear="handleSearch"
          />
          <el-select v-model="status" class="filter-select" placeholder="全部状态" clearable @change="handleSearch">
            <el-option label="全部状态" value="" />
            <el-option label="空闲" value="0" />
            <el-option label="繁忙" value="1" />
            <el-option label="离线" value="2" />
            <el-option label="已禁用" value="disabled" />
          </el-select>
          <el-button class="toolbar-btn" @click="handleSearch">搜索</el-button>
        </div>
      </div>
    </div>

    <div class="card">
      <el-table v-loading="loading" :data="list" empty-text="暂无判题机" style="width: 100%">
        <el-table-column label="ID" width="90" align="center">
          <template #default="{ row }">{{ row.id }}</template>
        </el-table-column>
        <el-table-column label="名称" min-width="160" align="center" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="title-cell" :class="{ clickable: canEdit }" @click="openEdit(row)">{{ row.server_name }}</span>
          </template>
        </el-table-column>
        <el-table-column label="服务器地址" min-width="200" align="center" show-overflow-tooltip>
          <template #default="{ row }">
            {{ row.address || `${row.server_ip}:${row.server_port}` }}
          </template>
        </el-table-column>
        <el-table-column label="状态" width="110" align="center">
          <template #default="{ row }">
            <span class="tag-item" :class="'status-' + row.status">{{ statusText(row) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="Token" min-width="140" align="center" show-overflow-tooltip>
          <template #default="{ row }">{{ row.server_token || '-' }}</template>
        </el-table-column>
        <el-table-column label="最后心跳" width="170" align="center">
          <template #default="{ row }">
            {{ row.server_HeartTime ? formatDate(row.server_HeartTime) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="170" align="center">
          <template #default="{ row }">
            {{ row.server_create_time ? formatDate(row.server_create_time) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="启用" width="90" align="center">
          <template #default="{ row }">
            <el-switch
              :model-value="!row.is_disabled"
              :loading="row.toggling"
              :disabled="!canEdit"
              @change="(value) => toggleEnabled(row, value)"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" align="center">
          <template #default="{ row }">
            <el-button v-if="canEdit" class="action-btn action-edit" @click="openEdit(row)">编辑</el-button>
            <el-button v-if="canDelete" class="action-btn action-delete" @click="removeServer(row)">删除</el-button>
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

    <el-dialog v-model="dialogVisible" title="编辑判题机" width="480px">
      <el-form :model="form" label-width="96px">
        <el-form-item label="名称" required>
          <el-input v-model="form.server_name" placeholder="请输入判题机名称" maxlength="100" />
        </el-form-item>
        <el-form-item label="服务器 IP" required>
          <el-input v-model="form.server_ip" placeholder="例如 127.0.0.1" maxlength="100" />
        </el-form-item>
        <el-form-item label="端口" required>
          <el-input v-model="form.server_port" placeholder="例如 4399" />
        </el-form-item>
        <el-form-item label="通信 Token" required>
          <el-input v-model="form.server_token" placeholder="与判题机配置一致的 Token" maxlength="100" />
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
import judgerApi from '@/admin/api/judger'
import { formatDate } from '@/utils/format.js'

const STATUS_TEXT = {
  '0': '空闲',
  '1': '繁忙',
  '2': '离线',
  'disabled': '已禁用'
}

const EMPTY_FORM = {
  id: null,
  server_name: '',
  server_ip: '',
  server_port: '',
  server_token: ''
}

export default {
  name: 'AdminJudgers',
  computed: {
    canEdit() {
      return useStore().hasPerm('judger', 'edit')
    },
    canDelete() {
      return useStore().hasPerm('judger', 'delete')
    }
  },
  data() {
    return {
      list: [],
      total: 0,
      page: 1,
      pageSize: 10,
      keyword: '',
      status: '',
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

    statusText(row) {
      return row.status_text || STATUS_TEXT[row.status] || '离线'
    },

    fetchList() {
      this.loading = true
      judgerApi.getJudgers({
        page: this.page,
        size: this.pageSize,
        keyword: this.keyword.trim(),
        status: this.status || ''
      })
        .then(res => {
          const result = res || {}
          if (result.code !== 200 && result.code !== 0) {
            ElMessage.error(result.msg || '判题机列表加载失败')
            return
          }
          const data = result.data || {}
          this.list = (data.judgers || []).map((item) => ({ ...item, toggling: false }))
          this.total = data.total || 0
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '判题机列表加载失败')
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
        server_name: row.server_name || '',
        server_ip: row.server_ip || '',
        server_port: row.server_port ?? '',
        server_token: row.server_token || ''
      }
      this.dialogVisible = true
    },

    submitForm() {
      const name = (this.form.server_name || '').trim()
      const ip = (this.form.server_ip || '').trim()
      const portText = String(this.form.server_port ?? '').trim()
      const token = (this.form.server_token || '').trim()
      if (!name) {
        ElMessage.warning('请输入判题机名称')
        return
      }
      if (!ip) {
        ElMessage.warning('请输入服务器 IP')
        return
      }
      const port = Number(portText)
      if (!portText || !Number.isInteger(port) || port < 1 || port > 65535) {
        ElMessage.warning('端口应为 1-65535 的整数')
        return
      }
      if (!token) {
        ElMessage.warning('请输入通信 Token')
        return
      }
      const payload = {
        server_name: name,
        server_ip: ip,
        server_port: port,
        server_token: token
      }
      this.saving = true
      judgerApi.updateJudger(this.form.id, payload)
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

    toggleEnabled(row, value) {
      const previous = row.is_disabled
      row.is_disabled = !value
      row.toggling = true
      judgerApi.updateJudgerEnabled(row.id, !value)
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            row.is_disabled = previous
            ElMessage.error(result.msg || '状态更新失败')
            return
          }
          if (result.data && result.data.judger) {
            Object.assign(row, result.data.judger)
          }
          ElMessage.success(result.msg || (value ? '判题机已启用' : '判题机已禁用'))
        })
        .catch(error => {
          row.is_disabled = previous
          ElMessage.error(error?.response?.data?.msg || '状态更新失败')
        })
        .finally(() => {
          row.toggling = false
        })
    },

    removeServer(row) {
      ElMessageBox.confirm(`确定删除判题机「${row.server_name}」吗？删除后不可恢复。`, '删除确认', {
        type: 'warning',
        confirmButtonText: '删除',
        cancelButtonText: '取消'
      })
        .then(() => judgerApi.deleteJudger(row.id))
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '删除失败')
            return
          }
          ElMessage.success('判题机已删除')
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
.judger-admin {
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

.head-notice {
  flex: 1;
  min-width: 0;
  height: 40px;
  display: flex;
  align-items: center;
  overflow: hidden;
  border-radius: 8px;
  background-color: #fff8e8;
  border: 1px solid #fde8c3;
}

.notice-track {
  display: flex;
  width: max-content;
  white-space: nowrap;
  font-size: 14px;
  font-weight: 500;
  color: #d97706;
  animation: notice-scroll 20s linear infinite;
}

.notice-track span {
  padding-right: 80px;
}

.notice-track:hover {
  animation-play-state: paused;
}

@keyframes notice-scroll {
  from {
    transform: translateX(0);
  }
  to {
    transform: translateX(-50%);
  }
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

.tag-item {
  display: inline-block;
  min-width: 42px;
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

.tag-item.status-0 {
  background-color: #19be6b;
}

.tag-item.status-1 {
  background-color: #2d8cf0;
}

.tag-item.status-2 {
  background-color: #f90;
}

.tag-item.status-disabled {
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

.action-delete {
  color: #fff;
  background-color: #ef4444;
}

.action-delete:hover {
  color: #fff;
  background-color: #dc2626;
}
</style>