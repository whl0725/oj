<template>
  <div class="permission-admin">
    <div class="card">
      <div class="panel-title">管理员模块权限</div>
      <div class="panel-body">
        <div class="admin-list">
          <div
            v-for="admin in admins"
            :key="admin.id"
            class="admin-item"
            :class="{ active: admin.id === selectedId }"
            @click="selectAdmin(admin)"
          >
            <span class="admin-name">{{ admin.username }}</span>
            <span v-if="admin.is_super_admin" class="admin-tag">超管</span>
          </div>
          <div v-if="!admins.length && !loading" class="admin-empty">暂无管理员</div>
        </div>

        <div v-if="selectedId" class="perm-panel">
          <div class="perm-head">
            <span class="perm-title">{{ selectedName }} 的权限</span>
            <el-button
              type="primary"
              class="save-btn"
              :loading="saving"
              :disabled="!editable"
              @click="save"
            >
              保存
            </el-button>
          </div>

          <el-alert
            v-if="!editable"
            title="超级管理员拥有全部权限，无需配置"
            type="info"
            :closable="false"
            show-icon
          />

          <el-table :data="modules" style="width: 100%">
            <el-table-column prop="label" label="模块" min-width="160" align="center" />
            <el-table-column label="可查看" width="140" align="center">
              <template #default="{ row }">
                <el-checkbox v-model="row.view" :disabled="!editable" @change="(val) => onViewChange(row, val)" />
              </template>
            </el-table-column>
            <el-table-column label="可编辑" width="140" align="center">
              <template #default="{ row }">
                <el-checkbox v-model="row.edit" :disabled="!editable" @change="(val) => onActionChange(row, 'edit', val)" />
              </template>
            </el-table-column>
            <el-table-column label="可删除" width="140" align="center">
              <template #default="{ row }">
                <el-checkbox v-model="row.delete" :disabled="!editable" @change="(val) => onActionChange(row, 'delete', val)" />
              </template>
            </el-table-column>
          </el-table>
        </div>
        <div v-else class="perm-placeholder">请选择左侧管理员进行权限配置</div>
      </div>
    </div>
  </div>
</template>

<script>
import { ElMessage } from 'element-plus'
import permissionApi from '@/admin/api/permission'

export default {
  name: 'AdminPermissions',
  data() {
    return {
      admins: [],
      selectedId: null,
      selectedName: '',
      isSuperAdmin: false,
      modules: [],
      loading: false,
      saving: false
    }
  },
  computed: {
    editable() {
      return !!this.selectedId && !this.isSuperAdmin
    }
  },
  mounted() {
    this.fetchAdmins()
  },
  methods: {
    async fetchAdmins() {
      this.loading = true
      try {
        const res = await permissionApi.getAdmins()
        if (res.code !== 0) {
          ElMessage.error(res.msg || '管理员列表加载失败')
          return
        }
        this.admins = res.data?.admins || []
        const queryId = Number(this.$route.query.userId)
        if (queryId) {
          const target = this.admins.find((item) => item.id === queryId)
          if (target) this.selectAdmin(target)
        }
      } catch (error) {
        ElMessage.error('管理员列表加载失败')
      } finally {
        this.loading = false
      }
    },

    async selectAdmin(admin) {
      this.selectedId = admin.id
      this.selectedName = admin.username
      this.isSuperAdmin = admin.is_super_admin
      try {
        const res = await permissionApi.getAdminPermissions(admin.id)
        if (res.code !== 0) {
          ElMessage.error(res.msg || '权限加载失败')
          return
        }
        const modules = res.data?.modules || []
        this.isSuperAdmin = !!res.data?.user?.is_super_admin
        this.modules = modules.map((item) => ({
          module: item.module,
          label: item.label,
          view: item.view,
          edit: item.edit,
          delete: item.delete
        }))
      } catch (error) {
        ElMessage.error('权限加载失败')
      }
    },

    // 取消查看权限时，同时取消编辑与删除
    onViewChange(row, value) {
      if (!value) {
        row.edit = false
        row.delete = false
      }
    },

    // 编辑/删除依赖查看权限
    onActionChange(row, action, value) {
      if (value) row.view = true
    },

    async save() {
      this.saving = true
      try {
        const permissions = this.modules.map((item) => ({
          module: item.module,
          view: item.view,
          edit: item.edit,
          delete: item.delete
        }))
        const res = await permissionApi.updateAdminPermissions(this.selectedId, permissions)
        if (res.code !== 0) {
          ElMessage.error(res.msg || '保存失败')
          return
        }
        ElMessage.success('权限已保存')
      } catch (error) {
        ElMessage.error('保存失败')
      } finally {
        this.saving = false
      }
    }
  }
}
</script>

<style scoped>
.permission-admin {
  display: flex;
  flex-direction: column;
  gap: 16px;
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Arial, sans-serif;
}

.card {
  background-color: #fff;
  border: 1px solid #eef0f5;
  border-radius: 12px;
  box-shadow: 0 1px 2px rgba(16, 24, 40, 0.04);
  padding: 18px;
}

.panel-title {
  font-size: 16px;
  font-weight: 600;
  color: #1f2430;
  margin-bottom: 16px;
}

.panel-body {
  display: flex;
  gap: 20px;
  align-items: flex-start;
}

.admin-list {
  width: 220px;
  flex-shrink: 0;
  border: 1px solid #eef0f5;
  border-radius: 8px;
  padding: 6px;
  max-height: 480px;
  overflow-y: auto;
}

.admin-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 40px;
  padding: 0 12px;
  border-radius: 6px;
  font-size: 14px;
  color: #4b5563;
  cursor: pointer;
  transition: background-color 0.2s, color 0.2s;
}

.admin-item:hover {
  background-color: #f5f7fb;
}

.admin-item.active {
  background-color: #eef2ff;
  color: #4f7cff;
  font-weight: 500;
}

.admin-tag {
  font-size: 12px;
  color: #f59e0b;
}

.admin-empty {
  padding: 20px 0;
  text-align: center;
  color: #9aa1ac;
  font-size: 13px;
}

.perm-panel {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.perm-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.perm-title {
  font-size: 15px;
  font-weight: 500;
  color: #1f2430;
}

.save-btn {
  height: 36px;
  padding: 0 20px;
  font-size: 14px;
  border-radius: 8px;
}

.perm-placeholder {
  flex: 1;
  padding: 60px 0;
  text-align: center;
  color: #9aa1ac;
  font-size: 14px;
  border: 1px dashed #e5e7eb;
  border-radius: 8px;
}
</style>
