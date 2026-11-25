<template>
  <div class="page-card">
    <h3 style="margin-bottom: 16px; color: #1B3A5C">登录日志</h3>
    <div class="search-bar">
      <el-input v-model="query.username" placeholder="搜索用户名" clearable style="width: 180px" @keyup.enter="search" />
      <el-button type="primary" @click="search"><el-icon><Search /></el-icon>查询</el-button>
      <el-button @click="resetQuery"><el-icon><Refresh /></el-icon>重置</el-button>
    </div>
    <el-table :data="tableData" v-loading="loading" border stripe>
      <el-table-column prop="id" label="ID" />
      <el-table-column prop="user_id" label="用户ID" />
      <el-table-column prop="username" label="用户名" />
      <el-table-column prop="ip_address" label="IP地址" />
      <el-table-column prop="action" label="操作" />
      <el-table-column prop="created_at" label="登录时间">
        <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
      </el-table-column>
    </el-table>
    <div class="pagination-wrap">
      <el-pagination
        v-model:current-page="query.page"
        v-model:page-size="query.page_size"
        :total="total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadData"
        @current-change="loadData"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '@/utils/request'
import { formatTime } from '@/utils/time'

const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const query = ref({ username: '', page: 1, page_size: 10 })

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('/api/admin/login-logs', { params: query.value })
    const d = res.data || res
    tableData.value = d.list || d.items || []
    total.value = d.total || 0
  } catch { /* 错误已在拦截器中处理 */ } finally { loading.value = false }
}

const search = () => { query.value.page = 1; loadData() }
const resetQuery = () => { query.value = { username: '', page: 1, page_size: 10 }; loadData() }

onMounted(() => loadData())
</script>
