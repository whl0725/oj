import request from '@/utils/request'

/**
 * 后台比赛中心接口
 * 列表/详情/增删改 均走 /manage/competition/ 前缀，由后台模块权限自动校验
 */
export default {
  // 比赛列表（分页、关键词、赛制、状态筛选）
  getCompetitions(params) {
    return request({
      url: '/manage/competition/',
      method: 'get',
      params
    })
  },
  // 比赛详情
  getCompetition(id) {
    return request({
      url: `/manage/competition/${id}/`,
      method: 'get'
    })
  },
  // 新建比赛
  createCompetition(data) {
    return request({
      url: '/manage/competition/',
      method: 'post',
      data
    })
  },
  // 编辑比赛
  updateCompetition(id, data) {
    return request({
      url: `/manage/competition/${id}/`,
      method: 'put',
      data
    })
  },
  // 切换可见状态
  updateCompetitionVisible(id, visible) {
    return request({
      url: `/manage/competition/${id}/`,
      method: 'patch',
      data: { visible }
    })
  },
  // 切换首页宣传状态
  updateCompetitionPromoted(id, is_promoted) {
    return request({
      url: `/manage/competition/${id}/`,
      method: 'patch',
      data: { is_promoted }
    })
  },
  // 删除比赛
  deleteCompetition(id) {
    return request({
      url: `/manage/competition/${id}/`,
      method: 'delete'
    })
  },
  // 比赛数据（比赛结束后查看统计与排名）
  getCompetitionData(id) {
    return request({
      url: `/manage/competition/${id}/data/`,
      method: 'get'
    })
  },
  // 比赛题目列表
  getCompetitionProblems(id) {
    return request({
      url: `/manage/competition/${id}/problems/`,
      method: 'get'
    })
  },
  // 可添加到比赛的题目候选
  getAvailableCompetitionProblems(id, params) {
    return request({
      url: `/manage/competition/${id}/problems/`,
      method: 'get',
      params: { available: 1, ...params }
    })
  },
  // 添加比赛题目
  addCompetitionProblem(id, data) {
    return request({
      url: `/manage/competition/${id}/problems/`,
      method: 'post',
      data
    })
  },
  // 编辑比赛题目（别名、分值）
  updateCompetitionProblem(id, cpId, data) {
    return request({
      url: `/manage/competition/${id}/problems/${cpId}/`,
      method: 'put',
      data
    })
  },
  // 移除比赛题目
  removeCompetitionProblem(id, cpId) {
    return request({
      url: `/manage/competition/${id}/problems/${cpId}/`,
      method: 'delete'
    })
  },
  // 比赛公告列表
  getCompetitionAnnouncements(id) {
    return request({
      url: `/manage/competition/${id}/announcements/`,
      method: 'get'
    })
  },
  // 关联已有公告或新建公告并关联
  addCompetitionAnnouncement(id, data) {
    return request({
      url: `/manage/competition/${id}/announcements/`,
      method: 'post',
      data
    })
  },
  // 移除比赛关联的公告
  removeCompetitionAnnouncement(id, announcementId) {
    return request({
      url: `/manage/competition/${id}/announcements/${announcementId}/`,
      method: 'delete'
    })
  }
}
