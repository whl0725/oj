import request from '@/utils/request'

/**
 * 后台 AI 配置（知识库）接口
 * 均走 /manage/ai/ 前缀，由后台模块权限自动校验
 */
export default {
  // 配置列表（分页、关键词、启用状态筛选）
  getConfigs(params) {
    return request({
      url: '/manage/ai/',
      method: 'get',
      params
    })
  },
  // 配置详情
  getConfig(id) {
    return request({
      url: `/manage/ai/${id}/`,
      method: 'get'
    })
  },
  // 编辑配置
  updateConfig(id, data) {
    return request({
      url: `/manage/ai/${id}/`,
      method: 'put',
      data
    })
  },
  // 启用/禁用配置
  updateConfigActive(id, isActive) {
    return request({
      url: `/manage/ai/${id}/`,
      method: 'patch',
      data: { is_active: isActive }
    })
  },
  // 删除配置
  deleteConfig(id) {
    return request({
      url: `/manage/ai/${id}/`,
      method: 'delete'
    })
  }
}