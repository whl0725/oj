import request from '@/utils/request'

export default {
    ProblemSubmit(password) {
        return request({
            url: '/competition/match/',
            method: 'post',
            data: {
                password: password
            }
        });
    },
    Description(id) {
        return request({
            url: `/competition/description/${id}/`,
            method: 'get'
        });
    },
    Password(id, password){
        return request({
            url: '/competition/password/',
            method: 'post',
            data: {
                id: id,
                password: password
            }
        });
    }
} 