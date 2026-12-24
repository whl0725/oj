import request from '@/utils/request'

/**
 * 后台公告管理接口
 * 约定返回格式：{ code: 0, data: {...}, message: 'success' }
 */
export default {
  // 获取全部公告（包含不可见的），分页
  getAnnouncements(params) {
    return request({
      url: '/home/admin/announcements/',
      method: 'get',
      params
    })
  },
  // 新增公告
  createAnnouncement(data) {
    return request({
      url: '/home/admin/announcement/',
      method: 'post',
      data
    })
  },
  // 编辑公告
  updateAnnouncement(data) {
    return request({
      url: '/home/admin/announcement/',
      method: 'put',
      data
    })
  },
  // 删除公告
  deleteAnnouncement(id) {
    return request({
      url: '/home/admin/announcement/',
      method: 'delete',
      params: { id }
    })
  },
  // 切换可见 / 不可见
  updateVisible(id, visible) {
    return request({
      url: '/home/admin/announcement/visible/',
      method: 'patch',
      data: { id, visible }
    })
  }
}
