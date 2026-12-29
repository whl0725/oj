import request from '@/utils/request'

/**
 * 后台公告管理接口
 */
export default {
  // 获取全部公告（包含不可见的），分页
  getAnnouncements(page, size, keyword = '') {
    return request({
      url: '/manage/announcement/',
      method: 'get',
      params: { 
        page,
        size,
        keyword
      }
    })
  } ,
  // 获取单条公告详情
  getAnnouncement(id) {
    return request({
      url: '/manage/announcement/',
      method: 'get',
      params: { id }
    })
  },
  // 新增公告
  createAnnouncement(data) {
    return request({
      url: '/manage/announcement/',
      method: 'post',
      data
    })
  },
  // 编辑公告
  updateAnnouncement(data) {
    return request({
      url: '/manage/announcement/',
      method: 'put',
      data
    })
  },
  // 删除公告
  deleteAnnouncement(id) {
    return request({
      url: '/manage/announcement/',
      method: 'delete',
      params: { id }
    })
  },
  // 切换可见 / 不可见
  updateVisible(id, visible) {
    return request({
      url: '/manage/announcement/visible/',
      method: 'patch',
      data: { id, visible }
    })
  }
}
