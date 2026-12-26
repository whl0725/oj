import request from '@/utils/request'
export default {
    sendCode(email) {
        return request({
            url: '/utils/send-reset-code/',
            method: 'post',
            data: { 
                "email": email
            }
        });
    },
    resetPassword(data) {
        return request({
            url: '/utils/reset-password/',
            method: 'post',
            data: data
        });
    }
} 

