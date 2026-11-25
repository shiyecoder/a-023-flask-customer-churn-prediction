<template>
  <div class="page-card">
    <h3 style="margin-bottom: 16px; color: #1B3A5C">模型对比</h3>
    <el-button type="primary" :loading="loading" @click="loadData" style="margin-bottom: 16px">
      <el-icon><Refresh /></el-icon>刷新对比数据
    </el-button>
    <div v-loading="loading">
      <!-- 指标对比表格 -->
      <el-table :data="compareData" border stripe>
        <el-table-column prop="id" label="ID" />
        <el-table-column prop="model_name" label="模型名称" />
        <el-table-column label="准确率">
          <template #default="{ row }">{{ safeFixed(row.accuracy) }}</template>
        </el-table-column>
        <el-table-column label="精确率">
          <template #default="{ row }">{{ safeFixed(row.precision) }}</template>
        </el-table-column>
        <el-table-column label="召回率">
          <template #default="{ row }">{{ safeFixed(row.recall) }}</template>
        </el-table-column>
        <el-table-column label="F1分数">
          <template #default="{ row }">{{ safeFixed(row.f1_score) }}</template>
        </el-table-column>
        <el-table-column label="AUC">
          <template #default="{ row }">{{ safeFixed(row.auc_score) }}</template>
        </el-table-column>
        <el-table-column prop="created_at" label="训练时间">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
      </el-table>
      <!-- 对比图表 -->
      <div style="display: flex; gap: 16px; margin-top: 20px; flex-wrap: wrap;">
        <div class="chart-box">
          <div class="chart-title">模型指标柱状图</div>
          <div ref="barRef" style="width: 100%; height: 400px"></div>
        </div>
        <div class="chart-box">
          <div class="chart-title">模型雷达图</div>
          <div ref="radarRef" style="width: 100%; height: 400px"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import request from '@/utils/request'
import { formatTime } from '@/utils/time'

const palette = ['#1B3A5C', '#2B8E9E', '#4BA3B7', '#7FC8C4', '#34495e', '#5D8DAB', '#A0D2DB']
const loading = ref(false)
const compareData = ref([])
const barRef = ref(null)
const radarRef = ref(null)
let barChart = null, radarChart = null

const safeFixed = (val, digits = 4) => {
  if (val === null || val === undefined) return '--'
  const n = Number(val)
  return isNaN(n) ? '--' : n.toFixed(digits)
}

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('/api/model/compare')
    const d = res.data || res
    compareData.value = d.list || d.items || d.models || (Array.isArray(d) ? d : [])

    await nextTick()
    if (!barChart) barChart = echarts.init(barRef.value)
    if (!radarChart) radarChart = echarts.init(radarRef.value)

    const models = compareData.value
    const names = models.map(m => m.model_name || `模型#${m.id}`)
    const metricKeys = ['accuracy', 'precision', 'recall', 'f1_score', 'auc_score']
    const metricLabels = ['准确率', '精确率', '召回率', 'F1分数', 'AUC']

    /* 分组柱状图 */
    barChart.setOption({
      tooltip: { trigger: 'axis' },
      legend: { data: metricLabels, bottom: 0 },
      color: palette,
      grid: { left: 50, right: 20, top: 20, bottom: 50 },
      xAxis: { type: 'category', data: names },
      yAxis: { type: 'value', max: 1 },
      series: metricKeys.map((key, idx) => ({
        name: metricLabels[idx],
        type: 'bar',
        data: models.map(m => Number(m[key]) || 0),
        barWidth: '12%',
        itemStyle: { borderRadius: [3, 3, 0, 0] }
      }))
    }, true)

    /* 雷达图 */
    radarChart.setOption({
      tooltip: {},
      legend: { data: names, bottom: 0 },
      color: palette,
      radar: {
        indicator: metricLabels.map(name => ({ name, max: 1 })),
        radius: '55%'
      },
      series: [{
        type: 'radar',
        data: models.map((m, i) => ({
          name: names[i],
          value: metricKeys.map(k => Number(m[k]) || 0)
        })),
        areaStyle: { opacity: 0.1 }
      }]
    }, true)
  } catch { /* 错误已在拦截器中处理 */ } finally {
    loading.value = false
  }
}

const handleResize = () => { barChart?.resize(); radarChart?.resize() }

onMounted(() => {
  loadData()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  barChart?.dispose()
  radarChart?.dispose()
})
</script>

<style scoped>
.chart-box {
  flex: 1;
  min-width: 400px;
  background: #fff;
  border-radius: 6px;
  padding: 12px;
  border: 1px solid #ebeef5;
}
.chart-title {
  font-size: 14px;
  font-weight: 600;
  color: #1B3A5C;
  margin-bottom: 8px;
}
</style>
