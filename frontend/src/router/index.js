import { createRouter, createWebHistory } from 'vue-router'
import Register from '../main/register.vue'
import problem_api from '@/api/problem/details'
import competition_problem_api from '@/api/competition/problem'
import permission_api from '@/admin/api/permission'
import { useCompetitionStore } from '@/store/competition'
import { useStore } from '@/store/user'  // 修改为 useStore
import { ElMessage } from 'element-plus'

// 先定义路由守卫函数
const checkAuth = (to, from, next) => {
  const userStore = useStore()  
  // 检查是否已登录
  if (!userStore.user.isLoggedIn) {  
    ElMessage.warning('请先登录！')
    next({ path: '/' })
  } else {
    // 已登录，允许访问
    next()
  }
}

// 后台权限守卫：无查看权限不允许进入页面，超管专属页面额外校验
const checkAdminAuth = async (to, from, next) => {
  const userStore = useStore()
  if (!userStore.user.isLoggedIn) {
    ElMessage.warning('请先登录！')
    next({ path: '/' })
    return
  }
  if (!userStore.permissionLoaded) {
    try {
      const res = await permission_api.getMyPermissions()
      if (res && res.code === 0) {
        userStore.setPermissions(res.data)
      }
    } catch (error) {
      ElMessage.error('权限信息获取失败')
    }
  }
  const module = to.meta.module
  if (module && !userStore.hasPerm(module, 'view')) {
    ElMessage.error('没有该模块的查看权限')
    next(false)
    return
  }
  if (to.meta.superOnly && !userStore.permissions.is_super_admin) {
    ElMessage.error('仅超级管理员可访问')
    next(false)
    return
  }
  next()
}

const frontendRoutes = [
  {
    path: '',
    name: 'home',
    component: () => import('@/main/home.vue'),
  },
  {
    path: '/learn',
    name: 'learn',
    component: () => import('@/main/learn.vue'),
  },
  {
    path: '/problems',
    name: 'problems',
    component: () => import('@/main/problem.vue'),
  },
  {
    path: '/competition',
    name: 'competition',
    component: () => import('@/main/competition.vue')
  },
  {
    path: '/ai',
    name: 'ai',
    component: () => import('@/main/ai.vue')
  },
  {
    path: '/match/:id',
    component: () => import('@/components/competition/home.vue'),
    props: true,
    children:[
      {
        path: 'overview',
        name: 'overview',
        component: ()=>import('@/components/competition/match.vue'),
        props: true
      },
      {
        path: 'problem',
        name: 'problem',
        component: ()=>import('@/components/competition/problems.vue'),
        props: true 
      },
      {
        path: 'rank',
        name: 'rank',
        component: ()=>import('@/components/competition/rankings.vue'),
        props: true
      },
      {
        path: 'submission',
        name: 'submission',
        component: ()=>import('@/components/competition/submissions.vue'),
        props: true
      },
      {
        path: 'announcement',
        name: 'announcement',
        component: ()=>import('@/components/competition/announcements.vue'),
        props: true
      },
      {
        path: '',
        redirect: 'overview'
      }
    ]
  },
  {
    path: '/about',
    name: 'about',
    component: () => import('@/main/about.vue'),
    children:[
      {
        path:'judger',
        name:'judger',
        component:()=>import('@/main/judger.vue')
      },
      {
        path: 'faq',
        name: 'faq',
        component: () => import('@/main/faq.vue')
      }
    ]
  },
  {
    path: '/register',
    name: 'Register',
    component: Register
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/main/login.vue')
  },
  {
    path: '/reset',
    name: 'Reset',
    component: () => import('@/main/reset.vue')
  },
  {
    path:'/user',
    name:'user',
    component:()=>import('@/main/user.vue'),
    beforeEnter: checkAuth,
    children:[
      {
        path:'user-home',
        name:'user-home',
        component:()=>import('@/components/user/user-home.vue')
      },
      {
        path:'personalCenter',
        name:'PersonalCenter',
        component:()=>import('@/components/user/PersonalCenter.vue')
      },
      {
        path:'account',
        name:'account',
        component:()=>import('@/components/user/account.vue')
      }
    ]
  },
  {
    path:'/user/submissions',
    name:'UserSubmissions',
    component:()=>import('@/components/user/submitions.vue'),
    beforeEnter: checkAuth
  }
]
const adminRoutes = [
  {
    path: '/admin',
    component: () => import('@/admin/layout.vue'),
    beforeEnter: checkAdminAuth,
    children: [
      {
        path: '',
        name: 'admin',
        component: () => import('@/admin/index.vue'),
        meta: { title: '仪表盘' }
      },
      {
        path: 'home/announcements',
        name: 'admin-announcements',
        component: () => import('@/admin/home/announcements.vue'),
        meta: { title: '公告管理', module: 'announcement' }
      },
      {
        path: 'home/announcements/create',
        name: 'admin-announcement-create',
        component: () => import('@/admin/home/announcementEdit.vue'),
        meta: { title: '新建公告', module: 'announcement' }
      },
      {
        path: 'home/announcements/edit/:id',
        name: 'admin-announcement-edit',
        component: () => import('@/admin/home/announcementEdit.vue'),
        meta: { title: '编辑公告', module: 'announcement' }
      },
      {
        path: 'problems',
        name: 'admin-problems',
        component: () => import('@/admin/problem/problems.vue'),
        meta: { title: '题目列表', module: 'problem' }
      },
      {
        path: 'problems/create',
        name: 'admin-problem-create',
        component: () => import('@/admin/problem/problemEdit.vue'),
        meta: { title: '新建题目', module: 'problem' }
      },
      {
        path: 'problems/edit/:id',
        name: 'admin-problem-edit',
        component: () => import('@/admin/problem/problemEdit.vue'),
        meta: { title: '编辑题目', module: 'problem' }
      },
      {
        path: 'problem/tags',
        name: 'admin-problem-tags',
        component: () => import('@/admin/problem/tags.vue'),
        meta: { title: '标签列表', module: 'problem' }
      },
      {
        path: 'problem/testcases',
        name: 'admin-problem-testcases',
        component: () => import('@/admin/problem/testcases.vue'),
        meta: { title: '用例列表', module: 'problem' }
      },
      {
        path: 'users',
        name: 'admin-users',
        component: () => import('@/admin/user/users.vue'),
        meta: { title: '用户列表', module: 'user' }
      },
      {
        path: 'permissions',
        name: 'admin-permissions',
        component: () => import('@/admin/system/permissions.vue'),
        meta: { title: '权限列表', superOnly: true }
      }
    ]
  },
]

const routes = [
  {
    path: '',
    component: () => import('@/rest/frontend.vue'),
    children: frontendRoutes
  },
  ...adminRoutes,
  {
    path: '/problem/:id',
    name: 'ProblemDetails',
    component: () => import('@/components/problem/details.vue'),
    props: true,
    beforeEnter: async (to, from, next) => {
      try {
        // 预获取题目数据
        const response = await problem_api.getProblemDetails(to.params.id);
        // 将数据附加到路由上
        to.params.problemData = response.data || {};
        next();
      } catch (error) {
        console.error('获取题目数据失败:', error);
        // 仍然允许导航，但页面会显示错误状态
        to.params.problemError = true;
        next();
      }
    }
  },
  {
    path: '/competition/problemslist/:competition_id/problem/:problem_id',
    name: 'CompetitionProblemDetails',
    component: () => import('@/components/competition/datails.vue'),
    props: true,
    beforeEnter: async (to, from, next) => {
      try {
        // 预获取题目数据
        const response = await competition_problem_api.getProblemDetails(
          to.params.competition_id,
          to.params.problem_id
        );
        // 将数据附加到路由上
        to.params.problemData = response.data || {};
        next();
      } catch (error) {
        console.error('获取比赛题目数据失败:', error);
        // 仍然允许导航，但页面会显示错误状态
        to.params.problemError = true;
        next();
      }
    }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 比赛密码校验路由守卫
router.beforeEach((to, from, next) => {
  // 检查是否为比赛相关页面
  if (to.path.startsWith('/match/')) {
    const matchId = to.params.id
    if (matchId) {
      const store = useCompetitionStore()
      if (to.name !== 'overview' && !store.isAuthenticated(matchId)) {
        next({ 
          name: 'overview',
          params: { id: matchId },
          replace: true
        })
        return
      }
    }
  }
  next()
})

export default router
