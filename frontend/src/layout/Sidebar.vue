<template>
  <div class="sidebar" :class="{ collapsed: isCollapsed }">
    <!-- Logo 区域 -->
    <div class="sidebar-logo">
      <el-icon :size="24" color="#2B8E9E"><DataAnalysis /></el-icon>
      <span v-show="!isCollapsed" class="logo-text">车企客户流失预测</span>
    </div>
    <!-- 菜单 -->
    <el-scrollbar>
      <el-menu
        :default-active="activeMenu"
        :collapse="isCollapsed"
        :unique-opened="true"
        background-color="#1B3A5C"
        text-color="#ffffffcc"
        active-text-color="#2B8E9E"
        router
      >
        <template v-for="menu in visibleMenus" :key="menu.id">
          <!-- 有子菜单 -->
          <el-sub-menu v-if="menu.children && menu.children.length" :index="String(menu.id)">
            <template #title>
              <el-icon><component :is="menu.icon || 'Menu'" /></el-icon>
              <span>{{ menu.name }}</span>
            </template>
            <template v-for="child in filterVisible(menu.children)" :key="child.id">
              <!-- 大屏菜单：不用 el-menu-item，避免 router 模式劫持跳转 -->
              <li
                v-if="child.path && isScreenPath(child.path)"
                class="screen-menu-item"
                @click="openScreen(child.path)"
              >
                <el-icon><component :is="child.icon || 'Document'" /></el-icon>
                <span v-show="!isCollapsed">{{ child.name }}</span>
              </li>
              <el-menu-item v-else :index="child.path || String(child.id)">
                <el-icon><component :is="child.icon || 'Document'" /></el-icon>
                <span>{{ child.name }}</span>
              </el-menu-item>
            </template>
          </el-sub-menu>
          <!-- 无子菜单 -->
          <el-menu-item v-else :index="menu.path || String(menu.id)">
            <el-icon><component :is="menu.icon || 'Menu'" /></el-icon>
            <span>{{ menu.name }}</span>
          </el-menu-item>
        </template>
      </el-menu>
    </el-scrollbar>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useUserStore } from '@/stores/user'

defineProps({
  isCollapsed: { type: Boolean, default: false }
})

const route = useRoute()
const userStore = useUserStore()

/* 当前激活菜单 */
const activeMenu = computed(() => route.path)

/* 过滤隐藏菜单项 (visible !== 0) */
const filterVisible = (items) => {
  if (!items) return []
  return items.filter(item => item.visible !== 0)
}

/* 仅显示 visible 不为 0 的顶级菜单 */
const visibleMenus = computed(() => filterVisible(userStore.menus))

/* 判断是否为大屏路径 */
const isScreenPath = (path) => {
  return path && path.startsWith('/screen/')
}

/* 新窗口打开大屏 */
const openScreen = (path) => {
  window.open(path, '_blank')
}
</script>

<style scoped>
.sidebar {
  width: 220px;
  height: 100vh;
  background-color: #1B3A5C;
  transition: width 0.3s;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
.sidebar.collapsed {
  width: 64px;
}
.sidebar-logo {
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  flex-shrink: 0;
}
.logo-text {
  color: #fff;
  font-size: 15px;
  font-weight: 600;
  white-space: nowrap;
}
.el-menu {
  border-right: none;
}
.screen-menu-item {
  display: flex;
  align-items: center;
  gap: 5px;
  height: 56px;
  line-height: 56px;
  padding: 0 20px 0 44px;
  color: rgba(255, 255, 255, 0.8);
  font-size: 14px;
  cursor: pointer;
  list-style: none;
  transition: background-color 0.2s, color 0.2s;
}
.screen-menu-item:hover {
  background-color: rgba(255, 255, 255, 0.08);
  color: #2B8E9E;
}
</style>
