import request from '@/utils/request'

/**
 * 后台权限管理接口
 */
export default {
  // 管理员列表（超管配置权限时使用）
  getAdmins() {
    return request({
      url: '/manage/admin/list/',
      method: 'get'
    })
  },
  // 查询某个管理员的模块权限
  getAdminPermissions(userId) {
    return request({
      url: `/manage/admin/permissions/${userId}/`,
      method: 'get'
    })
  },
  // 设置某个管理员的模块权限
  updateAdminPermissions(userId, permissions) {
    return request({
      url: `/manage/admin/permissions/${userId}/`,
      method: 'put',
      data: { permissions }
    })
  },
  // 当前登录用户的模块权限
  getMyPermissions() {
    return request({
      url: '/user/permissions/',
      method: 'get'
    })
  }
}
