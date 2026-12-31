<template>
<div>
    <div class="content-wrapper">
      <!-- 主要内容区域 -->
      <div class="main-content">
        <div class="problem-list">
          <div class="problem-header" style="padding: 15px;">
            <div class="header-content">
              <h2>Submissions</h2>
            </div>
          </div>
        <!-- 提交记录列表 -->
        <el-table
          v-loading="loading"
          :data="pagedSubmissions"
          style="width: 100%"
        >
          <el-table-column label="" width="20" align="center">

          </el-table-column>
          <el-table-column prop="submit_time" label="Time" width="150" align="center">
            <template #default="{ row }">
              <span>{{formatDate(row.submit_time)}}</span>
            </template>
          </el-table-column>
          <el-table-column prop="" label="" width="" align="center" />
          <el-table-column prop="problem" label="Problem" width="" align="left" />
          <el-table-column prop="language" label="Language" width="" align="left" />
          <!-- <el-table-column label="Level" width="248" >
            <template #default="{ row
             }">
              <span class="tag-item" v-if="row.level == '1'">Easy</span>
              <span class="tag-item" v-if="row.level == '2'">Med</span>
              <span class="tag-item" v-if="row.level == '3'">Hard</span>
            </template>
          </el-table-column> -->
          <el-table-column prop="status" label="Status" width="245"  />
          <el-table-column label="User" width="245" >
            <template #default="{ row }">
              {{ row.user["username"] }}
            </template>
          </el-table-column>
        </el-table>
        </div>
        <!-- 分页 -->
        <div class="pagination" style="margin-top: 20px;">
          <el-pagination
            v-model:current-page="currentPage"
            v-model:page-size="pageSize"
            :total="total"
            :page-sizes="[10, 20, 50, 100]"
            layout="prev, pager, next,sizes"
            background
            @size-change="handleSizeChange"
          />
        </div>
      </div>
    </div>
    
  </div>
</template>

<script>
import submissions_api from '@/api/competition/submissions'
import { formatDate } from '@/utils/format.js'
import { ElMessage } from 'element-plus'
export default {
  name: 'ContestSubmissions',
  data() {
    return {
      competitionId: this.$route.params.id,
      submissions: [],
      loading: false,
      currentPage: 1,
      pageSize: 10
    }
  },
  computed: {
    total() {
      return this.submissions.length
    },
    pagedSubmissions() {
      const start = (this.currentPage - 1) * this.pageSize
      return this.submissions.slice(start, start + this.pageSize)
    }
  },
  methods: {
		formatDate,
    loadSubmissions() {
      this.loading = true
      submissions_api.GetSubmissions(this.competitionId)
        .then(res => {
          this.submissions = Array.isArray(res.data) ? res.data : []
          this.currentPage = 1
        })
        .catch(err => {
          this.submissions = []
          ElMessage.error(err?.response?.data?.msg || '获取提交记录失败，请稍后重试')
        })
        .finally(() => {
          this.loading = false
        })
    },
    handleSizeChange() {
      this.currentPage = 1
    }
  },
  created() {
    this.loadSubmissions()
  }
}
</script>

<style lang="less" scoped>
@import '@/assets/less/problem.less';
</style> 