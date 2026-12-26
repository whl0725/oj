import request from '@/utils/request'
export default {
    getProblemList(id) {
        return request({
            url: `/competition/problemslist/${id}/`,
            method: 'get'
        });
    },
    getProblemDetails(competition_id, problem_id){
        return request({
            url: `/competition/problemslist/${competition_id}/problem/${problem_id}/`,
            method: 'get'
        });
    }
} 

