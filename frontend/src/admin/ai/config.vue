<template>
  <div class="ai-admin">
    <div class="page-head">
      <div class="head-notice">
        <div class="notice-track">
          <span>知识库涉及本项目下层fastgpt接口，如没有较大错误出现，请勿修改。</span>
          <span class="notice-gap">知识库涉及本项目下层fastgpt接口，如没有较大错误出现，请勿修改。</span>
        </div>
      </div>
      <div class="head-search">
        <el-input
          v-model="keyword"
          class="search-input"
          placeholder="搜索配置名称 / 描述 / 地址"
          clearable
          @keyup.enter="handleSearch"
          @clear="handleSearch"
        />
        <el-select v-model="activeFilter" class="filter-select" placeholder="全部状态" clearable @change="handleSearch">
          <el-option label="全部状态" value="" />
          <el-option label="启用" value="1" />
          <el-option label="禁用" value="0" />
        </el-select>
        <el-button class="toolbar-btn" @click="handleSearch">搜索</el-button>
      </div>
    </div>

    <div class="card">
      <el-table v-loading="loading" :data="list" empty-text="暂无AI配置" style="width: 100%">
        <el-table-column label="ID" width="80" align="center">
          <template #default="{ row }">{{ row.id }}</template>
        </el-table-column>
        <el-table-column label="名称" min-width="150" align="center" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="title-cell" :class="{ clickable: canEdit }" @click="openEdit(row)">{{ row.name }}</span>
          </template>
        </el-table-column>
        <el-table-column label="描述" min-width="200" align="center" show-overflow-tooltip>
          <template #default="{ row }">{{ row.description || '-' }}</template>
        </el-table-column>
        <el-table-column label="接口地址" min-width="240" align="center" show-overflow-tooltip>
          <template #default="{ row }">{{ row.ip || '-' }}</template>
        </el-table-column>
        <el-table-column label="应用 ID" min-width="180" align="center" show-overflow-tooltip>
          <template #default="{ row }">{{ row.app_id || '-' }}</template>
        </el-table-column>
        <el-table-column label="API Key" min-width="200" align="center" show-overflow-tooltip>
          <template #default="{ row }">{{ row.api_key || '-' }}</template>
        </el-table-column>
        <el-table-column label="会话数" width="100" align="center">
          <template #default="{ row }">{{ row.chat_count ?? 0 }}</template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <span class="tag-item" :class="row.is_active ? 'status-active' : 'status-inactive'">
              {{ row.is_active ? '启用' : '禁用' }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="启用" width="90" align="center">
          <template #default="{ row }">
            <el-switch
              :model-value="row.is_active"
              :loading="row.toggling"
              :disabled="!canEdit"
              @change="(value) => toggleActive(row, value)"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" align="center">
          <template #default="{ row }">
            <el-button v-if="canEdit" class="action-btn action-edit" @click="openEdit(row)">编辑</el-button>
            <el-button v-if="canDelete" class="action-btn action-delete" @click="removeConfig(row)">删除</el-button>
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

    <el-dialog v-model="dialogVisible" title="编辑AI配置" width="520px">
      <el-form :model="form" label-width="96px">
        <el-form-item label="名称" required>
          <el-input v-model="form.name" placeholder="请输入配置名称" maxlength="100" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入配置描述" />
        </el-form-item>
        <el-form-item label="接口地址" required>
          <el-input v-model="form.ip" placeholder="例如 http://host:3000/api/v2/chat/completions" maxlength="200" />
        </el-form-item>
        <el-form-item label="应用 ID">
          <el-input v-model="form.app_id" placeholder="FastGPT 应用 URL 中的 appId（新版接口需要）" maxlength="100" />
        </el-form-item>
        <el-form-item label="API Key" required>
          <el-input v-model="form.api_key" placeholder="请输入应用 API Key 或个人密钥" maxlength="100" />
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
import aiApi from '@/admin/api/ai'

const EMPTY_FORM = {
  id: null,
  name: '',
  description: '',
  ip: '',
  app_id: '',
  api_key: ''
}

export default {
  name: 'AdminAiConfig',
  computed: {
    canEdit() {
      return useStore().hasPerm('ai_config', 'edit')
    },
    canDelete() {
      return useStore().hasPerm('ai_config', 'delete')
    }
  },
  data() {
    return {
      list: [],
      total: 0,
      page: 1,
      pageSize: 10,
      keyword: '',
      activeFilter: '',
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
    fetchList() {
      this.loading = true
      aiApi.getConfigs({
        page: this.page,
        size: this.pageSize,
        keyword: this.keyword.trim(),
        is_active: this.activeFilter
      })
        .then(res => {
          const result = res || {}
          if (result.code !== 200 && result.code !== 0) {
            ElMessage.error(result.msg || 'AI配置列表加载失败')
            return
          }
          const data = result.data || {}
          this.list = (data.configs || []).map((item) => ({ ...item, toggling: false }))
          this.total = data.total || 0
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || 'AI配置列表加载失败')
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
        name: row.name || '',
        description: row.description || '',
        ip: row.ip || '',
        app_id: row.app_id || '',
        api_key: row.api_key || ''
      }
      this.dialogVisible = true
    },

    submitForm() {
      const name = (this.form.name || '').trim()
      const ip = (this.form.ip || '').trim()
      const apiKey = (this.form.api_key || '').trim()
      if (!name) {
        ElMessage.warning('请输入配置名称')
        return
      }
      if (!ip) {
        ElMessage.warning('请输入接口地址')
        return
      }
      if (!/^https?:\/\//.test(ip)) {
        ElMessage.warning('接口地址必须以 http:// 或 https:// 开头')
        return
      }
      if (!apiKey) {
        ElMessage.warning('请输入 API Key')
        return
      }
      const payload = {
        name,
        description: (this.form.description || '').trim(),
        ip,
        app_id: (this.form.app_id || '').trim(),
        api_key: apiKey
      }
      this.saving = true
      aiApi.updateConfig(this.form.id, payload)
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

    toggleActive(row, value) {
      const previous = row.is_active
      row.is_active = value
      row.toggling = true
      aiApi.updateConfigActive(row.id, value)
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            row.is_active = previous
            ElMessage.error(result.msg || '状态更新失败')
            return
          }
          if (result.data && result.data.config) {
            Object.assign(row, result.data.config)
          }
          ElMessage.success(result.msg || (value ? 'AI配置已启用' : 'AI配置已禁用'))
        })
        .catch(error => {
          row.is_active = previous
          ElMessage.error(error?.response?.data?.msg || '状态更新失败')
        })
        .finally(() => {
          row.toggling = false
        })
    },

    removeConfig(row) {
      ElMessageBox.confirm(
        `确定删除AI配置「${row.name}」吗？删除后关联的历史会话将无法继续使用该知识库。`,
        '删除确认',
        {
          type: 'warning',
          confirmButtonText: '删除',
          cancelButtonText: '取消'
        }
      )
        .then(() => aiApi.deleteConfig(row.id))
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '删除失败')
            return
          }
          ElMessage.success('AI配置已删除')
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
.ai-admin {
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
  animation: notice-scroll 18s linear infinite;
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

.head-search {
  display: flex;
  align-items: center;
  flex-shrink: 0;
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
  color: #fff;
  font-size: 14px;
  text-align: center;
  border: none;
}

.tag-item.status-active {
  background-color: #19be6b;
}

.tag-item.status-inactive {
  background-color: #f90;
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