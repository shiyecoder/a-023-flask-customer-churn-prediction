<template>
  <div class="page-card">
    <h3 style="margin-bottom: 16px; color: #1B3A5C">风险概览</h3>
    <div v-loading="loading">
      <!-- 图表行 -->
      <div style="display: flex; gap: 16px; flex-wrap: wrap;">
        <div class="chart-box">
          <div class="chart-title">风险等级分布</div>
          <div ref="pieRef" style="width: 100%; height: 380px"></div>
        </div>
        <div class="chart-box">
          <div class="chart-title">各车辆类别风险分布</div>
          <div ref="barRef" style="width: 100%; height: 380px"></div>
        </div>
      </div>
      <div class="chart-box" style="margin-top: 16px;">
        <div class="chart-title">年度风险趋势</div>
        <div ref="trendRef" style="width: 100%; height: 320px"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import request from '@/utils/request'

const riskColors = ['#c0392b', '#e6a23c', '#27ae60']
const loading = ref(false)
const pieRef = ref(null)
const barRef = ref(null)
const trendRef = ref(null)
let charts = []

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('/api/risk/overview')
    const d = res.data || res

    await nextTick()

    /* 风险分布饼图 - risk_pie: [{name, value}] */
    const pieData = d.risk_pie || d.risk_distribution
    if (pieData) {
      const c1 = echarts.init(pieRef.value)
      c1.setOption({
        tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
        color: riskColors,
        legend: { bottom: 10 },
        series: [{
          type: 'pie', radius: ['30%', '60%'], center: ['50%', '42%'],
          data: pieData,
          label: { formatter: '{b}\n{d}%' }
        }]
      }, true)
      charts.push(c1)
    }

    /* 各类别风险堆叠柱状图 - category_risk: {categories, series} */
    if (d.category_risk) {
      const c2 = echarts.init(barRef.value)
      const cr = d.category_risk
      c2.setOption({
        tooltip: { trigger: 'axis' },
        color: riskColors,
        legend: { data: (cr.series || []).map(s => s.name), bottom: 0 },
        grid: { left: 50, right: 20, top: 20, bottom: 50 },
        xAxis: { type: 'category', data: cr.categories || [] },
        yAxis: { type: 'value' },
        series: (cr.series || []).map(s => ({
          name: s.name, type: 'bar', stack: 'total', data: s.data,
          itemStyle: { color: riskColors[['高风险', '中风险', '低风险'].indexOf(s.name)] || undefined }
        }))
      }, true)
      charts.push(c2)
    }

    /* 年度趋势折线图 - yearly_trend: {years/categories, series} */
    if (d.yearly_trend) {
      const c3 = echarts.init(trendRef.value)
      const yt = d.yearly_trend
      c3.setOption({
        tooltip: { trigger: 'axis' },
        color: riskColors,
        legend: { data: (yt.series || []).map(s => s.name), bottom: 0 },
        grid: { left: 50, right: 20, top: 20, bottom: 50 },
        xAxis: { type: 'category', data: yt.years || yt.categories || [] },
        yAxis: { type: 'value' },
        series: (yt.series || []).map(s => ({
          name: s.name, type: 'line', data: s.data, smooth: true,
          areaStyle: { opacity: 0.1 }
        }))
      }, true)
      charts.push(c3)
    }
  } catch { /* 错误已在拦截器中处理 */ } finally {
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
  min-width: 350px;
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
