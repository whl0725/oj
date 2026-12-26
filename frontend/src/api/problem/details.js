import request from '@/utils/request'

export default {
    ProblemSubmit(problemId, code, language, username,competitionId) {
        return request({
            url: '/judger/submit/',
            method: 'post',
            data: {
                problem_id: problemId,
                code: code,
                language: language,
                user_id: username || localStorage.getItem('user_id'),
                competition_id: competitionId
            }
        });
    },
 
    getProblemDetails(problemId) {
        return request({
            url: `/problem/details/?problem_id=${problemId}`,
            method: 'get'
        });
    },
    // 获取提交结果
    getSubmissionResult(submissionId) {
        return request({
            url: `/judger/result/`,
            method: 'post',
            data: {
              "submit_id": submissionId
            }
        });
    },
    // 运行代码
    runCode(problemId, code, language, username,test_case) {
        return request({
            url: '/judger/run/',
            method: 'post',
            data: {
                problem_id: problemId,
                code: code,
                language: language,
                user_id: username || localStorage.getItem('user_id'),
                test: test_case
            }
        });
    },
    getRunResult(runId){
        console.log(runId)
        return request({
            url: '/judger/run_result/',
            method: 'post',
            data: {
                run_id: runId
            }
        });
    }
} 