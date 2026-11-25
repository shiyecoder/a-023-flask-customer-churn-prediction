<template>
  <div class="page-card">
    <h3 style="margin-bottom: 16px; color: #1B3A5C">满意度分析</h3>
    <div v-loading="loading">
      <!-- 第一行：满意度分布柱状图 + 投诉类型饼图 -->
      <div style="display: flex; gap: 16px; flex-wrap: wrap;">
        <div class="chart-box">
          <div class="chart-title">满意度评分分布</div>
          <div ref="satDistRef" style="width: 100%; height: 380px"></div>
        </div>
        <div class="chart-box">
          <div class="chart-title">投诉类型分布</div>
          <div ref="complaintRef" style="width: 100%; height: 380px"></div>
        </div>
      </div>
      <!-- 第二行：满意度 vs 风险 分组柱状图 + 投诉 vs 风险 分组柱状图 -->
      <div style="display: flex; gap: 16px; flex-wrap: wrap; margin-top: 16px;">
        <div class="chart-box">
          <div class="chart-title">满意度 vs 风险等级</div>
          <div ref="satRiskRef" style="width: 100%; height: 380px"></div>
        </div>
        <div class="chart-box">
          <div class="chart-title">投诉 vs 风险等级</div>
          <div ref="compRiskRef" style="width: 100%; height: 380px"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import request from '@/utils/request'

const palette = ['#1B3A5C', '#2B8E9E', '#4BA3B7', '#7FC8C4', '#A0D2DB', '#34495e', '#5D8DAB']
const riskColors = { '高风险': '#c0392b', '中风险': '#e6a23c', '低风险': '#27ae60' }
const loading = ref(false)
const satDistRef = ref(null)
const complaintRef = ref(null)
const satRiskRef = ref(null)
const compRiskRef = ref(null)
let charts = []

/* 分组柱状图（categories + series） */
const renderGroupBar = (el, groupData) => {
  const c = echarts.init(el)
  const categories = groupData.categories || []
  const series = (groupData.series || []).map(s => ({
    name: s.name,
    type: 'bar',
    data: s.data,
    itemStyle: { borderRadius: [3, 3, 0, 0], color: riskColors[s.name] || undefined }
  }))
  c.setOption({
    tooltip: { trigger: 'axis' },
    legend: { bottom: 0 },
    color: Object.values(riskColors),
    grid: { left: 50, right: 20, top: 20, bottom: 50 },
    xAxis: { type: 'category', data: categories },
    yAxis: { type: 'value' },
    series
  }, true)
  charts.push(c)
}

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('/api/analysis/satisfaction')
    const d = res.data || res

    await nextTick()
    /* 满意度分布 */
    if (d.satisfaction_distribution) {
      const c1 = echarts.init(satDistRef.value)
      const items = d.satisfaction_distribution
      c1.setOption({
        tooltip: { trigger: 'axis' },
        grid: { left: 50, right: 20, top: 20, bottom: 40 },
        xAxis: { type: 'category', data: items.map(i => i.name) },
        yAxis: { type: 'value' },
        series: [{
          type: 'bar', data: items.map(i => i.value),
          barWidth: '50%',
          itemStyle: { borderRadius: [4, 4, 0, 0], color: '#2B8E9E' }
        }]
      }, true)
      charts.push(c1)
    }
    /* 投诉类型饼图 */
    if (d.complaint_types) {
      const c2 = echarts.init(complaintRef.value)
      c2.setOption({
        tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
        color: palette,
        legend: { bottom: 10 },
        series: [{
          type: 'pie', radius: ['30%', '60%'], center: ['50%', '42%'],
          data: d.complaint_types.map(i => ({ name: i.name, value: i.value })),
          label: { formatter: '{b}\n{d}%' }
        }]
      }, true)
      charts.push(c2)
    }
    /* 满意度 vs 风险 */
    if (d.satisfaction_vs_risk) renderGroupBar(satRiskRef.value, d.satisfaction_vs_risk)
    /* 投诉 vs 风险 */
    if (d.complaint_vs_risk) renderGroupBar(compRiskRef.value, d.complaint_vs_risk)
  } catch {
    /* 错误已在拦截器中处理 */
  } finally {
    loading.value = false
  }
}

const handleResize = () => charts.forEach(c => c.resize())

onMounted(() => {
  loadData()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  charts.forEach(c => c.dispose())
  charts = []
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
