<template>
  <div class="page-card">
    <!-- 搜索区 -->
    <div class="search-bar">
      <el-select v-model="query.car_category" placeholder="车辆类别" clearable style="width: 180px" @change="search">
        <el-option v-for="item in filters.car_categories" :key="item" :label="item" :value="item" />
      </el-select>
      <el-select v-model="query.power_type" placeholder="动力类型" clearable style="width: 180px" @change="search">
        <el-option v-for="item in filters.power_types" :key="item" :label="item" :value="item" />
      </el-select>
      <el-select v-model="query.churn_risk_level" placeholder="流失风险等级" clearable style="width: 180px" @change="search">
        <el-option v-for="item in filters.risk_levels" :key="item" :label="item" :value="item" />
      </el-select>
      <el-select v-model="query.purchase_channel" placeholder="购车渠道" clearable style="width: 180px" @change="search">
        <el-option v-for="item in filters.purchase_channels" :key="item" :label="item" :value="item" />
      </el-select>
      <el-select v-model="query.data_year" placeholder="数据年份" clearable style="width: 180px" @change="search">
        <el-option v-for="item in filters.data_years" :key="item" :label="item + '年'" :value="item" />
      </el-select>
      <el-input v-model="query.car_model" placeholder="车型名称" clearable style="width: 180px" @keyup.enter="search" />
      <el-button type="primary" @click="search">
        <el-icon><Search /></el-icon>查询
      </el-button>
      <el-button @click="resetQuery">
        <el-icon><Refresh /></el-icon>重置
      </el-button>
    </div>
    <!-- 数据表格 -->
    <el-table :data="tableData" v-loading="loading" border stripe>
      <el-table-column prop="id" label="ID" />
      <el-table-column prop="car_model" label="车型" />
      <el-table-column prop="car_category" label="车辆类别" />
      <el-table-column prop="power_type" label="动力类型" />
      <el-table-column prop="purchase_channel" label="购车渠道" />
      <el-table-column prop="car_age" label="车龄" />
      <el-table-column prop="avg_annual_spend" label="年均消费(元)" />
      <el-table-column prop="satisfaction_score" label="满意度评分" />
      <el-table-column prop="complaint_count" label="投诉次数" />
      <el-table-column prop="churn_risk_level" label="流失风险">
        <template #default="{ row }">
          <el-tag
            :type="row.churn_risk_level === '高风险' ? 'danger' : row.churn_risk_level === '中风险' ? 'warning' : 'success'"
            size="small"
          >
            {{ row.churn_risk_level }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="data_year" label="年份" />
    </el-table>
    <!-- 分页 -->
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

const loading = ref(false)
const tableData = ref([])
const total = ref(0)
/* 筛选项（来自后端 filters 对象） */
const filters = ref({
  car_categories: [],
  power_types: [],
  risk_levels: [],
  purchase_channels: [],
  config_levels: [],
  data_years: []
})

const query = ref({
  car_category: '',
  power_type: '',
  churn_risk_level: '',
  purchase_channel: '',
  config_level: '',
  data_year: '',
  car_model: '',
  page: 1,
  page_size: 10
})

/* 加载列表数据 */
const loadData = async () => {
  loading.value = true
  try {
    const params = {}
    Object.keys(query.value).forEach(k => {
      if (query.value[k] !== '' && query.value[k] !== null && query.value[k] !== undefined) {
        params[k] = query.value[k]
      }
    })
    const res = await request.get('/api/data/list', { params })
    const d = res.data || res
    tableData.value = d.list || []
    total.value = d.total || 0
    /* 首次请求时同步筛选项 */
    if (d.filters) {
      filters.value = d.filters
    }
  } catch {
    /* 错误已在拦截器中处理 */
  } finally {
    loading.value = false
  }
}

const search = () => {
  query.value.page = 1
  loadData()
}

const resetQuery = () => {
  query.value = {
    car_category: '', power_type: '', churn_risk_level: '',
    purchase_channel: '', config_level: '', data_year: '',
    car_model: '', page: 1, page_size: 10
  }
  loadData()
}

onMounted(() => loadData())
</script>
