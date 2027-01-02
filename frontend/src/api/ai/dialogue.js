import request from '@/utils/request'

export default {
    getDialogue(data) {
        return request({
            url: '/ai/',
            method: 'post',
            data: data
        })
    },
    //获取最近十条记录
    getHistory(){
        return request({
            url: '/ai/history/',
            method: 'get'
        })
    },
    getDetails(chatId){
        return request({
            url: 'ai/details_process/',
            method: 'post',
            data: {
                chat_id: chatId
            }
        })
    },
    // 获取聊天历史
    getChatHistory(chatId) {
        return request({
            url: `/ai/chat/${chatId}/history/`,
            method: 'get'
        })
    },

    async sendStreamMessage(content, userId, kb_id, chat_id) {
        console.log('Sending message with chat_id:', chat_id) // 添加日志
        const baseURL = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '')
        const response = await fetch(`${baseURL}/ai/`, {
            method: 'POST',
            headers: {
                'Accept': 'text/event-stream',
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                message: content,
                user_id: userId,
                kb_id: kb_id,
                chat_id: chat_id || '' // 确保传递chat_id
            })
        });
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return response;
    }
} 

