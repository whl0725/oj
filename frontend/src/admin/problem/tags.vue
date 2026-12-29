<template>
  <div class="tag-admin">
    <div class="page-head">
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
      </div>
      <div class="head-actions">
        <el-button v-if="canEdit" type="primary" class="toolbar-btn" @click="openCreate">新增标签</el-button>
      </div>
    </div>

    <div class="card">
      <el-table v-loading="loading" :data="tags" empty-text="暂无标签" style="width: 100%">
        <el-table-column label="ID" width="100" align="center">
          <template #default="{ row }">{{ row.id }}</template>
        </el-table-column>
        <el-table-column label="标签名称" min-width="220" align="center">
          <template #default="{ row }">
            <el-tag class="tag-chip" size="small">{{ row.name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="关联题目数" width="160" align="center">
          <template #default="{ row }">{{ row.problem_count ?? 0 }}</template>
        </el-table-column>
        <el-table-column label="操作" width="220" align="center">
          <template #default="{ row }">
            <el-button v-if="canEdit" class="action-btn action-edit" @click="renameTag(row)">重命名</el-button>
            <el-button v-if="canDelete" class="action-btn action-delete" @click="removeTag(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pager">
        <el-pagination
          background
          layout="total, sizes, prev, pager, next"
          :total="total"
          :page-size="size"
          :page-sizes="[10, 20, 50, 100]"
          :current-page="page"
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
        />
      </div>
    </div>

    <el-dialog v-model="createVisible" title="新增标签" width="420px">
      <el-input
        v-model="newTagName"
        placeholder="请输入标签名称"
        maxlength="50"
        @keyup.enter="createTag"
      />
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="createTag">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ElMessage, ElMessageBox } from 'element-plus'
import { useStore } from '@/store/user'
import tagApi from '@/admin/api/tags'

export default {
  name: 'AdminProblemTags',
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
      tags: [],
      keyword: '',
      loading: false,
      createVisible: false,
      newTagName: '',
      saving: false,
      page: 1,
      size: 10,
      total: 0,
    }
  },
  mounted() {
    this.fetchTags()
  },
  methods: {
    fetchTags() {
      this.loading = true
      tagApi.getTags(this.page, this.size, this.keyword)
        .then(res => {
          if (res.code !== 200 && res.code !== 0) {
            ElMessage.error(res.msg || '标签列表加载失败')
            return
          }
          this.tags = res.data?.problems || []
          this.total = res.data?.total || 0
        })
        .catch(error => {
          console.error(error)
          ElMessage.error('标签列表加载失败，请检查后端接口是否已实现')
        })
        .finally(() => {
          this.loading = false
        })
    },

    openCreate() {
      this.newTagName = ''
      this.createVisible = true
    },

    handleSearch() {
      this.page = 1
      this.fetchTags()
    },

    handlePageChange(current) {
      this.page = current
      this.fetchTags()
    },

    handleSizeChange(size) {
      this.size = size
      this.page = 1
      this.fetchTags()
    },

    createTag() {
      const name = this.newTagName.trim()
      if (!name) {
        ElMessage.warning('请输入标签名称')
        return
      }
      if (this.tags.some((tag) => (tag.name || '').toLowerCase() === name.toLowerCase())) {
        ElMessage.warning('该标签名称已存在')
        return
      }
      this.saving = true
      tagApi.createTag(name)
        .then(res => {
          const result = res || {}
          if (result.code !== 200) {
            ElMessage.error(result.msg || '标签创建失败')
            return
          }
          ElMessage.success('标签已创建')
          this.createVisible = false
          this.fetchTags()
        })
        .catch(error => {
          ElMessage.error(error?.response?.data?.msg || '标签创建失败')
        })
        .finally(() => {
          this.saving = false
        })
    },

    renameTag(tag) {
      let newName = ''
      ElMessageBox.prompt(`修改标签「${tag.name}」的名称`, '重命名标签', {
        confirmButtonText: '保存',
        cancelButtonText: '取消',
        inputValue: tag.name,
        inputValidator: (input) => {
          const text = (input || '').trim()
          if (!text) return '标签名称不能为空'
          if (text.length > 50) return '标签名称最多 50 个字符'
          if (this.tags.some((item) => item.id !== tag.id && (item.name || '').toLowerCase() === text.toLowerCase())) {
            return '该标签名称已存在'
          }
          return true
        }
      })
        .then(({ value }) => {
          newName = value.trim()
          if (newName === tag.name) return null
          return tagApi.updateTag(tag.id, newName)
        })
        .then(res => {
          if (!res) return
          const result = res || {}
          if (result.code !== 0) {
            ElMessage.error(result.msg || '标签修改失败')
            return
          }
          ElMessage.success('标签已更新')
          this.fetchTags()
        })
        .catch(error => {
          if (error === 'cancel' || error === 'close') return
          ElMessage.error(error?.response?.data?.msg || '标签修改失败')
        })
    },

    removeTag(tag) {
      ElMessageBox.confirm(`确定删除标签「${tag.name}」吗？`, '删除确认', {
        type: 'warning',
        confirmButtonText: '删除',
        cancelButtonText: '取消'
      })
        .then(() => tagApi.deleteTag(tag.id))
        .then(res => {
          const result = res || {}
          if (result.code !== 0) {
            ElMessage.error(result.msg || '删除失败')
            return
          }
          ElMessage.success('标签已删除')
          this.fetchTags()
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
.tag-admin {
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

.head-search,
.head-actions {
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

.tag-chip {
  --el-tag-text-color: #1f2430;
  --el-tag-bg-color: transparent;
  --el-tag-border-color: transparent;
  font-size: 16px;
  color: #1f2430 !important;
  background-color: transparent !important;
  border: none !important;
  padding: 0 !important;
  height: auto !important;
  line-height: normal;
}

.tag-chip :deep(.el-tag__content) {
  color: #1f2430 !important;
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
  background-color: #16a34a;
}

.action-edit:hover {
  color: #fff;
  background-color: #15803d;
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