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
    </div>

    <div class="card">
      <el-table v-loading="loading" :data="list" empty-text="暂无用户" style="width: 100%">
        <el-table-column label="ID" width="70" align="center" fixed="left">
          <template #default="{ row }">{{ row.id }}</template>
        </el-table-column>
        <el-table-column label="用户名" width="140" align="center" fixed="left" show-overflow-tooltip>
          <template #default="{ row }">{{ row.username }}</template>
        </el-table-column>
        <el-table-column label="邮箱" min-width="200" align="center" show-overflow-tooltip>
          <template #default="{ row }">{{ row.email || '-' }}</template>
        </el-table-column>
        <el-table-column label="角色" width="110" align="center">
          <template #default="{ row }">
            <el-tag :type="roleTagType(row.admin_type)" size="small">{{ roleText(row.admin_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.is_disabled ? 'info' : 'success'" size="small">
              {{ row.is_disabled ? '已禁用' : '正常' }}
            </el-tag>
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
        <el-table-column label="操作" width="260" align="center" fixed="right">
          <template #default="{ row }">
            <el-button link class="action-link" @click="openDetail(row)">详情</el-button>
            <el-button v-if="canEdit" link class="action-link" @click="openEdit(row)">编辑</el-button>
            <el-button
              v-if="isSuperAdmin && row.admin_type === 'Admin'"
              link
              class="action-link action-success"
              @click="assignAdmin(row)"
            >
              分配权限
            </el-button>
            <el-button
              v-if="canEdit && (row.admin_type !== 'Super Admin' || isSuperAdmin)"
              link
              class="action-link"
              @click="openResetPassword(row)"
            >
              重置密码
            </el-button>
            <el-button
              v-if="canDelete && row.admin_type !== 'Super Admin'"
              link
              class="action-link action-danger"
              @click="removeUser(row)"
            >
              删除
            </el-button>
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

    <el-dialog v-model="detailVisible" title="用户详情" width="640px">
      <div v-loading="detailLoading">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="ID">{{ detail.id }}</el-descriptions-item>
          <el-descriptions-item label="用户名">{{ detail.username }}</el-descriptions-item>
          <el-descriptions-item label="邮箱">{{ detail.email || '-' }}</el-descriptions-item>
          <el-descriptions-item label="角色">{{ roleText(detail.admin_type) }}</el-descriptions-item>
          <el-descriptions-item label="状态">{{ detail.is_disabled ? '已禁用' : '正常' }}</el-descriptions-item>
          <el-descriptions-item label="账号启用">{{ detail.is_active ? '启用' : '禁用' }}</el-descriptions-item>
          <el-descriptions-item label="题目权限">{{ detail.problem_permission || '-' }}</el-descriptions-item>
          <el-descriptions-item label="通过题目数">{{ detail.accepted_number ?? 0 }}</el-descriptions-item>
          <el-descriptions-item label="提交次数">{{ detail.submission_number ?? 0 }}</el-descriptions-item>
          <el-descriptions-item label="最后登录">
            {{ detail.last_login ? formatDate(detail.last_login) : '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="真实姓名">{{ detail.real_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="学校">{{ detail.school || '-' }}</el-descriptions-item>
          <el-descriptions-item label="专业">{{ detail.major || '-' }}</el-descriptions-item>
          <el-descriptions-item label="常用语言">{{ detail.language || '-' }}</el-descriptions-item>
          <el-descriptions-item label="GitHub">{{ detail.github || '-' }}</el-descriptions-item>
          <el-descriptions-item label="博客">{{ detail.blog || '-' }}</el-descriptions-item>
          <el-descriptions-item label="个性签名" :span="2">{{ detail.mood || '-' }}</el-descriptions-item>
          <el-descriptions-item label="注册时间" :span="2">
            {{ detail.create_time ? formatDate(detail.create_time) : '-' }}
          </el-descriptions-item>
        </el-descriptions>
      </div>
    </el-dialog>

    <el-dialog v-model="editVisible" title="编辑用户信息" width="560px">
      <el-form :model="editForm" label-width="88px">
        <el-form-item label="用户名">
          <el-input :model-value="editForm.username" disabled />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="editForm.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="真实姓名">
          <el-input v-model="editForm.real_name" placeholder="请输入真实姓名" />
        </el-form-item>
        <el-form-item label="学校">
          <el-input v-model="editForm.school" placeholder="请输入学校" />
        </el-form-item>
        <el-form-item label="专业">
          <el-input v-model="editForm.major" placeholder="请输入专业" />
        </el-form-item>
        <el-form-item label="常用语言">
          <el-input v-model="editForm.language" placeholder="请输入常用语言" />
        </el-form-item>
        <el-form-item label="GitHub">
          <el-input v-model="editForm.github" placeholder="请输入 GitHub 地址" />
        </el-form-item>
        <el-form-item label="博客">
          <el-input v-model="editForm.blog" placeholder="请输入博客地址" />
        </el-form-item>
        <el-form-item label="个性签名">
          <el-input v-model="editForm.mood" type="textarea" :rows="2" placeholder="请输入个性签名" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submitEdit">保存</el-button>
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

const ROLE_TAG_TYPE = {
  'Super Admin': 'warning',
  'Admin': 'primary',
  'Regular User': 'info'
}

const EMPTY_EDIT_FORM = {
  id: null,
  username: '',
  email: '',
  real_name: '',
  school: '',
  major: '',
  language: '',
  github: '',
  blog: '',
  mood: ''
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
      detailVisible: false,
      detailLoading: false,
      detail: {},
      editVisible: false,
      editForm: { ...EMPTY_EDIT_FORM },
      resetVisible: false,
      resetForm: { id: null, username: '', password: '' }
    }
  },
  mounted() {
    this.fetchList()
  },
  methods: {
    formatDate,

    roleText(adminType) {
      return ROLE_TEXT[adminType] || adminType || '普通用户'
    },

    roleTagType(adminType) {
      return ROLE_TAG_TYPE[adminType] || 'info'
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

    openDetail(row) {
      this.detailVisible = true
      this.detail = {}
      this.detailLoading = true
      userApi.getUserDetail(row.id)
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '用户详情加载失败')
            return
          }
          this.detail = result.data?.user || {}
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '用户详情加载失败')
        })
        .finally(() => {
          this.detailLoading = false
        })
    },

    openEdit(row) {
      this.editForm = { ...EMPTY_EDIT_FORM, id: row.id, username: row.username, email: row.email || '' }
      userApi.getUserDetail(row.id)
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '用户信息加载失败')
            return
          }
          const user = result.data?.user || {}
          this.editForm = {
            ...EMPTY_EDIT_FORM,
            ...user,
            id: row.id,
            username: user.username || row.username
          }
          this.editVisible = true
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '用户信息加载失败')
        })
    },

    submitEdit() {
      if (!this.editForm.id) return
      this.saving = true
      const payload = {
        email: this.editForm.email,
        real_name: this.editForm.real_name,
        school: this.editForm.school,
        major: this.editForm.major,
        language: this.editForm.language,
        github: this.editForm.github,
        blog: this.editForm.blog,
        mood: this.editForm.mood
      }
      userApi.updateUser(this.editForm.id, payload)
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '保存失败')
            return
          }
          ElMessage.success('用户信息已更新')
          this.editVisible = false
          this.fetchList()
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '保存失败')
        })
        .finally(() => {
          this.saving = false
        })
    },

    assignAdmin(row) {
      ElMessageBox.confirm(
        `确定将用户「${row.username}」设为管理员吗？将默认拥有所有模块的查看权限，可前往权限列表继续配置。`,
        '分配管理权限',
        {
          type: 'warning',
          confirmButtonText: '确定',
          cancelButtonText: '取消'
        }
      )
        .then(() => userApi.assignAdmin(row.id))
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '分配权限失败')
            return
          }
          ElMessage.success(result.msg || '已分配管理员权限')
          this.fetchList()
          this.$router.push({ path: '/admin/permissions', query: { userId: row.id } })
        })
        .catch(error => {
          if (error === 'cancel' || error === 'close') return
          ElMessage.error(error?.response?.data?.msg || '分配权限失败')
        })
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

.action-link {
  margin: 0 5px;
  padding: 0;
  height: auto;
  font-size: 14px;
  color: #2f6bff;
}

.action-link:hover {
  color: #1f57e6;
}

.action-success {
  color: #16a34a;
}

.action-success:hover {
  color: #15803d;
}

.action-danger {
  color: #ef4444;
}

.action-danger:hover {
  color: #dc2626;
}
</style>