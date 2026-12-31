<template>
  <div class="user-admin">
    <div class="page-head">
      <div class="head-search">
        <el-input
          v-model="keyword"
          class="search-input"
          placeholder="搜索用户名 / 邮箱"
          clearable
          @keyup.enter="handleSearch"
          @clear="handleSearch"
        />
        <el-button class="toolbar-btn" @click="handleSearch">搜索</el-button>
      </div>
      <div class="head-actions">
        <el-button v-if="canEdit" type="primary" class="toolbar-btn" @click="openCreate">添加用户</el-button>
      </div>
    </div>

    <div class="card">
      <el-table v-loading="loading" :data="list" empty-text="暂无用户" style="width: 100%">
        <el-table-column label="头像" width="80" align="center" fixed="left">
          <template #default="{ row }">
            <el-avatar :size="34" :src="resolveAvatar(row.avatar)" class="user-avatar">
              {{ (row.username || 'U').charAt(0).toUpperCase() }}
            </el-avatar>
          </template>
        </el-table-column>
        <el-table-column label="用户名" width="140" align="center" fixed="left" show-overflow-tooltip>
          <template #default="{ row }">{{ row.username }}</template>
        </el-table-column>
        <el-table-column label="邮箱" min-width="200" align="center" show-overflow-tooltip>
          <template #default="{ row }">{{ row.email || '-' }}</template>
        </el-table-column>
        <el-table-column label="角色" width="110" align="center">
          <template #default="{ row }">
            <span class="tag-item" :class="roleClass(row.admin_type)">{{ roleText(row.admin_type) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <span class="tag-item" :class="row.is_disabled ? 'status-disabled' : 'status-normal'">
              {{ row.is_disabled ? '已禁用' : '正常' }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="通过数" width="100" align="center">
          <template #default="{ row }">{{ row.accepted_number ?? 0 }}</template>
        </el-table-column>
        <el-table-column label="提交数" width="100" align="center">
          <template #default="{ row }">{{ row.submission_number ?? 0 }}</template>
        </el-table-column>
        <el-table-column label="最后登录" width="170" align="center">
          <template #default="{ row }">
            {{ row.last_login ? formatDate(row.last_login) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="注册时间" width="170" align="center">
          <template #default="{ row }">
            {{ row.create_time ? formatDate(row.create_time) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="启用" width="90" align="center">
          <template #default="{ row }">
            <el-switch
              :model-value="row.is_active"
              :disabled="!canEdit || row.admin_type === 'Super Admin'"
              @change="(val) => toggleStatus(row, val)"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" align="center" fixed="right">
          <template #default="{ row }">
            <div class="op-cell">
              <span class="op-tag op-blue" @click="openDetail(row)">详情</span>
              <span
                v-if="canEdit && (row.admin_type !== 'Super Admin' || isSuperAdmin)"
                class="op-tag op-orange"
                @click="openResetPassword(row)"
              >
                重置密码
              </span>
              <span
                v-if="canDelete && row.admin_type !== 'Super Admin'"
                class="op-tag op-red"
                @click="removeUser(row)"
              >
                删除
              </span>
            </div>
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

    <el-dialog v-model="createVisible" title="添加用户" width="480px">
      <el-form :model="createForm" label-width="88px">
        <el-form-item label="用户名" required>
          <el-input v-model="createForm.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码" required>
          <el-input
            v-model="createForm.password"
            type="password"
            show-password
            placeholder="请输入密码（至少 6 位）"
          />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="createForm.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="createForm.admin_type" style="width: 100%">
            <el-option label="普通用户" value="Regular User" />
            <el-option v-if="isSuperAdmin" label="管理员" value="Admin" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submitCreate">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="resetVisible" title="重置密码" width="440px">
      <el-form label-width="88px">
        <el-form-item label="用户">
          <span>{{ resetForm.username }}</span>
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="resetForm.password" type="password" show-password placeholder="请输入新密码（至少 6 位）" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="resetVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submitResetPassword">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ElMessage, ElMessageBox } from 'element-plus'
import { useStore } from '@/store/user'
import userApi from '@/admin/api/user'
import { formatDate } from '@/utils/format.js'

const ROLE_TEXT = {
  'Super Admin': '超级管理员',
  'Admin': '管理员',
  'Regular User': '普通用户'
}

const ROLE_CLASS = {
  'Super Admin': 'role-super',
  'Admin': 'role-admin',
  'Regular User': 'role-regular'
}

const EMPTY_CREATE_FORM = {
  username: '',
  password: '',
  email: '',
  admin_type: 'Regular User'
}



export default {
  name: 'AdminUsers',
  computed: {
    canEdit() {
      return useStore().hasPerm('user', 'edit')
    },
    canDelete() {
      return useStore().hasPerm('user', 'delete')
    },
    isSuperAdmin() {
      return useStore().permissions.is_super_admin
    }
  },
  data() {
    return {
      list: [],
      total: 0,
      page: 1,
      pageSize: 10,
      keyword: '',
      loading: false,
      saving: false,
      createVisible: false,
      createForm: { ...EMPTY_CREATE_FORM },
      resetVisible: false,
      resetForm: { id: null, username: '', password: '' }
    }
  },
  mounted() {
    this.fetchList()
  },
  methods: {
    formatDate,

    resolveAvatar(avatar) {
      if (!avatar) return ''
      if (/^https?:\/\//.test(avatar)) return avatar
      return `http://localhost:8000${avatar}`
    },

    roleText(adminType) {
      return ROLE_TEXT[adminType] || adminType || '普通用户'
    },

    roleClass(adminType) {
      return ROLE_CLASS[adminType] || 'role-regular'
    },

    async fetchList() {
      this.loading = true
      try {
        const res = (await userApi.getUsers({
          page: this.page,
          size: this.pageSize,
          keyword: this.keyword.trim()
        })) || {}
        if (res.code !== 0 && res.code !== 200) {
          ElMessage.error(res.msg || '用户列表加载失败')
          return
        }
        const data = res.data || {}
        this.list = data.users || data.list || []
        this.total = data.total ?? this.list.length
      } catch (error) {
        ElMessage.error('用户列表加载失败，请检查后端接口是否已实现')
      } finally {
        this.loading = false
      }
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
      this.createForm = { ...EMPTY_CREATE_FORM }
      this.createVisible = true
    },

    submitCreate() {
      const username = (this.createForm.username || '').trim()
      const password = (this.createForm.password || '').trim()
      if (!username) {
        ElMessage.warning('请输入用户名')
        return
      }
      if (password.length < 6) {
        ElMessage.warning('密码长度不能少于 6 位')
        return
      }
      this.saving = true
      userApi.createUser({
        username,
        password,
        email: (this.createForm.email || '').trim(),
        admin_type: this.createForm.admin_type
      })
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '创建用户失败')
            return
          }
          ElMessage.success('用户创建成功')
          this.createVisible = false
          this.page = 1
          this.fetchList()
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '创建用户失败')
        })
        .finally(() => {
          this.saving = false
        })
    },

    openDetail(row) {
      this.$router.push(`/admin/users/${row.id}`)
    },

    toggleStatus(row, value) {
      const disabled = !value
      const actionText = disabled ? '禁用' : '启用'
      ElMessageBox.confirm(
        `确定${actionText}用户「${row.username}」吗？`,
        `${actionText}账号`,
        {
          type: 'warning',
          confirmButtonText: '确定',
          cancelButtonText: '取消'
        }
      )
        .then(() => userApi.updateUserStatus(row.id, disabled))
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || `${actionText}失败`)
            return
          }
          ElMessage.success(result.msg || `已${actionText}账号`)
          this.fetchList()
        })
        .catch(error => {
          if (error === 'cancel' || error === 'close') return
          ElMessage.error(error?.response?.data?.msg || `${actionText}失败`)
        })
    },

    openResetPassword(row) {
      if (row.admin_type === 'Super Admin' && !this.isSuperAdmin) return
      this.resetForm = { id: row.id, username: row.username, password: '' }
      this.resetVisible = true
    },

    submitResetPassword() {
      const password = (this.resetForm.password || '').trim()
      if (password.length < 6) {
        ElMessage.warning('新密码长度不能少于 6 位')
        return
      }
      this.saving = true
      userApi.resetPassword(this.resetForm.id, password)
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '重置密码失败')
            return
          }
          ElMessage.success('密码已重置')
          this.resetVisible = false
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '重置密码失败')
        })
        .finally(() => {
          this.saving = false
        })
    },

    removeUser(row) {
      ElMessageBox.confirm(`确定删除用户「${row.username}」吗？删除后不可恢复。`, '删除确认', {
        type: 'warning',
        confirmButtonText: '删除',
        cancelButtonText: '取消'
      })
        .then(() => userApi.deleteUser(row.id))
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '删除失败')
            return
          }
          ElMessage.success('用户已删除')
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
.user-admin {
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

.head-search {
  display: flex;
  align-items: center;
  gap: 10px;
}

.search-input {
  width: 260px;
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

.pager {
  display: flex;
  justify-content: flex-end;
  padding-top: 16px;
}

:deep(.el-table th.el-table__cell) {
  background-color: #fafbfd;
  color: #6b7280;
  font-weight: 500;
  font-size: 15px;
}

:deep(.el-table) {
  --el-table-border-color: #f0f2f6;
  font-size: 15px;
  font-family: inherit;
}

.user-avatar {
  background-color: #2d8cf0;
  color: #fff;
  font-size: 14px;
  font-weight: 600;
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

.role-super {
  background-color: #ef4444;
}

.role-admin {
  background-color: #722ed1;
}

.role-regular {
  background-color: #08979c;
}

.status-normal {
  background-color: #19be6b;
}

.status-disabled {
  background-color: #f90;
}

.op-cell {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 5px;
}

.op-tag {
  display: inline-block;
  min-width: 30px;
  height: 22px;
  line-height: 22px;
  padding: 0 8px;
  border-radius: 3px;
  box-sizing: border-box;
  color: #fff;
  font-size: 14px;
  text-align: center;
  cursor: pointer;
  user-select: none;
}

.op-tag:hover {
  opacity: 0.85;
}

.op-blue {
  background-color: #2d8cf0;
}

.op-green {
  background-color: #19be6b;
}

.op-purple {
  background-color: #722ed1;
}

.op-orange {
  background-color: #f90;
}

.op-red {
  background-color: #ef4444;
}
</style>