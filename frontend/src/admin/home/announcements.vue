<template>
  <div class="announcement-admin">
    <div class="page-head">
      <div class="head-search">
        <el-input
          v-model="keyword"
          class="search-input"
          placeholder="搜索公告标题"
          clearable
          @keyup.enter="handleSearch"
          @clear="handleSearch"
        />
        <el-button class="toolbar-btn" @click="handleSearch">搜索</el-button>
      </div>
      <el-button v-if="canEdit" type="primary" class="toolbar-btn" @click="openCreate">新建公告</el-button>
    </div>

    <div class="card">
      <el-table v-loading="loading" :data="list" empty-text="暂无公告" style="width: 100%">
        <el-table-column prop="title" label="标题" min-width="220" align="left" header-align="center" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="title-cell">{{ row.title }}</span>
          </template>
        </el-table-column>
        <el-table-column label="创建者" width="140" align="center">
          <template #default="{ row }">
            {{ row.created_by?.username || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="创建时间" min-width="180" align="center">
          <template #default="{ row }">
            {{ formatDate(row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="最后更新" min-width="180" align="center">
          <template #default="{ row }">
            {{ formatDate(row.last_update_time) }}
          </template>
        </el-table-column>
        <el-table-column label="可见" width="110">
          <template #default="{ row }">
            <el-switch
              :model-value="row.visible"
              :loading="row.toggling"
              :disabled="!canEdit"
              @change="(value) => toggleVisible(row, value)"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="190" align="center">
          <template #default="{ row }">
            <el-button v-if="canEdit" class="action-btn action-edit" @click="openEdit(row)">编辑</el-button>
            <el-button v-if="canDelete" class="action-btn action-delete" @click="removeAnnouncement(row)">删除</el-button>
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
  </div>
</template>

<script>
import { ElMessage, ElMessageBox } from 'element-plus'
import { useStore } from '@/store/user'
import announcementApi from '@/admin/api/announcement'
import { formatDate } from '@/utils/format.js'

export default {
  name: 'AdminAnnouncements',
  computed: {
    canEdit() {
      return useStore().hasPerm('announcement', 'edit')
    },
    canDelete() {
      return useStore().hasPerm('announcement', 'delete')
    }
  },
  data() {
    return {
      list: [],
      total: 0,
      page: 1,
      pageSize: 10,
      keyword: '',
      loading: false
    }
  },
  mounted() {
    this.fetchList()
  },
  methods: {
    formatDate,

    async fetchList() {
      this.loading = true
      try {
        const res = await announcementApi.getAnnouncements(this.page, this.pageSize, this.keyword.trim())
        if (res.code !== 200) {
          ElMessage.error(res.msg || '公告列表加载失败')
          return
        }
        const data = res.data || {}
        this.list = (data.announcements || []).map((item) => ({ ...item, toggling: false }))
        this.total = data.total || 0
      } catch (error) {
        ElMessage.error('公告列表加载失败，请检查后端接口是否已实现')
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

    openCreate() {
      this.$router.push('/admin/home/announcements/create')
    },

    openEdit(row) {
      this.$router.push(`/admin/home/announcements/edit/${row.id}`)
    },

    async toggleVisible(row, value) {
      const previous = row.visible
      row.visible = value
      row.toggling = true
      try {
        const res = await announcementApi.updateVisible(row.id, value)
        const result = res || {}
        if (result.code !== 0) {
          row.visible = previous
          ElMessage.error(result.msg || result.message || '状态更新失败')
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

      try {
        const res = await announcementApi.deleteAnnouncement(row.id)
        const result = res || {}
        if (result.code !== 0) {
          ElMessage.error(result.msg || result.message || '删除失败')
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
  flex-shrink: 0;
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

.title-cell {
  font-size: 15px;
  font-weight: 500;
  color: #1f2430;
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
