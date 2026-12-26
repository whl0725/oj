import request from '@/utils/request'
 
export default {
  // 获取首页公告
  getAnnouncements(page = 1, pageSize = 5) {
    return request({
      url: '/home',
      method: 'get',
      params: {
        page: page,
        page_size: pageSize
      }
    })
  },
} 