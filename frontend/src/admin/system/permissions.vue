<template>
  <div class="permission-admin">
    <div class="workspace">
      <div class="tree-card">
        <div class="tree-card-head">
          <div class="card-title">
            <el-icon><UserFilled /></el-icon>
            <span>管理员列表</span>
            <span class="count-badge">{{ admins.length }}</span>
          </div>
        </div>
        <el-input
          v-model="keyword"
          class="tree-search"
          placeholder="搜索管理员用户名"
          clearable
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <div class="admin-tree" v-loading="loading">
          <el-tree
            ref="adminTree"
            :data="treeData"
            :props="treeProps"
            node-key="id"
            default-expand-all
            highlight-current
            :current-node-key="selectedNodeKey"
            :expand-on-click-node="false"
            :filter-node-method="filterNode"
            :empty-text="loading ? '加载中...' : '暂无管理员'"
            @node-click="handleNodeClick"
          >
            <template #default="{ data }">
              <span class="tree-node" :class="{ 'is-group': data.isGroup }">
                <template v-if="data.isGroup">
                  <span class="group-dot" :class="data.isSuper ? 'dot-purple' : 'dot-blue'"></span>
                  <span class="tree-label">{{ data.label }}</span>
                  <span class="group-count">{{ data.children?.length || 0 }}</span>
                </template>
                <template v-else>
                  <el-avatar
                    :size="24"
                    :src="resolveAvatar(data.avatar)"
                    class="node-avatar"
                    :class="data.isSuperAdminUser ? 'avatar-purple' : 'avatar-blue'"
                  >
                    {{ (data.label || 'U').charAt(0).toUpperCase() }}
                  </el-avatar>
                  <span class="tree-label">{{ data.label }}</span>
                </template>
              </span>
            </template>
          </el-tree>
        </div>
      </div>

      <div class="panel-card">
        <template v-if="selectedId">
          <div class="perm-toolbar">
            <div class="perm-title">
              <el-avatar
                :size="30"
                :src="resolveAvatar(selectedAvatar)"
                class="toolbar-avatar"
                :class="isSuperAdmin ? 'avatar-purple' : 'avatar-blue'"
              >
                {{ (selectedName || 'U').charAt(0).toUpperCase() }}
              </el-avatar>
              <span>{{ selectedName }} 的权限</span>
              <span v-if="isSuperAdmin" class="super-hint">超级管理员拥有全部权限，无需配置</span>
            </div>
            <div class="selected-actions">
              <el-button class="ghost-btn" :disabled="!editable" @click="selectAll">
                <el-icon><Select /></el-icon>
                <span>全选</span>
              </el-button>
              <el-button class="ghost-btn" :disabled="!editable" @click="clearAll">
                <el-icon><CloseBold /></el-icon>
                <span>清空</span>
              </el-button>
              <el-button
                type="primary"
                class="save-btn"
                :loading="saving"
                :disabled="!editable"
                @click="save"
              >
                <el-icon><Check /></el-icon>
                <span>保存权限</span>
              </el-button>
            </div>
          </div>

          <div class="perm-list">
            <div
              v-for="(row, index) in modules"
              :key="row.module"
              class="perm-row"
              :class="{ 'is-disabled': !editable }"
            >
              <div class="module-left">
                <div class="module-icon" :class="`tone-${index % 4}`">
                  <el-icon :size="18"><component :is="moduleIcon(row.module)" /></el-icon>
                </div>
                <div class="module-text">
                  <div class="module-name">{{ row.label }}</div>
                  <div class="module-desc">{{ moduleDesc(row.module) }}</div>
                </div>
              </div>
              <el-checkbox-group
                class="perm-checks"
                :model-value="row.checked"
                :disabled="!editable"
                @update:model-value="(val) => onPermissionChange(row, val)"
              >
                <el-checkbox value="view" border>
                  <el-icon><View /></el-icon>
                  <span>查看</span>
                </el-checkbox>
                <el-checkbox value="edit" border>
                  <el-icon><EditPen /></el-icon>
                  <span>编辑</span>
                </el-checkbox>
                <el-checkbox value="delete" border>
                  <el-icon><Delete /></el-icon>
                  <span>删除</span>
                </el-checkbox>
              </el-checkbox-group>
            </div>
          </div>
        </template>
        <div v-else class="perm-placeholder">
          <div class="placeholder-icon">
            <el-icon :size="34"><Lock /></el-icon>
          </div>
          <div class="placeholder-title">请选择左侧管理员</div>
          <div class="placeholder-sub">选择后将在此处显示该管理员的模块权限配置</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ElMessage } from 'element-plus'
import {
  Bell,
  ChatDotRound,
  Check,
  CloseBold,
  Delete,
  Document,
  EditPen,
  Lock,
  MagicStick,
  Monitor,
  Search,
  Select,
  Setting,
  Trophy,
  User,
  UserFilled,
  View
} from '@element-plus/icons-vue'
import permissionApi from '@/admin/api/permission'

const MODULE_META = {
  announcement: { desc: '首页公告发布与维护', icon: Bell },
  competition: { desc: '比赛创建、榜单与参赛管理', icon: Trophy },
  problem: { desc: '题目、标签与测试用例管理', icon: Document },
  user: { desc: '用户资料与账号状态管理', icon: User },
  judger: { desc: '判题机节点与评测配置', icon: Monitor },
  ai_config: { desc: 'AI 模型与服务参数配置', icon: MagicStick },
  message: { desc: '留言查看、置顶与删除管理', icon: ChatDotRound },
  self_learning: { desc: '深度学习数据源管理与重新训练', icon: MagicStick }
}

export default {
  name: 'AdminPermissions',
  components: {
    Bell,
    Check,
    CloseBold,
    Delete,
    Document,
    EditPen,
    Lock,
    MagicStick,
    Monitor,
    Search,
    Select,
    Setting,
    Trophy,
    User,
    UserFilled,
    View
  },
  data() {
    return {
      admins: [],
      keyword: '',
      selectedId: null,
      selectedName: '',
      selectedAvatar: '',
      selectedNodeKey: '',
      isSuperAdmin: false,
      modules: [],
      loading: false,
      saving: false,
      treeProps: {
        label: 'label',
        children: 'children'
      }
    }
  },
  computed: {
    editable() {
      return !!this.selectedId && !this.isSuperAdmin
    },
    treeData() {
      const superAdmins = this.admins
        .filter((item) => item.is_super_admin)
        .map((item) => ({
          id: `user-${item.id}`,
          label: item.username,
          avatar: item.avatar,
          isSuperAdminUser: true,
          user: item
        }))
      const admins = this.admins
        .filter((item) => !item.is_super_admin)
        .map((item) => ({
          id: `user-${item.id}`,
          label: item.username,
          avatar: item.avatar,
          user: item
        }))
      const groups = []
      if (superAdmins.length) {
        groups.push({
          id: 'group-super',
          label: '超级管理员',
          isGroup: true,
          isSuper: true,
          children: superAdmins
        })
      }
      if (admins.length) {
        groups.push({
          id: 'group-admin',
          label: '管理员',
          isGroup: true,
          isSuper: false,
          children: admins
        })
      }
      return groups
    }
  },
  watch: {
    keyword(val) {
      if (this.$refs.adminTree) {
        this.$refs.adminTree.filter((val || '').trim())
      }
    }
  },
  mounted() {
    this.fetchAdmins()
  },
  methods: {
    resolveAvatar(avatar) {
      if (!avatar) return ''
      if (/^https?:\/\//.test(avatar)) return avatar
      return `http://localhost:8000${avatar}`
    },

    moduleIcon(module) {
      return MODULE_META[module]?.icon || Setting
    },

    moduleDesc(module) {
      return MODULE_META[module]?.desc || '后台管理模块'
    },

    filterNode(value, data) {
      if (!value) return true
      if (data.isGroup) return true
      return (data.label || '').toLowerCase().includes(value.toLowerCase())
    },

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

    handleNodeClick(data) {
      if (data.isGroup || !data.user) return
      this.selectAdmin(data.user)
    },

    async selectAdmin(admin) {
      this.selectedId = admin.id
      this.selectedName = admin.username
      this.selectedAvatar = admin.avatar || ''
      this.isSuperAdmin = admin.is_super_admin
      this.selectedNodeKey = `user-${admin.id}`
      this.$nextTick(() => {
        if (this.$refs.adminTree) {
          this.$refs.adminTree.setCurrentKey(this.selectedNodeKey)
        }
      })
      try {
        const res = await permissionApi.getAdminPermissions(admin.id)
        if (res.code !== 0) {
          ElMessage.error(res.msg || '权限加载失败')
          return
        }
        const modules = res.data?.modules || []
        this.isSuperAdmin = !!res.data?.user?.is_super_admin
        this.modules = modules.map((item) => {
          const checked = []
          if (item.view) checked.push('view')
          if (item.edit) checked.push('edit')
          if (item.delete) checked.push('delete')
          return {
            module: item.module,
            label: item.label,
            checked
          }
        })
      } catch (error) {
        ElMessage.error('权限加载失败')
      }
    },

    // 取消查看权限时清空编辑/删除；勾选编辑或删除时自动勾选查看
    onPermissionChange(row, nextValues) {
      const values = Array.isArray(nextValues) ? [...nextValues] : []
      const hadView = row.checked.includes('view')
      const hasView = values.includes('view')
      if (hadView && !hasView) {
        row.checked = values.filter((item) => item !== 'edit' && item !== 'delete')
        return
      }
      if (!hasView && (values.includes('edit') || values.includes('delete'))) {
        values.push('view')
      }
      row.checked = values
    },

    selectAll() {
      if (!this.editable) return
      this.modules.forEach((row) => {
        row.checked = ['view', 'edit', 'delete']
      })
    },

    clearAll() {
      if (!this.editable) return
      this.modules.forEach((row) => {
        row.checked = []
      })
    },

    async save() {
      this.saving = true
      try {
        const permissions = this.modules.map((item) => ({
          module: item.module,
          view: item.checked.includes('view'),
          edit: item.checked.includes('edit'),
          delete: item.checked.includes('delete')
        }))
        const res = await permissionApi.updateAdminPermissions(this.selectedId, permissions)
        if (res.code !== 0) {
          ElMessage.error(res.msg || '保存失败')
          return
        }
        ElMessage.success('权限已保存')
      } catch (error) {
        ElMessage.error(error?.response?.data?.msg || error?.response?.data?.detail || '保存失败')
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
  gap: 18px;
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Arial, sans-serif;
}

.workspace {
  display: flex;
  gap: 18px;
  align-items: flex-start;
}

.tree-card,
.panel-card {
  background-color: #fff;
  border: 1px solid #eef0f5;
  border-radius: 12px;
  box-shadow: 0 1px 2px rgba(16, 24, 40, 0.04);
}

.tree-card {
  width: 270px;
  flex-shrink: 0;
  padding: 16px 12px;
  box-sizing: border-box;
}

.tree-card-head {
  padding: 0 4px 12px;
}

.card-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 15px;
  font-weight: 600;
  color: #1f2430;
}

.card-title .el-icon {
  color: #4f7cff;
}

.count-badge {
  margin-left: auto;
  min-width: 22px;
  height: 20px;
  line-height: 20px;
  padding: 0 6px;
  border-radius: 10px;
  background: #eef2ff;
  color: #4f7cff;
  font-size: 12px;
  font-weight: 500;
  text-align: center;
  box-sizing: border-box;
}

.tree-search {
  margin-bottom: 10px;
}

.admin-tree {
  max-height: 520px;
  overflow-y: auto;
  min-height: 320px;
  padding-right: 2px;
}

.admin-tree :deep(.el-tree) {
  background: transparent;
}

.admin-tree :deep(.el-tree-node__content) {
  height: 40px;
  border-radius: 8px;
  font-size: 14px;
  color: #4b5563;
  margin: 2px 0;
  padding-right: 6px;
}

.admin-tree :deep(.el-tree-node__content:hover) {
  background-color: #f5f7fb;
}

.admin-tree :deep(.el-tree--highlight-current .el-tree-node.is-current > .el-tree-node__content) {
  background: linear-gradient(90deg, #eef2ff, #f5f0ff);
  color: #4f7cff;
  font-weight: 500;
}

.tree-node {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
  min-width: 0;
  padding-right: 4px;
}

.tree-node.is-group {
  font-weight: 600;
  color: #1f2430;
  font-size: 13px;
}

.group-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.dot-purple {
  background: #a855f7;
  box-shadow: 0 0 0 3px rgba(168, 85, 247, 0.16);
}

.dot-blue {
  background: #4f7cff;
  box-shadow: 0 0 0 3px rgba(79, 124, 255, 0.16);
}

.group-count {
  margin-left: auto;
  font-size: 12px;
  font-weight: 400;
  color: #9aa1ac;
}

.node-avatar {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  color: #fff;
  font-size: 12px;
  font-weight: 600;
}

.avatar-blue {
  background: linear-gradient(135deg, #4f7cff, #6f9bff);
}

.avatar-purple {
  background: linear-gradient(135deg, #a855f7, #f472b6);
}

.tree-label {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.tree-tag {
  flex-shrink: 0;
  margin-left: auto;
  padding: 1px 6px;
  border-radius: 4px;
  background: #f3e8ff;
  color: #a855f7;
  font-size: 11px;
}

.panel-card {
  flex: 1;
  min-width: 0;
  min-height: 520px;
  padding: 18px;
  box-sizing: border-box;
}

.perm-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 16px;
}

.perm-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 15px;
  font-weight: 600;
  color: #1f2430;
}

.toolbar-avatar {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  color: #fff;
  font-size: 13px;
  font-weight: 600;
}

.super-hint {
  font-size: 12px;
  font-weight: 400;
  color: #9aa1ac;
}

.selected-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.ghost-btn,
.save-btn {
  height: 34px;
  padding: 0 14px;
  font-size: 13px;
  border-radius: 8px;
}

.ghost-btn {
  background: #fff;
  border: 1px solid #dde3f0;
  color: #4b5563;
}

.save-btn {
  background: linear-gradient(135deg, #4f7cff, #7c5cff);
  border: none;
  box-shadow: 0 6px 14px rgba(79, 124, 255, 0.24);
}

.save-btn .el-icon,
.ghost-btn .el-icon {
  margin-right: 4px;
}

.perm-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.perm-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 12px 16px;
  border: 1px solid #eef0f5;
  border-radius: 10px;
  background-color: #fff;
  transition: all 0.18s ease;
}

.perm-row:hover {
  border-color: #dbe3ff;
  box-shadow: 0 6px 16px rgba(79, 124, 255, 0.08);
  transform: translateY(-1px);
}

.perm-row.is-disabled:hover {
  transform: none;
  box-shadow: none;
  border-color: #eef0f5;
}

.module-left {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.module-icon {
  width: 36px;
  height: 36px;
  border-radius: 9px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  color: #fff;
}

.tone-0 {
  background: linear-gradient(135deg, #4f7cff, #6f9bff);
}

.tone-1 {
  background: linear-gradient(135deg, #a855f7, #d946ef);
}

.tone-2 {
  background: linear-gradient(135deg, #0ea5e9, #22d3ee);
}

.tone-3 {
  background: linear-gradient(135deg, #f59e0b, #fb7185);
}

.module-text {
  min-width: 0;
}

.module-name {
  font-size: 14px;
  font-weight: 600;
  color: #1f2430;
}

.module-desc {
  margin-top: 2px;
  font-size: 12px;
  color: #9aa1ac;
}

.perm-checks {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.perm-checks :deep(.el-checkbox.is-bordered) {
  margin-right: 0;
  height: 32px;
  padding: 0 12px 0 10px;
  border-radius: 8px;
  border-color: #e5e9f2;
  background: #fafbfd;
  transition: all 0.15s ease;
}

.perm-checks :deep(.el-checkbox.is-bordered .el-checkbox__inner) {
  border-radius: 4px;
}

.perm-checks :deep(.el-checkbox.is-bordered.is-checked) {
  background: #eef2ff;
  border-color: #4f7cff;
}

.perm-checks :deep(.el-checkbox__label) {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #4b5563;
}

.perm-checks :deep(.el-checkbox.is-bordered.is-checked .el-checkbox__label) {
  color: #4f7cff;
}

.perm-placeholder {
  height: 100%;
  min-height: 420px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border: 1px dashed #e5e7eb;
  border-radius: 12px;
  background: linear-gradient(180deg, #fff, #fafbff);
}

.placeholder-icon {
  width: 68px;
  height: 68px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #eef2ff;
  color: #4f7cff;
  margin-bottom: 4px;
}

.placeholder-title {
  font-size: 15px;
  font-weight: 500;
  color: #4b5563;
}

.placeholder-sub {
  font-size: 13px;
  color: #9aa1ac;
}

@media (max-width: 1080px) {
  .workspace {
    flex-direction: column;
  }

  .tree-card {
    width: 100%;
  }
}
</style>