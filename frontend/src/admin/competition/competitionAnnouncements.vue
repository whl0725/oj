<template>
  <div class="competition-announcements">
    <div class="page-head">
      <el-button class="back-btn" @click="goBack">返回</el-button>
      <div class="head-actions">
        <el-button v-if="canEdit" class="toolbar-btn" @click="openLink">关联已有公告</el-button>
        <el-button v-if="canEdit" type="primary" class="toolbar-btn" @click="openCreate">新建公告</el-button>
      </div>
    </div>

    <div class="card">
      <el-table v-loading="loading" :data="list" empty-text="暂无比赛公告" style="width: 100%">
        <el-table-column label="标题" min-width="280" align="center" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="title-cell">{{ row.title }}</span>
          </template>
        </el-table-column>
        <el-table-column label="创建者" width="150" align="center" show-overflow-tooltip>
          <template #default="{ row }">{{ row.created_by?.username || '-' }}</template>
        </el-table-column>
        <el-table-column label="创建时间" width="180" align="center">
          <template #default="{ row }">{{ row.create_time ? formatDate(row.create_time) : '-' }}</template>
        </el-table-column>
        <el-table-column label="可见" width="100" align="center">
          <template #default="{ row }">
            <span class="tag-item" :class="row.visible ? 'tag-visible' : 'tag-hidden'">
              {{ row.visible ? '可见' : '隐藏' }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="140" align="center" fixed="right">
          <template #default="{ row }">
            <el-button v-if="canDelete" class="action-btn action-delete" @click="removeAnnouncement(row)">移除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="createVisible" title="新建公告" width="560px">
      <el-form :model="createForm" label-width="80px">
        <el-form-item label="标题" required>
          <el-input v-model="createForm.title" maxlength="120" placeholder="请输入公告标题" />
        </el-form-item>
        <el-form-item label="内容" required>
          <el-input
            v-model="createForm.content"
            type="textarea"
            :rows="7"
            placeholder="请输入公告内容，支持 HTML"
            resize="none"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submitCreate">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="linkVisible" title="关联已有公告" width="480px">
      <el-form :model="linkForm" label-width="80px">
        <el-form-item label="公告" required>
          <el-select
            v-model="linkForm.announcement_id"
            class="full-width"
            filterable
            clearable
            :loading="candidatesLoading"
            placeholder="选择要关联的公告"
          >
            <el-option
              v-for="item in candidates"
              :key="item.id"
              :label="item.title"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="linkVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submitLink">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ElMessage, ElMessageBox } from 'element-plus'
import { useStore } from '@/store/user'
import competitionApi from '@/admin/api/competition'
import announcementApi from '@/admin/api/announcement'
import { formatDate } from '@/utils/format.js'

export default {
  name: 'AdminCompetitionAnnouncements',
  computed: {
    competitionId() {
      return this.$route.params.id
    },
    canEdit() {
      return useStore().hasPerm('competition', 'edit')
    },
    canDelete() {
      return useStore().hasPerm('competition', 'delete')
    }
  },
  data() {
    return {
      loading: false,
      saving: false,
      list: [],
      createVisible: false,
      createForm: {
        title: '',
        content: ''
      },
      linkVisible: false,
      candidatesLoading: false,
      candidates: [],
      linkForm: {
        announcement_id: ''
      }
    }
  },
  mounted() {
    this.fetchList()
  },
  methods: {
    formatDate,

    goBack() {
      this.$router.push('/admin/competition')
    },

    fetchList() {
      this.loading = true
      competitionApi.getCompetitionAnnouncements(this.competitionId)
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '比赛公告加载失败')
            return
          }
          this.list = result.data?.announcements || []
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '比赛公告加载失败')
        })
        .finally(() => {
          this.loading = false
        })
    },

    openCreate() {
      this.createForm = { title: '', content: '' }
      this.createVisible = true
    },

    submitCreate() {
      const title = (this.createForm.title || '').trim()
      const content = this.createForm.content || ''
      if (!title) {
        ElMessage.warning('请输入公告标题')
        return
      }
      if (!content.trim()) {
        ElMessage.warning('请输入公告内容')
        return
      }
      this.saving = true
      competitionApi.addCompetitionAnnouncement(this.competitionId, { title, content })
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '创建失败')
            return
          }
          ElMessage.success(result.msg || '公告已创建并关联')
          this.createVisible = false
          this.fetchList()
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '创建失败')
        })
        .finally(() => {
          this.saving = false
        })
    },

    openLink() {
      this.linkForm = { announcement_id: '' }
      this.linkVisible = true
      this.fetchCandidates()
    },

    fetchCandidates() {
      this.candidatesLoading = true
      announcementApi.getAnnouncements(1, 100, '')
        .then(res => {
          const result = res || {}
          if (result.code !== 200 && result.code !== 0) return
          const linkedIds = new Set(this.list.map((item) => item.id))
          this.candidates = (result.data?.announcements || []).filter((item) => !linkedIds.has(item.id))
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '公告列表加载失败')
        })
        .finally(() => {
          this.candidatesLoading = false
        })
    },

    submitLink() {
      if (!this.linkForm.announcement_id) {
        ElMessage.warning('请选择要关联的公告')
        return
      }
      this.saving = true
      competitionApi.addCompetitionAnnouncement(this.competitionId, { announcement_id: this.linkForm.announcement_id })
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '关联失败')
            return
          }
          ElMessage.success(result.msg || '公告已关联')
          this.linkVisible = false
          this.fetchList()
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '关联失败')
        })
        .finally(() => {
          this.saving = false
        })
    },

    removeAnnouncement(row) {
      ElMessageBox.confirm(`确定将公告「${row.title}」从比赛中移除吗？`, '移除确认', {
        type: 'warning',
        confirmButtonText: '移除',
        cancelButtonText: '取消'
      })
        .then(() => competitionApi.removeCompetitionAnnouncement(this.competitionId, row.id))
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '移除失败')
            return
          }
          ElMessage.success('公告已移除')
          this.fetchList()
        })
        .catch(error => {
          if (error === 'cancel' || error === 'close') return
          ElMessage.error(error?.response?.data?.msg || '移除失败')
        })
    }
  }
}
</script>

<style scoped>
.competition-announcements {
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

.head-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.back-btn {
  height: 40px;
  padding: 0 18px;
  font-size: 15px;
  border-radius: 8px;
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

.full-width {
  width: 100%;
}

.tag-item {
  display: inline-block;
  min-width: 42px;
  height: 22px;
  line-height: 22px;
  padding: 0 8px;
  border-radius: 3px;
  color: #fff;
  font-size: 14px;
  text-align: center;
}

.tag-visible {
  background-color: #19be6b;
}

.tag-hidden {
  background-color: #9aa1ac;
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

.action-delete {
  color: #fff;
  background-color: #ef4444;
}

.action-delete:hover {
  color: #fff;
  background-color: #dc2626;
}
</style>
