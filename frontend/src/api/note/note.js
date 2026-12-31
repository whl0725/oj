import request from '@/utils/request'

/**
 * 前台留言墙接口
 * 均走 /note/ 前缀
 */
export default {
  // 留言列表（分页）
  getNotes(params) {
    return request({
      url: '/note/messages/',
      method: 'get',
      params
    })
  },
  // 发布留言（需登录）
  createNote(data) {
    return request({
      url: '/note/messages/',
      method: 'post',
      data
    })
  }
}