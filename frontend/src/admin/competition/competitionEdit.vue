<template>
  <div class="competition-edit">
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
      <el-form ref="formRef" :model="form" :rules="rules" label-width="96px">
        <div class="section-title">基本信息</div>
        <div class="form-grid">
          <el-form-item label="标题" prop="title">
            <el-input v-model="form.title" maxlength="120" placeholder="请输入比赛标题" />
          </el-form-item>
          <el-form-item label="赛制" prop="rule_type">
            <el-select v-model="form.rule_type">
              <el-option label="ACM" value="0" />
              <el-option label="OI" value="1" />
            </el-select>
          </el-form-item>
          <el-form-item label="比赛类型" prop="contest_type">
            <el-select v-model="form.contest_type">
              <el-option label="公开" value="0" />
              <el-option label="密码保护" value="1" />
            </el-select>
          </el-form-item>
          <el-form-item v-if="form.contest_type === '1'" label="访问密码" prop="password">
            <el-input v-model="form.password" maxlength="100" placeholder="请输入比赛访问密码" />
          </el-form-item>
          <el-form-item label="开始时间" prop="start_time">
            <el-date-picker
              v-model="form.start_time"
              class="full-width"
              type="datetime"
              value-format="YYYY-MM-DDTHH:mm:ss"
              placeholder="选择开始时间"
            />
          </el-form-item>
          <el-form-item label="结束时间" prop="end_time">
            <el-date-picker
              v-model="form.end_time"
              class="full-width"
              type="datetime"
              value-format="YYYY-MM-DDTHH:mm:ss"
              placeholder="选择结束时间"
            />
          </el-form-item>
          <el-form-item label="排名展示" prop="rank_display_mode">
            <el-select v-model="form.rank_display_mode">
              <el-option label="实时展示排名" value="realtime" />
              <el-option label="定时封榜" value="freeze" />
              <el-option label="不展示排名" value="hidden" />
            </el-select>
            <span class="form-tip">{{ rankModeTip }}</span>
          </el-form-item>
          <el-form-item v-if="form.rank_display_mode === 'freeze'" label="封榜时间" prop="rank_freeze_time">
            <el-date-picker
              v-model="form.rank_freeze_time"
              class="full-width"
              type="datetime"
              value-format="YYYY-MM-DDTHH:mm:ss"
              placeholder="到达该时间后封榜，排名不再变化"
            />
          </el-form-item>
          <el-form-item label="可见">
            <el-switch v-model="form.visible" />
            <span class="form-tip">关闭后该比赛不会在前台比赛列表展示</span>
          </el-form-item>
          <el-form-item label="是否宣传">
            <el-switch v-model="form.is_promoted" />
            <span class="form-tip">开启后显示在首页顶部轮播图</span>
          </el-form-item>
        </div>

        <div class="section-title">比赛描述</div>
        <el-form-item label="描述" prop="description">
          <RichEditor v-model="form.description" />
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script>
import { ElMessage } from 'element-plus'
import { useStore } from '@/store/user'
import competitionApi from '@/admin/api/competition'
import RichEditor from '@/admin/components/RichEditor.vue'

const pad = (value) => String(value).padStart(2, '0')

const toPickerValue = (value) => {
  if (!value) return ''
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return ''
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())}`
}

export default {
  name: 'AdminCompetitionEdit',
  components: { RichEditor },
  computed: {
    isEdit() {
      return this.$route.name === 'admin-competition-edit'
    },
    canEdit() {
      return useStore().hasPerm('competition', 'edit')
    },
    rankModeTip() {
      if (this.form.rank_display_mode === 'freeze') return '到达封榜时间后榜单冻结，不再变化'
      if (this.form.rank_display_mode === 'hidden') return '前台不展示排行榜入口与数据'
      return '比赛期间实时更新排名'
    }
  },
  data() {
    const validatePassword = (rule, value, callback) => {
      if (this.form.contest_type === '1' && !(value || '').trim()) {
        callback(new Error('请输入比赛访问密码'))
        return
      }
      callback()
    }
    const validateEndTime = (rule, value, callback) => {
      if (!value) {
        callback(new Error('请选择结束时间'))
        return
      }
      if (this.form.start_time && value <= this.form.start_time) {
        callback(new Error('结束时间必须晚于开始时间'))
        return
      }
      callback()
    }
    const validateFreezeTime = (rule, value, callback) => {
      if (this.form.rank_display_mode !== 'freeze') {
        callback()
        return
      }
      if (!value) {
        callback(new Error('请选择封榜时间'))
        return
      }
      if (this.form.start_time && value < this.form.start_time) {
        callback(new Error('封榜时间不能早于开始时间'))
        return
      }
      if (this.form.end_time && value > this.form.end_time) {
        callback(new Error('封榜时间不能晚于结束时间'))
        return
      }
      callback()
    }
    return {
      loading: false,
      saving: false,
      form: {
        title: '',
        rule_type: '0',
        contest_type: '0',
        password: '',
        start_time: '',
        end_time: '',
        rank_display_mode: 'realtime',
        rank_freeze_time: '',
        visible: true,
        is_promoted: false,
        description: ''
      },
      rules: {
        title: [{ required: true, message: '请输入比赛标题', trigger: 'blur' }],
        start_time: [{ required: true, message: '请选择开始时间', trigger: 'change' }],
        end_time: [{ required: true, validator: validateEndTime, trigger: 'change' }],
        password: [{ validator: validatePassword, trigger: 'blur' }],
        rank_freeze_time: [{ validator: validateFreezeTime, trigger: 'change' }]
      }
    }
  },
  watch: {
    'form.contest_type'() {
      this.$refs.formRef?.clearValidate('password')
    },
    'form.rank_display_mode'() {
      this.$nextTick(() => {
        this.$refs.formRef?.clearValidate('rank_freeze_time')
        if (this.form.rank_display_mode === 'freeze') {
          this.$refs.formRef?.validateField('rank_freeze_time').catch(() => {})
        }
      })
    },
    'form.start_time'() {
      this.$refs.formRef?.validateField('end_time').catch(() => {})
      if (this.form.rank_display_mode === 'freeze') {
        this.$refs.formRef?.validateField('rank_freeze_time').catch(() => {})
      }
    },
    'form.end_time'() {
      if (this.form.rank_display_mode === 'freeze') {
        this.$refs.formRef?.validateField('rank_freeze_time').catch(() => {})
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
      this.$router.push('/admin/competition')
    },

    async fetchDetail() {
      this.loading = true
      try {
        const res = await competitionApi.getCompetition(this.$route.params.id)
        const result = res || {}
        if (result.code !== 0) {
          ElMessage.error(result.msg || '比赛加载失败')
          return
        }
        const data = result.data?.competition || {}
        this.form.title = data.title || ''
        this.form.rule_type = String(data.rule_type ?? '0')
        this.form.contest_type = String(data.contest_type ?? '0')
        this.form.password = data.password || ''
        this.form.start_time = toPickerValue(data.start_time)
        this.form.end_time = toPickerValue(data.end_time)
        this.form.rank_display_mode = data.rank_display_mode || 'realtime'
        this.form.rank_freeze_time = toPickerValue(data.rank_freeze_time)
        this.form.visible = !!data.visible
        this.form.is_promoted = !!data.is_promoted
        this.form.description = data.description || ''
      } catch (error) {
        ElMessage.error(error?.response?.data?.msg || '比赛加载失败')
      } finally {
        this.loading = false
      }
    },

    submit() {
      const formRef = this.$refs.formRef
      if (!formRef) return
      formRef.validate(async (valid) => {
        if (!valid) return
        if (this.form.end_time && this.form.start_time && this.form.end_time <= this.form.start_time) {
          ElMessage.warning('结束时间必须晚于开始时间')
          return
        }
        if (this.form.rank_display_mode === 'freeze') {
          if (!this.form.rank_freeze_time) {
            ElMessage.warning('请选择封榜时间')
            return
          }
          if (this.form.rank_freeze_time < this.form.start_time || this.form.rank_freeze_time > this.form.end_time) {
            ElMessage.warning('封榜时间应位于比赛开始与结束时间之间')
            return
          }
        }
        this.saving = true
        try {
          const payload = {
            title: this.form.title.trim(),
            rule_type: this.form.rule_type,
            contest_type: this.form.contest_type,
            password: this.form.contest_type === '1' ? this.form.password.trim() : '',
            start_time: this.form.start_time,
            end_time: this.form.end_time,
            rank_display_mode: this.form.rank_display_mode,
            rank_freeze_time: this.form.rank_display_mode === 'freeze' ? this.form.rank_freeze_time : '',
            visible: this.form.visible,
            is_promoted: this.form.is_promoted,
            description: this.form.description
          }
          const res = this.isEdit
            ? await competitionApi.updateCompetition(this.$route.params.id, payload)
            : await competitionApi.createCompetition(payload)
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '保存失败')
            return
          }
          ElMessage.success(this.isEdit ? '比赛已更新' : '比赛已创建')
          this.goBack()
        } catch (error) {
          ElMessage.error(error?.response?.data?.msg || '保存失败')
        } finally {
          this.saving = false
        }
      })
    }
  }
}
</script>

<style scoped>
.competition-edit {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: 100%;
  min-height: 0;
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
  overflow-y: auto;
  background-color: #fff;
  border: 1px solid #eef0f5;
  border-radius: 12px;
  box-shadow: 0 1px 2px rgba(16, 24, 40, 0.04);
  padding: 18px 24px 28px;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 8px 0 18px;
  padding-left: 10px;
  border-left: 3px solid #2f6bff;
  font-size: 16px;
  font-weight: 600;
  color: #1f2430;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  column-gap: 28px;
}

.form-tip {
  margin-left: 10px;
  font-size: 12px;
  color: #9aa1ac;
}

.full-width {
  width: 100%;
}

:deep(.el-form-item) {
  margin-bottom: 16px;
}

:deep(.el-form-item__label) {
  font-size: 15px;
}
</style>
