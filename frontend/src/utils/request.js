import axios from "axios";
import { ElMessage } from 'element-plus';
import { useStore } from '@/store/user'; // 引入Pinia用户store
import router from '@/router';  // 引入router

const baseURL = import.meta.env.VITE_API_URL

// 1.创建网络请求对象
const instance = axios.create({
    baseURL: baseURL,
    timeout: 60000,  // 增加超时时间
    withCredentials: true  // 允许跨域携带认证信息
})

// 公开接口无需鉴权，不携带 token（/home/admin/ 仍属于管理端接口）
const isPublicPath = (url) => {
    if (!url) return false;
    let path = url;
    if (baseURL && path.startsWith(baseURL)) {
        path = path.slice(baseURL.length);
    }
    if (path.startsWith('/home/admin/')) return false;
    return path === '/home' || path.startsWith('/home/') || path.startsWith('/home?');
}

// 登录/注册/刷新 token 等鉴权接口不需要携带 token，也不应触发过期刷新流程
const isAuthFreePath = (url) => {
    if (!url) return false;
    let path = url;
    if (baseURL && path.startsWith(baseURL)) {
        path = path.slice(baseURL.length);
    }
    return [
        '/user/login/',
        '/user/register/',
        '/user/update_password/',
        '/utils/token/refresh/'
    ].some(p => path === p || path.startsWith(p + '?'));
}

// 从 store / localStorage 读取 token
const readTokens = () => {
    let accessToken = '';
    let refreshToken = '';
    try {
        const store = useStore();
        accessToken = store.user.access_token || '';
        refreshToken = store.user.refresh_token || '';
    } catch (e) {
        // pinia 尚未就绪时回退到本地缓存
    }
    if (!accessToken || !refreshToken) {
        try {
            const cached = JSON.parse(localStorage.getItem('user') || '{}');
            accessToken = accessToken || cached.access_token || cached.user?.access_token || '';
            refreshToken = refreshToken || cached.refresh_token || cached.user?.refresh_token || '';
        } catch (e) {
            console.error('解析用户信息失败:', e);
        }
    }
    return { accessToken, refreshToken };
}

// 判断 JWT 是否已过期（提前 10 秒视为过期，避免边界时刻发出 401 请求）
const isTokenExpired = (token) => {
    if (!token) return true;
    try {
        const payload = token.split('.')[1];
        if (!payload) return false;
        const base64 = payload.replace(/-/g, '+').replace(/_/g, '/');
        const padded = base64 + '='.repeat((4 - base64.length % 4) % 4);
        const exp = JSON.parse(atob(padded)).exp;
        if (!exp) return false;
        return exp * 1000 <= Date.now() + 10000;
    } catch (e) {
        return false;
    }
}

// 登录过期：清空前端缓存并提示重新登录
const handleSessionExpired = () => {
    try {
        const store = useStore();
        store.logout();
    } catch (e) {
        // ignore
    }
    localStorage.removeItem('user');
    router.replace('/');
    ElMessage({
        message: '登录已过期，请重新登录',
        type: 'error',
        duration: 3000
    });
}

// 刷新 token（并发请求共用同一个刷新流程）
let refreshPromise = null;
const refreshAccessToken = () => {
    if (refreshPromise) return refreshPromise;
    refreshPromise = (async () => {
        const { refreshToken } = readTokens();
        if (!refreshToken) throw new Error('NO_REFRESH_TOKEN');
        const res = await axios.post(baseURL + '/utils/token/refresh/', {
            refresh_token: refreshToken
        });
        const new_access_token = res.data?.data?.access_token;
        const new_refresh_token = res.data?.data?.refresh_token;
        if (!new_access_token) throw new Error('REFRESH_FAILED');
        const store = useStore();
        store.set_access_token(new_access_token);
        if (new_refresh_token) store.set_refresh_token(new_refresh_token);
        try {
            const user = JSON.parse(localStorage.getItem('user') || '{}');
            user.access_token = new_access_token;
            if (user.user) user.user.access_token = new_access_token;
            if (new_refresh_token) {
                user.refresh_token = new_refresh_token;
                if (user.user) user.user.refresh_token = new_refresh_token;
            }
            localStorage.setItem('user', JSON.stringify(user));
        } catch (e) {
            console.error('更新本地用户信息失败:', e);
        }
        return new_access_token;
    })().finally(() => {
        refreshPromise = null;
    });
    return refreshPromise;
}

// 2.1.请求拦截：发请求前检查 token，已过期则先刷新，避免必然出现的 401
instance.interceptors.request.use(
    async config => {
        if (isPublicPath(config.url) || isAuthFreePath(config.url)) {
            if (config.headers) {
                delete config.headers.Authorization;
                delete config.headers.authorization;
            }
            return config;
        }
        let { accessToken, refreshToken } = readTokens();
        if (accessToken && isTokenExpired(accessToken)) {
            if (!refreshToken) {
                handleSessionExpired();
                return Promise.reject(new Error('登录已过期'));
            }
            try {
                accessToken = await refreshAccessToken();
            } catch (e) {
                handleSessionExpired();
                return Promise.reject(e);
            }
        }
        if (accessToken) {
            config.headers = {
                ...config.headers,
                'Authorization': `Bearer ${accessToken}`
            };
        }
        return config
    },
    error => {
        return Promise.reject(error)
    }
)

// 2.2.响应拦截
instance.interceptors.response.use(
    response => {
        return response.data
    },
    async error => {  // 拦截器失败函数
        const { response, config } = error;
        if (response && response.status === 401 && config && !config._retried && !isAuthFreePath(config.url)) {
            // access_token 失效，刷新后重试原请求
            try {
                const new_access_token = await refreshAccessToken();
                config._retried = true;
                config.headers = {
                    ...config.headers,
                    'Authorization': `Bearer ${new_access_token}`
                };
                return instance(config);
            } catch (e) {
                // refresh_token 过期或失效，清空缓存并提示重新登录
                handleSessionExpired();
                return Promise.reject(e);
            }
        }
        return Promise.reject(error);
    }
)

//2.导出网络请求对象
export default instance;