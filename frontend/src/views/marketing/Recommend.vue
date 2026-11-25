<template>
  <div class="page-card">
    <h3 style="margin-bottom: 16px; color: #1B3A5C">营销推荐</h3>
    <div class="search-bar">
      <el-input v-model="query.car_model" placeholder="搜索车型" clearable style="width: 180px" @keyup.enter="search" />
      <el-select v-model="query.churn_risk_level" placeholder="风险等级" clearable style="width: 180px">
        <el-option label="高风险" value="高风险" />
        <el-option label="中风险" value="中风险" />
        <el-option label="低风险" value="低风险" />
      </el-select>
      <el-button type="primary" @click="search">
        <el-icon><Search /></el-icon>查询
      </el-button>
      <el-button @click="resetQuery">
        <el-icon><Refresh /></el-icon>重置
      </el-button>
    </div>
    <el-table :data="tableData" v-loading="loading" border stripe>
      <el-table-column prop="id" label="ID" />
      <el-table-column prop="car_model" label="车型" />
      <el-table-column prop="car_category" label="车辆类别" />
      <el-table-column prop="power_type" label="动力类型" />
      <el-table-column prop="satisfaction_score" label="满意度" />
      <el-table-column prop="churn_risk_level" label="风险等级">
        <template #default="{ row }">
          <el-tag
            :type="row.churn_risk_level === '高风险' ? 'danger' : row.churn_risk_level === '中风险' ? 'warning' : 'success'"
            size="small"
          >
            {{ row.churn_risk_level }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" min-width="120">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="viewRecommend(row)">查看推荐</el-button>
        </template>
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
    <!-- 推荐详情对话框 -->
    <el-dialog v-model="detailVisible" title="营销推荐详情" width="650px">
      <div v-loading="detailLoading">
        <el-descriptions :column="1" border v-if="detail">
          <el-descriptions-item label="客户ID">{{ detail.customer_id || '--' }}</el-descriptions-item>
          <el-descriptions-item label="车型">{{ detail.customer_info?.car_model || '--' }}</el-descriptions-item>
          <el-descriptions-item label="风险等级">{{ detail.risk_level || '--' }}</el-descriptions-item>
          <el-descriptions-item label="推荐策略">{{ detail.strategies?.map(item => item.name).join('、') || '--' }}</el-descriptions-item>
          <el-descriptions-item label="推荐措施">{{ detail.strategies?.map(item => item.description).join('；') || '--' }}</el-descriptions-item>
          <el-descriptions-item label="推荐理由">{{ detail.reasons?.join('；') || '--' }}</el-descriptions-item>
        </el-descriptions>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import request from '@/utils/request'

const route = useRoute()
const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const detailVisible = ref(false)
const detailLoading = ref(false)
const detail = ref(null)

const query = ref({
  car_model: '',
  churn_risk_level: '',
  page: 1,
  page_size: 10
})

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('/api/marketing/list', { params: query.value })
    const d = res.data || res
    tableData.value = d.list || d.items || []
    total.value = d.total || 0
  } catch { /* 错误已在拦截器中处理 */ } finally {
    loading.value = false
  }
}

const search = () => { query.value.page = 1; loadData() }
const resetQuery = () => { query.value = { car_model: '', churn_risk_level: '', page: 1, page_size: 10 }; loadData() }

const viewRecommend = async (row) => {
  detailVisible.value = true
  detailLoading.value = true
  detail.value = null
  try {
    const res = await request.get(`/api/marketing/recommend/${row.id}`)
    detail.value = res.data || res
  } catch { /* 错误已在拦截器中处理 */ } finally {
    detailLoading.value = false
  }
}

onMounted(() => {
  if (route.query.id) {
    query.value.car_model = ''
  }
  loadData()
})
</script>
