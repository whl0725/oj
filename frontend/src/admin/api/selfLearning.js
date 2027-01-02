import request from '@/utils/request'

/**
 * 后台自学习模块接口
 * 概览、额外训练数据上传、重新训练触发与训练状态轮询
 */
export default {
  getOverview() {
    return request({
      url: '/manage/self-learning/',
      method: 'get'
    })
  },
  uploadExtra(data) {
    return request({
      url: '/manage/self-learning/extra/',
      method: 'post',
      data
    })
  },
  clearExtra() {
    return request({
      url: '/manage/self-learning/extra/',
      method: 'delete'
    })
  },
  startTraining(sources) {
    return request({
      url: '/manage/self-learning/train/',
      method: 'post',
      data: { sources }
    })
  },
  getStatus() {
    return request({
      url: '/manage/self-learning/status/',
      method: 'get'
    })
  }
}
