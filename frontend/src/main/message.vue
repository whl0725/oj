<template>
  <div class="message-container">
    <div class="message-header">
      <div>
        <h2>留言板</h2>
        <p class="message-sub">写下想说的话，贴在留言墙上</p>
      </div>
      <div class="header-right">
        <span class="message-count">共 {{ total }} 条留言</span>
        <el-button type="primary" round class="add-btn" @click="handleAdd">
          <el-icon><Plus /></el-icon>
          <span>添加留言</span>
        </el-button>
      </div>
    </div>

    <div v-loading="loading" class="note-wall">
      <el-card
        v-for="(note, index) in notes"
        :key="note.id"
        class="note-card"
        :class="[`note-tone-${index % 5}`, { 'is-pinned': note.is_pinned }]"
        shadow="hover"
      >
        <div class="note-pin"></div>
        <div class="note-content">{{ note.content }}</div>
        <div class="note-footer">
          <span class="note-author">{{ note.author }}</span>
          <span class="note-date">{{ note.date }}</span>
        </div>
      </el-card>
    </div>

    <div class="note-pager">
      <el-pagination
        background
        layout="total, prev, pager, next"
        :total="total"
        :page-size="pageSize"
        :current-page="page"
        @current-change="handlePageChange"
      />
    </div>

    <el-dialog v-model="addVisible" title="添加留言" width="480px" append-to-body>
      <el-form ref="noteFormRef" :model="noteForm" :rules="noteRules" label-width="60px">
        <el-form-item label="内容" prop="content">
          <el-input
            v-model="noteForm.content"
            type="textarea"
            :rows="5"
            maxlength="200"
            show-word-limit
            resize="none"
            placeholder="写下你想留在留言墙上的话..."
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="addVisible = false">取消</el-button>
        <el-button type="primary" :disabled="!noteForm.content.trim()" @click="submitNote">
          发布
        </el-button>
      </template>
    </el-dialog>

    <Login ref="loginDialog" @login-success="handleLoginSuccess" />
  </div>
</template>

<script>
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { useStore } from '@/store/user'
import noteApi from '@/api/note/note'
import Login from '../main/login.vue'

export default {
  name: 'Message',
  components: { Login, Plus },
  data() {
    return {
      addVisible: false,
      pendingAdd: false,
      loading: false,
      submitting: false,
      noteForm: {
        content: ''
      },
      noteRules: {
        content: [{ required: true, message: '请输入留言内容', trigger: 'blur' }]
      },
      notes: [],
      total: 0,
      page: 1,
      pageSize: 15
    }
  },
  mounted() {
    this.fetchNotes()
  },
  methods: {
    fetchNotes() {
      this.loading = true
      noteApi.getNotes({
        page: this.page,
        page_size: this.pageSize
      })
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '留言加载失败')
            return
          }
          const data = result.data || {}
          this.notes = data.notes || []
          this.total = data.total || 0
          if (data.current_page) this.page = data.current_page
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '留言加载失败')
        })
        .finally(() => {
          this.loading = false
        })
    },
    handlePageChange(current) {
      this.page = current
      this.fetchNotes()
      window.scrollTo({ top: 0, behavior: 'smooth' })
    },
    handleAdd() {
      const store = useStore()
      if (!store.user.isLoggedIn) {
        this.pendingAdd = true
        ElMessage.warning('请先登录后再留言')
        this.$refs.loginDialog.open()
        return
      }
      this.openAddDialog()
    },

    handleLoginSuccess() {
      const store = useStore()
      store.user.isLoggedIn = true
      if (this.pendingAdd) {
        this.pendingAdd = false
        this.openAddDialog()
      }
    },

    openAddDialog() {
      this.noteForm.content = ''
      this.addVisible = true
      this.$nextTick(() => {
        if (this.$refs.noteFormRef) {
          this.$refs.noteFormRef.clearValidate()
        }
      })
    },

    submitNote() {
      const content = this.noteForm.content.trim()
      if (!content) {
        ElMessage.warning('请输入留言内容')
        return
      }
      const store = useStore()
      if (!store.user.isLoggedIn) {
        ElMessage.warning('请先登录后再留言')
        this.addVisible = false
        return
      }
      if (this.submitting) return
      this.submitting = true
      noteApi.createNote({ content })
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '留言发布失败')
            return
          }
          this.addVisible = false
          ElMessage.success(result.msg || '留言已发布')
          this.page = 1
          this.fetchNotes()
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '留言发布失败')
        })
        .finally(() => {
          this.submitting = false
        })
    }
  }
}
</script>

<style scoped>
.message-container {
  padding: 20px;
  max-width: 1400px;
  height: 100%;
  margin-left: auto;
  margin-right: auto;
  margin-bottom: 20px;
  box-sizing: border-box;
}

.message-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  background-color: #fff;
  border-radius: 8px;
  padding: 20px 30px;
  margin-bottom: 20px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
}

.message-header h2 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #333;
  border-bottom: 1px solid #eee;
  padding-bottom: 10px;
}

.message-sub {
  margin: 10px 0 0;
  font-size: 13px;
  color: #909399;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
  white-space: nowrap;
}

.message-count {
  font-size: 13px;
  color: #909399;
}

.add-btn {
  padding: 0 18px;
}

.note-wall {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 26px 22px;
  padding: 12px 6px 20px;
  align-items: start;
}

.note-card {
  position: relative;
  border: none;
  border-radius: 4px;
  min-height: 170px;
  transition: transform 0.25s ease, box-shadow 0.25s ease;
  transform: rotate(var(--note-rotate, 0deg));
  box-shadow: 0 6px 14px rgba(31, 36, 48, 0.12);
}

.note-card:nth-child(3n + 1) {
  --note-rotate: -1.2deg;
}

.note-card:nth-child(3n + 2) {
  --note-rotate: 1.4deg;
}

.note-card:nth-child(3n) {
  --note-rotate: -0.6deg;
}

.note-card:hover {
  transform: rotate(0deg) translateY(-6px);
  box-shadow: 0 14px 24px rgba(31, 36, 48, 0.18);
  z-index: 2;
}

.note-card :deep(.el-card__body) {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 170px;
  padding: 26px 20px 16px;
  box-sizing: border-box;
  background: transparent;
}

.note-tone-0 {
  background: #fff3b0;
}

.note-tone-1 {
  background: #d8f3dc;
}

.note-tone-2 {
  background: #dbeafe;
}

.note-tone-3 {
  background: #fde2e4;
}

.note-tone-4 {
  background: #ede9fe;
}

.note-pin {
  position: absolute;
  top: -9px;
  left: 50%;
  width: 46px;
  height: 18px;
  margin-left: -23px;
  background: rgba(255, 255, 255, 0.65);
  border: 1px solid rgba(0, 0, 0, 0.06);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.12);
  transform: rotate(-2deg);
  z-index: 3;
}

.note-card.is-pinned .note-pin {
  background: rgba(239, 68, 68, 0.75);
  border-color: rgba(185, 28, 28, 0.4);
  border-radius: 50%;
  width: 14px;
  height: 14px;
  margin-left: -7px;
  top: -6px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.25);
}

.note-content {
  font-size: 15px;
  line-height: 1.75;
  color: #3d4050;
  word-break: break-word;
  white-space: pre-wrap;
}

.note-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 18px;
  padding-top: 10px;
  border-top: 1px dashed rgba(31, 36, 48, 0.16);
  font-size: 12px;
  color: #6b7280;
}

.note-author {
  font-weight: 600;
  color: #4b5563;
}

.note-date {
  color: #9aa1ac;
}

.note-pager {
  display: flex;
  justify-content: center;
  padding: 8px 0 12px;
}
</style>
