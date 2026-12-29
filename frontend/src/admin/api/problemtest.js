import request from '@/utils/request'

/**
 * 后台测试用例接口 前缀，由后台模块权限自动校验
 */
export default {
    // 获取题目测试用例列表
    list(page, size, keywords, problem_id) {
        // 同时兼容对象传参和位置参数
        const query = typeof page === 'object' && page !== null
            ? {
                page: page.page,
                size: page.size,
                keyword: page.keyword ?? page.keywords,
                problem_id: page.problem_id
            }
            : { page, size, keyword: keywords, problem_id }
        return request({
            url: '/manage/problemtest/',
            method: 'get',
            params: query,
        })
    },
    // 删除题目的测试用例
    remove(problemId) {
        return request({
            url: '/manage/problemtest/',
            method: 'delete',
            data: { problem_id: problemId }
        })
    },
}
