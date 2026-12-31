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
    },
    submitProblem(competitionId, problemId, code, language){
        return request({
            url: '/competition/submit/',
            method: 'post',
            data: {
                competition_id: competitionId,
                problem_id: problemId,
                code: code,
                language: language
            }
        });
    }
} 

