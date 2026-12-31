<template>
  <div class="competition-problems">
    <div class="page-head">
      <el-button class="back-btn" @click="goBack">返回</el-button>
      <div class="head-actions">
        <el-button v-if="canEdit" type="primary" class="toolbar-btn" @click="openAdd">添加题目</el-button>
      </div>
    </div>

    <div class="card">
      <el-table v-loading="loading" :data="list" empty-text="暂无比赛题目" style="width: 100%">
        <el-table-column label="题号 / 别名" min-width="200" align="center" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="title-cell">{{ row.title }}</span>
          </template>
        </el-table-column>
        <el-table-column label="题目 ID" width="110" align="center">
          <template #default="{ row }">{{ row.problem_display_id }}</template>
        </el-table-column>
        <el-table-column label="原题标题" min-width="220" align="center" show-overflow-tooltip>
          <template #default="{ row }">{{ row.problem_title }}</template>
        </el-table-column>
        <el-table-column v-if="isOi" label="分值" width="100" align="center">
          <template #default="{ row }">{{ row.score }}</template>
        </el-table-column>
        <el-table-column label="提交 / 通过" width="140" align="center">
          <template #default="{ row }">{{ row.submission_number ?? 0 }} / {{ row.accepted_number ?? 0 }}</template>
        </el-table-column>
        <el-table-column label="操作" width="180" align="center" fixed="right">
          <template #default="{ row }">
            <el-button v-if="canEdit" class="action-btn action-edit" @click="openEdit(row)">编辑</el-button>
            <el-button v-if="canDelete" class="action-btn action-delete" @click="removeProblem(row)">移除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="dialogVisible" :title="dialogMode === 'add' ? '添加题目' : '编辑比赛题目'" width="480px">
      <el-form :model="form" label-width="90px">
        <el-form-item v-if="dialogMode === 'add'" label="选择题目" required>
          <el-select
            v-model="form.problem_id"
            class="full-width"
            filterable
            remote
            clearable
            :remote-method="searchCandidates"
            :loading="candidateLoading"
            placeholder="输入题目标题或 ID 搜索"
            @visible-change="handleSelectVisible"
          >
            <el-option
              v-for="item in candidates"
              :key="item.id"
              :label="`${item._id} - ${item.title}`"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item v-else label="题目">
          <span class="form-text">{{ form.problem_title }}</span>
        </el-form-item>
        <el-form-item label="题号 / 别名">
          <el-input v-model="form.alias" maxlength="120" placeholder="留空则使用原题标题，如 A. 两数之和" />
        </el-form-item>
        <el-form-item v-if="isOi" label="分值" required>
          <el-input-number v-model="form.score" :min="1" :step="10" />
          <span class="form-tip">OI 赛制需要设置题目分数</span>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submitForm">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ElMessage, ElMessageBox } from 'element-plus'
import { useStore } from '@/store/user'
import competitionApi from '@/admin/api/competition'

const EMPTY_FORM = {
  id: null,
  problem_id: '',
  problem_title: '',
  alias: '',
  score: 100
}

export default {
  name: 'AdminCompetitionProblems',
  computed: {
    competitionId() {
      return this.$route.params.id
    },
    canEdit() {
      return useStore().hasPerm('competition', 'edit')
    },
    canDelete() {
      return useStore().hasPerm('competition', 'delete')
    },
    isOi() {
      return String(this.ruleType) === '1'
    }
  },
  data() {
    return {
      loading: false,
      saving: false,
      ruleType: '0',
      list: [],
      dialogVisible: false,
      dialogMode: 'add',
      candidateLoading: false,
      candidates: [],
      form: { ...EMPTY_FORM }
    }
  },
  mounted() {
    this.fetchList()
  },
  methods: {
    goBack() {
      this.$router.push('/admin/competition')
    },

    fetchList() {
      this.loading = true
      competitionApi.getCompetitionProblems(this.competitionId)
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '比赛题目加载失败')
            return
          }
          this.list = result.data?.problems || []
          if (result.data?.rule_type !== undefined) {
            this.ruleType = String(result.data.rule_type)
          }
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '比赛题目加载失败')
        })
        .finally(() => {
          this.loading = false
        })
    },

    searchCandidates(keyword) {
      this.candidateLoading = true
      competitionApi.getAvailableCompetitionProblems(this.competitionId, {
        keyword: (keyword || '').trim()
      })
        .then(res => {
          const result = res || {}
          if (result.code !== 200 && result.code !== 0) return
          this.candidates = result.data?.problems || []
        })
        .catch(() => {})
        .finally(() => {
          this.candidateLoading = false
        })
    },

    handleSelectVisible(visible) {
      if (visible && this.candidates.length === 0) {
        this.searchCandidates('')
      }
    },

    openAdd() {
      this.dialogMode = 'add'
      this.form = { ...EMPTY_FORM, score: this.isOi ? 100 : 0 }
      this.candidates = []
      this.dialogVisible = true
      this.searchCandidates('')
    },

    openEdit(row) {
      this.dialogMode = 'edit'
      this.form = {
        id: row.id,
        problem_id: row.problem_id,
        problem_title: row.problem_title,
        alias: row.alias || '',
        score: row.score ?? 0
      }
      this.dialogVisible = true
    },

    submitForm() {
      if (this.dialogMode === 'add' && !this.form.problem_id) {
        ElMessage.warning('请选择要添加的题目')
        return
      }
      if (this.isOi && Number(this.form.score || 0) <= 0) {
        ElMessage.warning('OI赛制需要设置题目分数')
        return
      }
      const payload = {
        alias: (this.form.alias || '').trim()
      }
      if (this.isOi) {
        payload.score = Number(this.form.score || 0)
      }
      this.saving = true
      const request = this.dialogMode === 'add'
        ? competitionApi.addCompetitionProblem(this.competitionId, { problem_id: this.form.problem_id, ...payload })
        : competitionApi.updateCompetitionProblem(this.competitionId, this.form.id, payload)
      request
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '保存失败')
            return
          }
          ElMessage.success(result.msg || '保存成功')
          this.dialogVisible = false
          this.fetchList()
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '保存失败')
        })
        .finally(() => {
          this.saving = false
        })
    },

    removeProblem(row) {
      ElMessageBox.confirm(`确定将题目「${row.title}」从比赛中移除吗？`, '移除确认', {
        type: 'warning',
        confirmButtonText: '移除',
        cancelButtonText: '取消'
      })
        .then(() => competitionApi.removeCompetitionProblem(this.competitionId, row.id))
        .then(res => {
          const result = res || {}
          if (result.code !== 0 && result.code !== 200) {
            ElMessage.error(result.msg || '移除失败')
            return
          }
          ElMessage.success('题目已移除')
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
.competition-problems {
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

.form-text {
  color: #1f2430;
  font-size: 14px;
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

.action-btn + .action-btn {
  margin-left: 8px;
}

.action-edit {
  color: #fff;
  background-color: #2f6bff;
}

.action-edit:hover {
  color: #fff;
  background-color: #1f57e6;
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
