import request from '@/utils/request'
export default {
    GetAnnouncements(id, params) {
        return request({
            url: `/competition/announcements/${id}/`,
            method: 'get',
            params
        });
    }
}