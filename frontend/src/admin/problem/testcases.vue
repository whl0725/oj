<template>
  <div class="testcase-admin">
    <div class="page-head">
      <div class="head-notice">
        <div class="notice-track">
          <span>删除测试用例并不会删除题目，会导致题目异常，请谨慎删除。</span>
          <span class="notice-gap">删除测试用例并不会删除题目，会导致题目异常，请谨慎删除。</span>
        </div>
      </div>
      <div class="head-search">
        <el-input
          v-model="keyword"
          class="search-input"
          placeholder="搜索题目"
          clearable
          @keyup.enter="handleSearch"
          @clear="handleSearch"
        />
        <el-button class="toolbar-btn" @click="handleSearch">搜索</el-button>
        <el-button class="toolbar-btn sample-btn" @click="downloadSample">样例示范</el-button>
      </div>
    </div>

    <div class="card">
      <el-table v-loading="loading" :data="list" empty-text="暂无用例数据" style="width: 100%">
        <el-table-column label="题目ID" width="90" align="center" >
          <template #default="{ row }">{{ row._id }}</template>
        </el-table-column>
        <el-table-column label="题目标题" min-width="200" align="center" show-overflow-tooltip>
          <template #default="{ row }">{{ row.title }}</template>
        </el-table-column>
        
        <el-table-column label="用例数量" width="200" align="center">
          <template #default="{ row }">{{ testcaseCount(row) }}</template>
        </el-table-column>
        <el-table-column label="更新时间" width="200" align="center">
          <template #default="{ row }">
            {{ formatDate(row.last_update_time || row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" align="center">
          <template #default="{ row }">
            <el-button
              v-if="canDelete"
              text
              class="action-icon action-delete"
              title="删除用例"
              @click="removeTestcases(row)"
            >
              <el-icon><Delete /></el-icon>
            </el-button>
            <el-button
              v-if="canEdit"
              text
              class="action-icon action-upload"
              title="上传用例"
              :loading="uploadingId === row.id"
              :disabled="uploading"
              @click="openUpload(row)"
            >
              <el-icon v-if="uploadingId !== row.id"><Upload /></el-icon>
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

    <input ref="fileInput" class="hidden-file" type="file" accept=".zip" @change="onFileChange" />
  </div>
</template>

<script>
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete, Upload } from '@element-plus/icons-vue'
import { useStore } from '@/store/user'
import problemtestApi from '@/admin/api/problemtest'
import problemApi from '@/admin/api/problem'
import { formatDate } from '@/utils/format.js'

export default {
  name: 'AdminProblemTestcases',
  components: { Delete, Upload },
  computed: {
    canEdit() {
      return useStore().hasPerm('problem', 'edit')
    },
    canDelete() {
      return useStore().hasPerm('problem', 'delete')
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
      uploadTarget: null,
      uploading: false,
      uploadingId: null
    }
  },
  mounted() {
    this.fetchList()
  },
  methods: {
    formatDate,

    testcaseCount(row) {
      const count = row.testcase_count ?? row.testcases_count ?? row.case_count
      return count === undefined || count === null ? '-' : count
    },

    async fetchList() {
      this.loading = true
      try {
        const res = (await problemtestApi.list({
          page: this.page,
          size: this.pageSize,
          keyword: this.keyword.trim()
        })) || {}
        if (res.code !== 200 && res.code !== 0) {
          ElMessage.error(res.msg || '用例列表加载失败')
          return
        }
        const data = res.data || {}
        this.list = data.problems || []
        this.total = data.total || 0
      } catch (error) {
        ElMessage.error('用例列表加载失败，请检查后端接口是否已实现')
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

    openUpload(row) {
      if (this.uploading) return
      this.uploadTarget = row
      const input = this.$refs.fileInput
      if (input) {
        input.value = ''
        input.click()
      }
    },

    async removeTestcases(row) {
      try {
        await ElMessageBox.confirm(`确定删除题目「${row.title}」的测试用例吗？删除后不可恢复。`, '删除确认', {
          type: 'warning',
          confirmButtonText: '删除',
          cancelButtonText: '取消'
        })
      } catch (error) {
        return
      }
      try {
        const res = (await problemtestApi.remove(row.id)) || {}
        if (res.code !== 0 && res.code !== 200) {
          ElMessage.error(res.msg || '删除失败')
          return
        }
        ElMessage.success(res.msg || '测试用例已删除')
        this.fetchList()
      } catch (error) {
        ElMessage.error('删除失败，请检查后端接口是否已实现')
      }
    },

    async onFileChange(event) {
      const file = event.target.files && event.target.files[0]
      event.target.value = ''
      if (!file || !this.uploadTarget) return
      if (!file.name.toLowerCase().endsWith('.zip')) {
        ElMessage.warning('仅支持上传 ZIP 压缩包')
        return
      }
      await this.uploadFile(file)
    },

    async uploadFile(file) {
      this.uploading = true
      this.uploadingId = this.uploadTarget.id
      try {
        const res = (await problemApi.uploadTestcases(this.uploadTarget.id, file)) || {}
        if (res.code !== 0 && res.code !== 200) {
          ElMessage.error(res.msg || '测试用例上传失败')
          return
        }
        ElMessage.success(res.msg || '测试用例已上传')
        this.fetchList()
      } catch (error) {
        ElMessage.error('测试用例上传失败，请检查后端接口是否已实现')
      } finally {
        this.uploading = false
        this.uploadingId = null
      }
    },

    downloadSample() {
      const sample = [
        {
          input: '1 2',
          output: '3'
        }
      ]
      const blob = new Blob([JSON.stringify(sample, null, 2)], {
        type: 'application/json;charset=utf-8'
      })
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = '样例示范.json'
      link.click()
      URL.revokeObjectURL(url)
    }
  }
}
</script>

<style scoped>
.testcase-admin {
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

.head-notice {
  flex: 1;
  min-width: 0;
  height: 40px;
  display: flex;
  align-items: center;
  overflow: hidden;
  border-radius: 8px;
  background-color: #fff8e8;
  border: 1px solid #fde8c3;
}

.notice-track {
  display: flex;
  width: max-content;
  white-space: nowrap;
  font-size: 14px;
  font-weight: 500;
  color: #d97706;
  animation: notice-scroll 16s linear infinite;
}

.notice-track span {
  padding-right: 80px;
}

.notice-track:hover {
  animation-play-state: paused;
}

@keyframes notice-scroll {
  from {
    transform: translateX(0);
  }
  to {
    transform: translateX(-50%);
  }
}

.head-search {
  display: flex;
  align-items: center;
  flex-shrink: 0;
  gap: 10px;
}

.search-input {
  width: 260px;
}

.hidden-file {
  display: none;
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

.action-icon {
  width: 32px;
  height: 32px;
  margin: 0 4px;
  padding: 0;
  border: none;
  background-color: transparent;
  color: #000;
  font-size: 18px;
}

.action-icon:hover {
  color: #000;
  background-color: transparent;
}

.action-delete:hover {
  color: #ef4444;
  background-color: transparent;
}

.action-upload:hover {
  color: #2f6bff;
  background-color: transparent;
}
</style>