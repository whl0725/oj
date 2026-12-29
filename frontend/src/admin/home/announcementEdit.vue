<template>
  <div class="announcement-edit">
    <div class="page-head">
      <el-button class="back-btn" @click="goBack">返回</el-button>
      <el-button
        v-if="canEdit"
        type="primary"
        class="toolbar-btn"
        :loading="saving"
        @click="submit"
      >
        保存
      </el-button>
    </div>

    <div class="card" v-loading="loading">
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
    </div>
  </div>
</template>

<script>
import { ElMessage } from 'element-plus'
import { useStore } from '@/store/user'
import announcementApi from '@/admin/api/announcement'
import RichEditor from '@/admin/components/RichEditor.vue'

export default {
  name: 'AdminAnnouncementEdit',
  components: { RichEditor },
  computed: {
    isEdit() {
      return this.$route.name === 'admin-announcement-edit'
    },
    canEdit() {
      return useStore().hasPerm('announcement', 'edit')
    }
  },
  data() {
    return {
      loading: false,
      saving: false,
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
    if (this.isEdit) {
      this.fetchDetail()
    }
  },
  methods: {
    goBack() {
      this.$router.push('/admin/home/announcements')
    },

    async fetchDetail() {
      this.loading = true
      try {
        const res = await announcementApi.getAnnouncement(this.$route.params.id)
        if (res.code !== 0) {
          ElMessage.error(res.msg || '公告加载失败')
          return
        }
        const data = res.data?.announcement || {}
        this.form.title = data.title || ''
        this.form.content = data.content || ''
        this.form.visible = !!data.visible
      } catch (error) {
        ElMessage.error('公告加载失败')
      } finally {
        this.loading = false
      }
    },

    submit() {
      const formRef = this.$refs.formRef
      if (!formRef) return
      formRef.validate(async (valid) => {
        if (!valid) return
        this.saving = true
        try {
          const payload = {
            title: this.form.title,
            content: this.form.content,
            visible: this.form.visible
          }
          const res = this.isEdit
            ? await announcementApi.updateAnnouncement({ id: this.$route.params.id, ...payload })
            : await announcementApi.createAnnouncement(payload)
          const result = res || {}
          if (result.code !== 0) {
            ElMessage.error(result.msg || result.message || '保存失败')
            return
          }
          ElMessage.success(this.isEdit ? '公告已更新' : '公告已创建')
          this.goBack()
        } catch (error) {
          ElMessage.error('保存失败，请检查后端接口是否已实现')
        } finally {
          this.saving = false
        }
      })
    }
  }
}
</script>

<style scoped>
.announcement-edit {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: 100%;
  min-height: 0;
  overflow: hidden;
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Arial, sans-serif;
}

.page-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.back-btn {
  height: 40px;
  padding: 0 18px;
  font-size: 15px;
  border-radius: 8px;
}

.toolbar-btn {
  height: 40px;
  padding: 0 22px;
  font-size: 15px;
  font-weight: 500;
  border-radius: 8px;
}

.card {
  flex: 1;
  min-height: 0;
  display: flex;
  overflow: hidden;
  background-color: #fff;
  border: 1px solid #eef0f5;
  border-radius: 12px;
  box-shadow: 0 1px 2px rgba(16, 24, 40, 0.04);
  padding: 18px 22px;
}

.form-tip {
  margin-left: 10px;
  font-size: 12px;
  color: #9aa1ac;
}

:deep(.el-form) {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
  overflow: hidden;
}

:deep(.el-form-item) {
  margin-bottom: 16px;
}

/* 内容表单项占满剩余高度 */
:deep(.el-form-item:last-child) {
  flex: 1;
  min-height: 0;
  margin-bottom: 0;
  display: flex;
  flex-direction: column;
}

:deep(.el-form-item:last-child .el-form-item__content) {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

:deep(.rich-editor) {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.card :deep(.rich-editor .ck.ck-editor) {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  width: 100%;
}

.card :deep(.rich-editor .ck.ck-editor__main) {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.card :deep(.rich-editor .ck-editor__editable) {
  flex: 1;
  height: 100%;
  min-height: 0;
  max-height: none;
  overflow-y: auto;
  box-sizing: border-box;
}

.card :deep(.rich-editor .ck-source-editing-area) {
  flex: 1;
  height: auto;
  min-height: 0;
  max-height: none;
  overflow: hidden;
}

.card :deep(.rich-editor .ck-source-editing-area textarea) {
  flex: 1;
  height: auto;
  min-height: 0;
  max-height: none;
  overflow-y: auto;
}
</style>
