import request from '@/utils/request'

export default {
  // 获取比赛排行榜
  getRankings(competitionId, params) {
    return request({
      url: `/competition/rankings/${competitionId}/`,
      method: 'get',
      params
    })
  }
}