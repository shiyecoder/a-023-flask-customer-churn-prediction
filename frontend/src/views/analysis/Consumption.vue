<template>
  <div class="page-card">
    <h3 style="margin-bottom: 16px; color: #1B3A5C">消费行为分析</h3>
    <div v-loading="loading">
      <!-- 第一行：消费金额直方图 + 消费间隔直方图 -->
      <div style="display: flex; gap: 16px; flex-wrap: wrap;">
        <div class="chart-box">
          <div class="chart-title">年均消费金额分布</div>
          <div ref="spendRef" style="width: 100%; height: 380px"></div>
        </div>
        <div class="chart-box">
          <div class="chart-title">距上次消费天数分布</div>
          <div ref="daysRef" style="width: 100%; height: 380px"></div>
        </div>
      </div>
      <!-- 第二行：到店频次 + 增值服务 -->
      <div style="display: flex; gap: 16px; flex-wrap: wrap; margin-top: 16px;">
        <div class="chart-box">
          <div class="chart-title">到店频次分布</div>
          <div ref="visitRef" style="width: 100%; height: 380px"></div>
        </div>
        <div class="chart-box">
          <div class="chart-title">增值服务购买情况</div>
          <div ref="serviceRef" style="width: 100%; height: 380px"></div>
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
const loading = ref(false)
const spendRef = ref(null)
const daysRef = ref(null)
const visitRef = ref(null)
const serviceRef = ref(null)
let charts = []

/* 柱状图 */
const renderBar = (el, data, color) => {
  const c = echarts.init(el)
  c.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 50, right: 20, top: 20, bottom: 60, containLabel: true },
    xAxis: { type: 'category', data: data.map(i => i.name), axisLabel: { interval: 0, rotate: data.length > 8 ? 30 : 0 } },
    yAxis: { type: 'value' },
    series: [{
      type: 'bar', data: data.map(i => i.value),
      barWidth: '50%',
      itemStyle: { borderRadius: [4, 4, 0, 0], color: color || '#2B8E9E' }
    }]
  }, true)
  charts.push(c)
}

/* 饼图 */
const renderPie = (el, data) => {
  const c = echarts.init(el)
  c.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    color: palette,
    legend: { bottom: 10 },
    series: [{
      type: 'pie', radius: ['30%', '60%'], center: ['50%', '42%'],
      data: data.map(i => ({ name: i.name, value: i.value })),
      label: { formatter: '{b}\n{d}%' }
    }]
  }, true)
  charts.push(c)
}

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('/api/analysis/consumption')
    const d = res.data || res

    await nextTick()
    if (d.spend_histogram) renderBar(spendRef.value, d.spend_histogram, '#1B3A5C')
    if (d.days_histogram) renderBar(daysRef.value, d.days_histogram, '#2B8E9E')
    if (d.visit_frequency) renderBar(visitRef.value, d.visit_frequency, '#4BA3B7')
    if (d.value_added_service) renderPie(serviceRef.value, d.value_added_service)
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
