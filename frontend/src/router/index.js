import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

/* 路由配置 */
const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录' }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { title: '注册' }
  },
  /* 大屏页面，独立路由不使用布局 */
  {
    path: '/screen/customer',
    name: 'CustomerScreen',
    component: () => import('@/views/screen/CustomerScreen.vue'),
    meta: { title: '客户数据大屏' }
  },
  {
    path: '/screen/risk',
    name: 'RiskScreen',
    component: () => import('@/views/screen/RiskScreen.vue'),
    meta: { title: '流失风险大屏' }
  },
  {
    path: '/screen/business',
    name: 'BusinessScreen',
    component: () => import('@/views/screen/BusinessScreen.vue'),
    meta: { title: '经营分析大屏' }
  },
  {
    path: '/',
    component: () => import('@/layout/AppLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '系统首页' }
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('@/views/Profile.vue'),
        meta: { title: '个人信息' }
      },
      {
        path: 'data/list',
        name: 'DataList',
        component: () => import('@/views/data/DataList.vue'),
        meta: { title: '数据列表' }
      },
      {
        path: 'data/upload',
        name: 'DataUpload',
        component: () => import('@/views/data/DataUpload.vue'),
        meta: { title: '数据上传' }
      },
      {
        path: 'data/preprocess',
        name: 'DataPreprocess',
        component: () => import('@/views/data/DataPreprocess.vue'),
        meta: { title: '数据预处理' }
      },
      {
        path: 'analysis/distribution',
        name: 'Distribution',
        component: () => import('@/views/analysis/Distribution.vue'),
        meta: { title: '客户分布分析' }
      },
      {
        path: 'analysis/consumption',
        name: 'Consumption',
        component: () => import('@/views/analysis/Consumption.vue'),
        meta: { title: '消费行为分析' }
      },
      {
        path: 'analysis/satisfaction',
        name: 'Satisfaction',
        component: () => import('@/views/analysis/Satisfaction.vue'),
        meta: { title: '满意度分析' }
      },
      {
        path: 'analysis/correlation',
        name: 'Correlation',
        component: () => import('@/views/analysis/Correlation.vue'),
        meta: { title: '相关性分析' }
      },
      {
        path: 'model/train',
        name: 'ModelTrain',
        component: () => import('@/views/model/ModelTrain.vue'),
        meta: { title: '模型训练' }
      },
      {
        path: 'model/evaluate',
        name: 'ModelEvaluate',
        component: () => import('@/views/model/ModelEvaluate.vue'),
        meta: { title: '模型评估' }
      },
      {
        path: 'model/compare',
        name: 'ModelCompare',
        component: () => import('@/views/model/ModelCompare.vue'),
        meta: { title: '模型对比' }
      },
      {
        path: 'predict/single',
        name: 'PredictSingle',
        component: () => import('@/views/predict/PredictSingle.vue'),
        meta: { title: '单客户预测' }
      },
      {
        path: 'risk/overview',
        name: 'RiskOverview',
        component: () => import('@/views/risk/RiskOverview.vue'),
        meta: { title: '风险概览' }
      },
      {
        path: 'risk/high-risk',
        name: 'HighRisk',
        component: () => import('@/views/risk/HighRisk.vue'),
        meta: { title: '高风险客户' }
      },
      {
        path: 'marketing/recommend',
        name: 'Recommend',
        component: () => import('@/views/marketing/Recommend.vue'),
        meta: { title: '营销推荐' }
      },
      {
        path: 'admin/users',
        name: 'UserManage',
        component: () => import('@/views/admin/UserManage.vue'),
        meta: { title: '用户管理' }
      },
      {
        path: 'admin/roles',
        name: 'RoleManage',
        component: () => import('@/views/admin/RoleManage.vue'),
        meta: { title: '角色管理' }
      },
      {
        path: 'admin/menus',
        name: 'MenuManage',
        component: () => import('@/views/admin/MenuManage.vue'),
        meta: { title: '菜单管理' }
      },
      {
        path: 'admin/login-logs',
        name: 'LoginLogs',
        component: () => import('@/views/admin/LoginLogs.vue'),
        meta: { title: '登录日志' }
      },
      {
        path: 'admin/operation-logs',
        name: 'OperationLogs',
        component: () => import('@/views/admin/OperationLogs.vue'),
        meta: { title: '操作日志' }
      }
    ]
  },
  { path: '/:pathMatch(.*)*', redirect: '/dashboard' }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

/* 路由守卫 */
router.beforeEach(async (to, from, next) => {
  const whiteList = ['/login', '/register', '/screen/customer', '/screen/risk', '/screen/business']
  const token = localStorage.getItem('token')
  if (whiteList.includes(to.path)) {
    next()
  } else if (!token) {
    next('/login')
  } else {
    const userStore = useUserStore()
    if (!userStore.userInfo) {
      try {
        await userStore.getInfo()
      } catch {
        userStore.logout()
        next('/login')
        return
      }
    }
    next()
  }
})

export default router
