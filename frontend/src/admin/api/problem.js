import request from '@/utils/request'

/**
 * 后台题目中心接口
 * 列表/详情/增删改 均走 /manage/problem/ 前缀，由后台模块权限自动校验
 */
export default {
  // 题目列表（分页、关键词、难度、模式筛选）
  getProblems(params) {
    return request({
      url: '/manage/problem/',
      method: 'get',
      params
    })
  },
  // 题目详情
  getProblem(id) {
    return request({
      url: `/manage/problem/${id}/`,
      method: 'get'
    })
  },
  // 新建题目
  createProblem(data) {
    return request({
      url: '/manage/problem/',
      method: 'post',
      data
    })
  },
  // 编辑题目
  updateProblem(id, data) {
    return request({
      url: `/manage/problem/${id}/`,
      method: 'put',
      data
    })
  },
  // 切换可见状态
  updateProblemVisible(id, visible) {
    return request({
      url: `/manage/problem/${id}/`,
      method: 'patch',
      data: { visible }
    })
  },
  // 删除题目
  deleteProblem(id) {
    return request({
      url: `/manage/problem/${id}/`,
      method: 'delete'
    })
  },
}
