import request from '@/utils/request'

/**
 * 后台留言管理接口
 * 均走 /manage/message/ 前缀，由后台模块权限自动校验
 */
export default {
  // 留言列表（分页、关键词、置顶筛选）
  getMessages(params) {
    return request({
      url: '/manage/message/',
      method: 'get',
      params
    })
  },
  // 留言详情
  getMessage(id) {
    return request({
      url: `/manage/message/${id}/`,
      method: 'get'
    })
  },
  // 编辑留言
  updateMessage(id, data) {
    return request({
      url: `/manage/message/${id}/`,
      method: 'put',
      data
    })
  },
  // 置顶 / 取消置顶
  updateMessagePinned(id, isPinned) {
    return request({
      url: `/manage/message/${id}/`,
      method: 'patch',
      data: { is_pinned: isPinned }
    })
  },
  // 删除留言
  deleteMessage(id) {
    return request({
      url: `/manage/message/${id}/`,
      method: 'delete'
    })
  }
}