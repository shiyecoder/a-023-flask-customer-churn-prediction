<template>
  <div class="page-card">
    <h3 style="margin-bottom: 20px; color: #1B3A5C">数据预处理</h3>
    <!-- 数据集选择 -->
    <el-form label-width="120px" style="max-width: 600px">
      <el-form-item label="选择数据集">
        <el-select v-model="selectedDataset" placeholder="请选择数据集" style="width: 180px">
          <el-option v-for="ds in datasets" :key="ds.id" :label="ds.filename || ds.name" :value="ds.id" />
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" :loading="loading" @click="startPreprocess">开始预处理</el-button>
      </el-form-item>
    </el-form>
    <!-- 预处理结果 -->
    <div v-if="result" style="margin-top: 20px">
      <el-alert title="预处理完成" type="success" show-icon :closable="false" />
      <el-descriptions title="预处理结果" :column="2" border style="margin-top: 16px">
        <el-descriptions-item label="数据总量">{{ result.total }}</el-descriptions-item>
      </el-descriptions>
      <!-- 风险分布统计 -->
      <h4 style="margin: 20px 0 12px; color: #1B3A5C">风险等级分布</h4>
      <div style="display: flex; gap: 16px; flex-wrap: wrap;">
        <div
          v-for="(count, level) in result.risk_stats"
          :key="level"
          class="risk-card"
          :style="{ borderColor: riskColor(level) }"
        >
          <div class="risk-card-value" :style="{ color: riskColor(level) }">{{ count }}</div>
          <div class="risk-card-label">{{ level }}</div>
        </div>
      </div>
      <!-- 饼图 -->
      <div ref="chartRef" style="width: 100%; height: 350px; margin-top: 20px"></div>
    </div>
    <!-- 数据集列表 -->
    <div style="margin-top: 30px">
      <h4 style="margin-bottom: 12px; color: #1B3A5C">已有数据集</h4>
      <el-table :data="datasets" v-loading="dsLoading" border stripe>
        <el-table-column prop="id" label="ID" />
        <el-table-column prop="filename" label="文件名" />
        <el-table-column prop="row_count" label="行数" />
        <el-table-column prop="column_count" label="列数" />
        <el-table-column prop="created_at" label="上传时间">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'
import request from '@/utils/request'
import { formatTime } from '@/utils/time'

const loading = ref(false)
const dsLoading = ref(false)
const datasets = ref([])
const selectedDataset = ref('')
const result = ref(null)
const chartRef = ref(null)
let chart = null

const riskColor = (level) => {
  if (level === '高风险') return '#c0392b'
  if (level === '中风险') return '#e6a23c'
  return '#27ae60'
}

/* 获取数据集列表 */
const loadDatasets = async () => {
  dsLoading.value = true
  try {
    const res = await request.get('/api/data/datasets')
    const d = res.data || res
    datasets.value = d.list || d.items || d || []
  } catch {
    /* 错误已在拦截器中处理 */
  } finally {
    dsLoading.value = false
  }
}

/* 开始预处理 */
const startPreprocess = async () => {
  if (!selectedDataset.value) {
    ElMessage.warning('请先选择数据集')
    return
  }
  loading.value = true
  result.value = null
  try {
    const res = await request.post('/api/data/preprocess', { dataset_id: selectedDataset.value })
    result.value = res.data || res
    ElMessage.success('预处理完成')
    /* 渲染风险分布饼图 */
    if (result.value.risk_stats) {
      await nextTick()
      if (!chart && chartRef.value) chart = echarts.init(chartRef.value)
      if (chart) {
        const pieData = Object.entries(result.value.risk_stats).map(([name, value]) => ({ name, value }))
        chart.setOption({
          title: { text: '风险等级占比', textStyle: { fontSize: 14, color: '#1B3A5C' } },
          tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
          color: ['#c0392b', '#e6a23c', '#27ae60'],
          legend: { bottom: 10 },
          series: [{
            type: 'pie', radius: ['30%', '60%'], center: ['50%', '45%'],
            data: pieData, label: { formatter: '{b}\n{d}%' }
          }]
        }, true)
      }
    }
  } catch {
    /* 错误已在拦截器中处理 */
  } finally {
    loading.value = false
  }
}

const handleResize = () => chart?.resize()

onMounted(() => {
  loadDatasets()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  chart?.dispose()
})
</script>

<style scoped>
.risk-card {
  background: #f0f5fa;
  border-radius: 8px;
  padding: 20px 32px;
  text-align: center;
  border-left: 4px solid #1B3A5C;
  min-width: 140px;
}
.risk-card-value {
  font-size: 28px;
  font-weight: 700;
}
.risk-card-label {
  font-size: 14px;
  color: #606266;
  margin-top: 6px;
}
</style>
