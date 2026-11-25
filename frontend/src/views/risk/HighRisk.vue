<template>
  <div class="page-card">
    <h3 style="margin-bottom: 16px; color: #1B3A5C">高风险客户</h3>
    <div class="search-bar">
      <el-input v-model="query.car_model" placeholder="搜索车型" clearable style="width: 180px" @keyup.enter="search" />
      <el-select v-model="query.car_category" placeholder="车辆类别" clearable style="width: 180px">
        <el-option label="SUV" value="SUV" />
        <el-option label="轿车" value="轿车" />
        <el-option label="MPV" value="MPV" />
        <el-option label="跑车/性能车" value="跑车/性能车" />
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
      <el-table-column prop="car_age" label="车龄" />
      <el-table-column prop="satisfaction_score" label="满意度" />
      <el-table-column prop="complaint_count" label="投诉次数" />
      <el-table-column prop="avg_annual_spend" label="年均消费" />
      <el-table-column prop="churn_risk_level" label="风险等级">
        <template #default="{ row }">
          <el-tag type="danger" size="small">{{ row.churn_risk_level }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" min-width="160">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="viewDetail(row)">详情</el-button>
          <el-button type="success" link size="small" @click="viewRecommend(row)">营销建议</el-button>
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
    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="客户详情" width="650px">
      <el-descriptions :column="2" border v-if="currentRow">
        <el-descriptions-item label="ID">{{ currentRow.id }}</el-descriptions-item>
        <el-descriptions-item label="车型">{{ currentRow.car_model }}</el-descriptions-item>
        <el-descriptions-item label="车辆类别">{{ currentRow.car_category }}</el-descriptions-item>
        <el-descriptions-item label="动力类型">{{ currentRow.power_type }}</el-descriptions-item>
        <el-descriptions-item label="购车渠道">{{ currentRow.purchase_channel }}</el-descriptions-item>
        <el-descriptions-item label="配置等级">{{ currentRow.config_level }}</el-descriptions-item>
        <el-descriptions-item label="车龄">{{ currentRow.car_age }}</el-descriptions-item>
        <el-descriptions-item label="保养次数">{{ currentRow.maintenance_count }}</el-descriptions-item>
        <el-descriptions-item label="维修次数">{{ currentRow.repair_count }}</el-descriptions-item>
        <el-descriptions-item label="年均消费">{{ currentRow.avg_annual_spend }}</el-descriptions-item>
        <el-descriptions-item label="距上次消费(天)">{{ currentRow.days_since_last_spend }}</el-descriptions-item>
        <el-descriptions-item label="到店频次">{{ currentRow.visit_frequency }}</el-descriptions-item>
        <el-descriptions-item label="满意度评分">{{ currentRow.satisfaction_score }}</el-descriptions-item>
        <el-descriptions-item label="投诉次数">{{ currentRow.complaint_count }}</el-descriptions-item>
        <el-descriptions-item label="投诉类型">{{ currentRow.complaint_type }}</el-descriptions-item>
        <el-descriptions-item label="风险等级">{{ currentRow.churn_risk_level }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/utils/request'

const router = useRouter()
const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const detailVisible = ref(false)
const currentRow = ref(null)

const query = ref({
  car_model: '',
  car_category: '',
  page: 1,
  page_size: 10
})

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('/api/risk/high-risk', { params: query.value })
    const d = res.data || res
    tableData.value = d.list || d.items || []
    total.value = d.total || 0
  } catch { /* 错误已在拦截器中处理 */ } finally {
    loading.value = false
  }
}

const search = () => { query.value.page = 1; loadData() }
const resetQuery = () => { query.value = { car_model: '', car_category: '', page: 1, page_size: 10 }; loadData() }
const viewDetail = (row) => { currentRow.value = row; detailVisible.value = true }
const viewRecommend = (row) => { router.push({ path: '/marketing/recommend', query: { id: row.id } }) }

onMounted(() => loadData())
</script>
