import request from '@/utils/request'

/**
 * 后台用户中心接口
 */
export default {
  // 用户列表（分页、关键词搜索）
  getUsers(params) {
    return request({
      url: '/manage/user/',
      method: 'get',
      params
    })
  },
  // 创建用户
  createUser(data) {
    return request({
      url: '/manage/user/',
      method: 'post',
      data
    })
  },
  // 用户详情
  getUserDetail(id) {
    return request({
      url: `/manage/user/${id}/`,
      method: 'get'
    })
  },
  // 编辑用户信息
  updateUser(id, data) {
    return request({
      url: `/manage/user/${id}/`,
      method: 'put',
      data
    })
  },
  // 启用/禁用用户
  updateUserStatus(id, isDisabled) {
    return request({
      url: `/manage/user/${id}/status/`,
      method: 'patch',
      data: { is_disabled: isDisabled }
    })
  },
  // 重置用户密码
  resetPassword(id, password) {
    return request({
      url: `/manage/user/${id}/reset_password/`,
      method: 'post',
      data: { password }
    })
  },
  // 分配管理员权限（默认最低：全部模块仅可查看）
  assignAdmin(id) {
    return request({
      url: `/manage/user/${id}/assign_admin/`,
      method: 'post'
    })
  },
  // 删除用户
  deleteUser(id) {
    return request({
      url: `/manage/user/${id}/`,
      method: 'delete'
    })
  }
}