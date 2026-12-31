<template>
  <div class="user-detail">
    <div class="page-head">
      <el-button class="back-btn" @click="goBack">返回</el-button>
      <el-button type="primary" class="toolbar-btn" :loading="saving" @click="submit">
        保存
      </el-button>
    </div>

    <div class="card" v-loading="loading">
      <div class="user-head">
        <el-avatar :size="64" :src="resolveAvatar(info.avatar)">
          {{ (info.username || 'U').charAt(0).toUpperCase() }}
        </el-avatar>
        <div class="user-head-info">
          <div class="user-name">{{ info.username || '-' }}</div>
          <div class="user-sub">{{ info.email || '未设置邮箱' }}</div>
        </div>
        <div class="user-tags">
          <span class="tag-item" :class="roleClass(info.admin_type)">{{ roleText(info.admin_type) }}</span>
          <span class="tag-item" :class="info.is_disabled ? 'status-disabled' : 'status-normal'">
            {{ info.is_disabled ? '已禁用' : '正常' }}
          </span>
        </div>
      </div>

      <div class="section-title">基本信息</div>
      <el-descriptions :column="2" border class="detail-desc">
        <el-descriptions-item label="ID">{{ info.id }}</el-descriptions-item>
        <el-descriptions-item label="用户名">{{ info.username || '-' }}</el-descriptions-item>
        <el-descriptions-item label="邮箱">{{ info.email || '-' }}</el-descriptions-item>
        <el-descriptions-item label="角色">{{ roleText(info.admin_type) }}</el-descriptions-item>
        <el-descriptions-item label="状态">{{ info.is_disabled ? '已禁用' : '正常' }}</el-descriptions-item>
        <el-descriptions-item label="账号启用">{{ info.is_active ? '启用' : '禁用' }}</el-descriptions-item>
        <el-descriptions-item label="题目权限">{{ info.problem_permission || '-' }}</el-descriptions-item>
        <el-descriptions-item label="通过题目数">{{ info.accepted_number ?? 0 }}</el-descriptions-item>
        <el-descriptions-item label="提交次数">{{ info.submission_number ?? 0 }}</el-descriptions-item>
        <el-descriptions-item label="最后登录">
          {{ info.last_login ? formatDate(info.last_login) : '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="注册时间">
          {{ info.create_time ? formatDate(info.create_time) : '-' }}
        </el-descriptions-item>
      </el-descriptions>

      <div class="section-title">编辑信息</div>
      <el-form :model="form" label-width="88px" class="edit-form">
        <el-form-item label="邮箱">
          <el-input v-model="form.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="真实姓名">
          <el-input v-model="form.real_name" placeholder="请输入真实姓名" />
        </el-form-item>
        <el-form-item label="学校">
          <el-input v-model="form.school" placeholder="请输入学校" />
        </el-form-item>
        <el-form-item label="专业">
          <el-input v-model="form.major" placeholder="请输入专业" />
        </el-form-item>
        <el-form-item label="常用语言">
          <el-input v-model="form.language" placeholder="请输入常用语言" />
        </el-form-item>
        <el-form-item label="GitHub">
          <el-input v-model="form.github" placeholder="请输入 GitHub 地址" />
        </el-form-item>
        <el-form-item label="博客">
          <el-input v-model="form.blog" placeholder="请输入博客地址" />
        </el-form-item>
        <el-form-item label="个性签名">
          <el-input v-model="form.mood" type="textarea" :rows="3" placeholder="请输入个性签名" />
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script>
import { ElMessage } from 'element-plus'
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

const EMPTY_FORM = {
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
  name: 'AdminUserDetail',
  data() {
    return {
      loading: false,
      saving: false,
      info: {},
      form: { ...EMPTY_FORM }
    }
  },
  mounted() {
    this.fetchDetail()
  },
  methods: {
    formatDate,

    goBack() {
      this.$router.push('/admin/users')
    },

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

    fetchDetail() {
      this.loading = true
      userApi.getUserDetail(this.$route.params.id)
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '用户详情加载失败')
            return
          }
          const user = result.data?.user || {}
          this.info = user
          this.form = {
            email: user.email || '',
            real_name: user.real_name || '',
            school: user.school || '',
            major: user.major || '',
            language: user.language || '',
            github: user.github || '',
            blog: user.blog || '',
            mood: user.mood || ''
          }
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '用户详情加载失败')
        })
        .finally(() => {
          this.loading = false
        })
    },

    submit() {
      this.saving = true
      userApi.updateUser(this.$route.params.id, { ...this.form })
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '保存失败')
            return
          }
          ElMessage.success('用户信息已更新')
          this.fetchDetail()
        })
        .catch(error => {
          const data = error?.response?.data || {}
          ElMessage.error(data.msg || data.detail || '保存失败')
        })
        .finally(() => {
          this.saving = false
        })
    }
  }
}
</script>

<style scoped>
.user-detail {
  display: flex;
  flex-direction: column;
  gap: 16px;
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Arial, sans-serif;
}

.page-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.back-btn,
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
  padding: 20px 24px 24px;
}

.user-head {
  display: flex;
  align-items: center;
  gap: 14px;
  padding-bottom: 18px;
  border-bottom: 1px solid #f0f2f6;
}

.user-head-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
  flex: 1;
}

.user-name {
  font-size: 20px;
  font-weight: 600;
  color: #1f2430;
}

.user-sub {
  font-size: 14px;
  color: #8c95a6;
}

.user-tags {
  display: flex;
  align-items: center;
  gap: 8px;
}

.section-title {
  margin: 20px 0 12px;
  font-size: 16px;
  font-weight: 600;
  color: #1f2430;
}

.detail-desc :deep(.el-descriptions__label) {
  width: 110px;
  color: #6b7280;
  background-color: #fafbfd;
}

.detail-desc :deep(.el-descriptions__content) {
  color: #1f2430;
}

.edit-form {
  max-width: 640px;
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
</style>