<template>
  <div class="announcement-admin">
    <div class="page-head">
      <div>
        <h2 class="page-title">
          公告管理
          <span v-if="usingMock" class="mock-tag">本地测试数据</span>
        </h2>
        <p class="page-desc">管理首页公告，支持新建、编辑、删除，以及控制公告在前台是否可见。</p>
      </div>
      <div class="head-actions">
        <el-button :loading="loading" @click="fetchList">刷新</el-button>
        <el-button type="primary" @click="openCreate">新建公告</el-button>
      </div>
    </div>

    <div class="card">
      <el-table v-loading="loading" :data="list" empty-text="暂无公告" style="width: 100%">
        <el-table-column prop="title" label="标题" min-width="240" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="title-cell">{{ row.title }}</span>
          </template>
        </el-table-column>
        <el-table-column label="创建者" width="140">
          <template #default="{ row }">
            {{ row.created_by?.username || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="170">
          <template #default="{ row }">
            {{ formatDate(row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="最后更新" width="170">
          <template #default="{ row }">
            {{ formatDate(row.last_update_time) }}
          </template>
        </el-table-column>
        <el-table-column label="可见" width="110">
          <template #default="{ row }">
            <el-switch
              :model-value="row.visible"
              :loading="row.toggling"
              @change="(value) => toggleVisible(row, value)"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" align="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
            <el-button link type="danger" @click="removeAnnouncement(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pager">
        <el-pagination
          background
          layout="total, prev, pager, next"
          :total="total"
          :page-size="pageSize"
          :current-page="page"
          @current-change="handlePageChange"
        />
      </div>
    </div>

    <el-dialog
      v-model="dialogVisible"
      :title="editingId ? '编辑公告' : '新建公告'"
      width="920px"
      top="6vh"
      destroy-on-close
      :close-on-click-modal="false"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="72px">
        <el-form-item label="标题" prop="title">
          <el-input v-model="form.title" maxlength="120" show-word-limit placeholder="请输入公告标题" />
        </el-form-item>
        <el-form-item label="可见">
          <el-switch v-model="form.visible" />
          <span class="form-tip">关闭后该公告不会在前台首页展示</span>
        </el-form-item>
        <el-form-item label="内容" prop="content">
          <RichEditor v-model="form.content" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ElMessage, ElMessageBox } from 'element-plus'
import announcementApi from '@/api/admin/announcement'
import { createMockAnnouncements } from '@/admin/mock/announcements'
import RichEditor from '@/admin/components/RichEditor.vue'
import { formatDate } from '@/utils/format.js'

export default {
  name: 'AdminAnnouncements',
  components: { RichEditor },
  data() {
    return {
      list: [],
      total: 0,
      page: 1,
      pageSize: 10,
      loading: false,
      // 后端接口未就绪时回退到本地测试数据
      usingMock: false,
      mockStore: [],
      dialogVisible: false,
      saving: false,
      editingId: null,
      form: {
        title: '',
        content: '',
        visible: true
      },
      rules: {
        title: [{ required: true, message: '请输入公告标题', trigger: 'blur' }],
        content: [
          {
            validator: (rule, value, callback) => {
              const text = (value || '').replace(/<[^>]+>/g, '').replace(/&nbsp;/g, '').trim()
              const hasImage = /<img[^>]*>/i.test(value || '')
              if (!text && !hasImage) {
                callback(new Error('请输入公告内容'))
                return
              }
              callback()
            },
            trigger: 'change'
          }
        ]
      }
    }
  },
  mounted() {
    this.fetchList()
  },
  methods: {
    formatDate,

    // 用本地测试数据渲染当前页
    renderMockPage() {
      this.usingMock = true
      this.total = this.mockStore.length
      const start = (this.page - 1) * this.pageSize
      this.list = this.mockStore
        .slice(start, start + this.pageSize)
        .map((item) => ({ ...item, toggling: false }))
    },

    loadMock(notify = false) {
      if (!this.mockStore.length) this.mockStore = createMockAnnouncements()
      this.renderMockPage()
      if (notify) ElMessage.info('后端接口未就绪，当前展示的是本地测试数据')
    },

    async fetchList() {
      this.loading = true
      try {
        const res = await announcementApi.getAnnouncements({
          page: this.page,
          page_size: this.pageSize
        })
        const payload = res.data || {}
        if (payload.code !== 0) {
          this.loadMock(true)
          return
        }
        this.usingMock = false
        const data = payload.data || {}
        this.list = (data.announcements || []).map((item) => ({ ...item, toggling: false }))
        this.total = data.total || 0
      } catch (error) {
        this.loadMock(true)
      } finally {
        this.loading = false
      }
    },

    handlePageChange(current) {
      this.page = current
      this.fetchList()
    },

    resetForm() {
      this.editingId = null
      this.form.title = ''
      this.form.content = ''
      this.form.visible = true
      this.$refs.formRef && this.$refs.formRef.clearValidate()
    },

    openCreate() {
      this.resetForm()
      this.dialogVisible = true
    },

    openEdit(row) {
      this.editingId = row.id
      this.form.title = row.title
      this.form.content = row.content || ''
      this.form.visible = row.visible
      this.dialogVisible = true
    },

    // 本地测试数据的保存逻辑（不请求后端）
    saveMock() {
      this.saving = true
      const now = new Date().toISOString()
      if (this.editingId) {
        const index = this.mockStore.findIndex((item) => item.id === this.editingId)
        if (index !== -1) {
          this.mockStore[index] = {
            ...this.mockStore[index],
            title: this.form.title,
            content: this.form.content,
            visible: this.form.visible,
            last_update_time: now
          }
        }
      } else {
        const nextId = this.mockStore.reduce((max, item) => Math.max(max, item.id), 0) + 1
        this.mockStore.unshift({
          id: nextId,
          title: this.form.title,
          content: this.form.content,
          visible: this.form.visible,
          create_time: now,
          last_update_time: now,
          created_by: { username: 'admin' }
        })
        this.page = 1
      }
      ElMessage.success(this.editingId ? '公告已更新（本地测试数据）' : '公告已创建（本地测试数据）')
      this.dialogVisible = false
      this.saving = false
      this.renderMockPage()
    },

    async submit() {
      const formRef = this.$refs.formRef
      if (!formRef) return
      await formRef.validate(async (valid) => {
        if (!valid) return
        if (this.usingMock) {
          this.saveMock()
          return
        }
        this.saving = true
        try {
          const payload = {
            title: this.form.title,
            content: this.form.content,
            visible: this.form.visible
          }
          const res = this.editingId
            ? await announcementApi.updateAnnouncement({ id: this.editingId, ...payload })
            : await announcementApi.createAnnouncement(payload)
          const result = res.data || {}
          if (result.code !== 0) {
            ElMessage.error(result.message || '保存失败')
            return
          }
          ElMessage.success(this.editingId ? '公告已更新' : '公告已创建')
          this.dialogVisible = false
          this.fetchList()
        } catch (error) {
          ElMessage.error('保存失败，请检查后端接口是否已实现')
        } finally {
          this.saving = false
        }
      })
    },

    async toggleVisible(row, value) {
      const previous = row.visible
      row.visible = value
      if (this.usingMock) {
        const target = this.mockStore.find((item) => item.id === row.id)
        if (target) target.visible = value
        ElMessage.success(value ? '已设为可见（本地测试数据）' : '已设为不可见（本地测试数据）')
        return
      }
      row.toggling = true
      try {
        const res = await announcementApi.updateVisible(row.id, value)
        const result = res.data || {}
        if (result.code !== 0) {
          row.visible = previous
          ElMessage.error(result.message || '状态更新失败')
          return
        }
        ElMessage.success(value ? '已设为可见' : '已设为不可见')
      } catch (error) {
        row.visible = previous
        ElMessage.error('状态更新失败，请检查后端接口是否已实现')
      } finally {
        row.toggling = false
      }
    },

    async removeAnnouncement(row) {
      try {
        await ElMessageBox.confirm(`确定删除公告「${row.title}」吗？删除后不可恢复。`, '删除确认', {
          type: 'warning',
          confirmButtonText: '删除',
          cancelButtonText: '取消'
        })
      } catch (error) {
        return
      }

      if (this.usingMock) {
        this.mockStore = this.mockStore.filter((item) => item.id !== row.id)
        ElMessage.success('公告已删除（本地测试数据）')
        if (this.list.length === 1 && this.page > 1) this.page -= 1
        this.renderMockPage()
        return
      }

      try {
        const res = await announcementApi.deleteAnnouncement(row.id)
        const result = res.data || {}
        if (result.code !== 0) {
          ElMessage.error(result.message || '删除失败')
          return
        }
        ElMessage.success('公告已删除')
        if (this.list.length === 1 && this.page > 1) this.page -= 1
        this.fetchList()
      } catch (error) {
        ElMessage.error('删除失败，请检查后端接口是否已实现')
      }
    }
  }
}
</script>

<style scoped>
.announcement-admin {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.page-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}

.page-title {
  margin: 0 0 6px;
  font-size: 20px;
  font-weight: 600;
}

.page-desc {
  margin: 0;
  font-size: 13px;
  color: #8a919e;
}

.mock-tag {
  margin-left: 10px;
  padding: 2px 8px;
  border-radius: 6px;
  background-color: #fff7e6;
  color: #d48806;
  font-size: 12px;
  font-weight: 400;
  vertical-align: middle;
}

.head-actions {
  display: flex;
  gap: 10px;
  flex-shrink: 0;
}

.card {
  background-color: #fff;
  border: 1px solid #eef0f5;
  border-radius: 12px;
  box-shadow: 0 1px 2px rgba(16, 24, 40, 0.04);
  padding: 8px 18px 16px;
}

.title-cell {
  font-size: 14px;
  font-weight: 500;
  color: #1f2430;
}

.pager {
  display: flex;
  justify-content: flex-end;
  padding-top: 16px;
}

.form-tip {
  margin-left: 10px;
  font-size: 12px;
  color: #9aa1ac;
}

:deep(.el-table th.el-table__cell) {
  background-color: #fafbfd;
  color: #6b7280;
  font-weight: 500;
}

:deep(.el-table) {
  --el-table-border-color: #f0f2f6;
}
</style>
