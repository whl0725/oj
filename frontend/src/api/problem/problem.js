import request from '@/utils/request'

export default {
   getProblemtag() {
    return request({
        url: '/problem/tag/',
        method: 'get'
    })
   },
   getProblemList(page = 1, pageSize = 10, difficulty = '', keyword = '') {
       return request({
           url: '/problem/list',
           method: 'get',
           params: {
               page,
               page_size: pageSize,
               difficulty,
               keyword
           }
       })
   },
}