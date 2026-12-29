import request from '@/utils/request'


export default {
    getTags(page, size, keyword) {
        return request({
            url: '/manage/tags/',
            method: 'get',
            params: {
                page: page,
                size: size,
                keyword: keyword
            }
        })
    },
    createTag(name) {
        return request({
            url: '/manage/tags/',
            method: 'post',
            data: { name }
        })
    },
    updateTag(id, name) {
        return request({
            url: '/manage/tags/',
            method: 'put',
            data: { id, name }
        })
    },
    deleteTag(id) {
        return request({
            url: '/manage/tags/',
            method: 'delete',
            data: { id }
        })
    }
}
