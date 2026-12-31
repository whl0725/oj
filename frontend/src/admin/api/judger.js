import request from '@/utils/request'

/**
 * 后台判题机管理接口
 * 均走 /manage/judger/ 前缀，由后台模块权限自动校验
 */
export default {
  // 判题机列表（分页、关键词、状态筛选）
  getJudgers(params) {
    return request({
      url: '/manage/judger/',
      method: 'get',
      params
    })
  },
  // 判题机详情
  getJudger(id) {
    return request({
      url: `/manage/judger/${id}/`,
      method: 'get'
    })
  },
  // 编辑判题机
  updateJudger(id, data) {
    return request({
      url: `/manage/judger/${id}/`,
      method: 'put',
      data
    })
  },
  // 启用/禁用判题机
  updateJudgerEnabled(id, isDisabled) {
    return request({
      url: `/manage/judger/${id}/`,
      method: 'patch',
      data: { is_disabled: isDisabled }
    })
  },
  // 删除判题机
  deleteJudger(id) {
    return request({
      url: `/manage/judger/${id}/`,
      method: 'delete'
    })
  }
}