<template>
  <div class="app-layout">
    <Sidebar :isCollapsed="isCollapsed" />
    <div class="main-area">
      <Header :isCollapsed="isCollapsed" @toggle="isCollapsed = !isCollapsed" />
      <div class="content-area">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import Sidebar from './Sidebar.vue'
import Header from './Header.vue'

/* 侧边栏折叠状态 */
const isCollapsed = ref(false)
</script>

<style scoped>
.app-layout {
  display: flex;
  height: 100vh;
  overflow: hidden;
}
.main-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
.content-area {
  flex: 1;
  padding: 16px;
  overflow-y: auto;
  background: #F5F7FA;
}
</style>
