import { defineStore } from 'pinia'
import { ref } from 'vue'
import request from '@/utils/request'

/**
 * 将扁平菜单列表构建为树形结构
 * 后端返回的菜单是 flat list，前端侧边栏需要树形结构
 */
function buildMenuTree(flatMenus) {
  /* 统一字段名：menu_name → name */
  const list = flatMenus.map(m => ({
    ...m,
    name: m.menu_name || m.name,
    children: []
  }))
  const map = {}
  const tree = []
  /* 先建立 id → item 的映射 */
  list.forEach(item => { map[item.id] = item })
  /* 根据 parent_id 挂载到父节点 */
  list.forEach(item => {
    if (item.parent_id && map[item.parent_id]) {
      map[item.parent_id].children.push(item)
    } else {
      tree.push(item)
    }
  })
  /* 按 sort_order 排序 */
  const sortFn = (a, b) => (a.sort_order || 0) - (b.sort_order || 0)
  tree.sort(sortFn)
  tree.forEach(t => t.children && t.children.sort(sortFn))
  return tree
}

/* 用户信息和菜单状态管理 */
export const useUserStore = defineStore('user', () => {
  const userInfo = ref(null)
  const menus = ref([])
  const token = ref(localStorage.getItem('token') || '')

  /* 登录：从后端拿到 token 并持久化 */
  async function login(form) {
    const res = await request.post('/api/auth/login', form)
    /* axios 拦截器已返回 response.data，即 {code, data, message} */
    const jwt = res.data?.token
    if (!jwt) {
      return Promise.reject(new Error(res.message || '登录失败'))
    }
    token.value = jwt
    localStorage.setItem('token', jwt)
    /* 登录响应中已包含用户信息和菜单，直接使用，避免再发一次 /info 请求 */
    if (res.data.user) {
      userInfo.value = res.data.user
    }
    if (res.data.menus) {
      menus.value = buildMenuTree(res.data.menus)
    }
    return res
  }

  /* 获取用户信息和菜单（路由守卫刷新时调用） */
  async function getInfo() {
    const res = await request.get('/api/auth/info')
    userInfo.value = res.data?.user || res.data || res.user || res
    const rawMenus = res.data?.menus || res.menus || []
    menus.value = buildMenuTree(rawMenus)
    return res
  }

  /* 更新本地用户信息 */
  function setUserInfo(info) {
    userInfo.value = { ...userInfo.value, ...info }
  }

  /* 退出登录 */
  function logout() {
    token.value = ''
    userInfo.value = null
    menus.value = []
    localStorage.removeItem('token')
  }

  return { userInfo, menus, token, login, getInfo, setUserInfo, logout }
})
