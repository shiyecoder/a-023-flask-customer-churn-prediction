<template>
  <div class="page-card">
    <h3 style="margin-bottom: 16px; color: #1B3A5C">客户分布分析</h3>
    <div v-loading="loading">
      <!-- 第一行：car_category 饼图 + power_type 饼图 -->
      <div style="display: flex; gap: 16px; flex-wrap: wrap;">
        <div class="chart-box">
          <div class="chart-title">车辆类别分布</div>
          <div ref="categoryRef" style="width: 100%; height: 360px"></div>
        </div>
        <div class="chart-box">
          <div class="chart-title">动力类型分布</div>
          <div ref="powerRef" style="width: 100%; height: 360px"></div>
        </div>
      </div>
      <!-- 第二行：purchase_channel 柱状图 + config_level 柱状图 + car_age 柱状图 -->
      <div style="display: flex; gap: 16px; flex-wrap: wrap; margin-top: 16px;">
        <div class="chart-box">
          <div class="chart-title">购车渠道分布</div>
          <div ref="channelRef" style="width: 100%; height: 360px"></div>
        </div>
        <div class="chart-box">
          <div class="chart-title">配置等级分布</div>
          <div ref="configRef" style="width: 100%; height: 360px"></div>
        </div>
        <div class="chart-box">
          <div class="chart-title">车龄分布</div>
          <div ref="ageRef" style="width: 100%; height: 360px"></div>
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
const categoryRef = ref(null)
const powerRef = ref(null)
const channelRef = ref(null)
const configRef = ref(null)
const ageRef = ref(null)
let charts = []

/* 饼图工具函数 */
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

/* 柱状图工具函数 */
const renderBar = (el, data) => {
  const c = echarts.init(el)
  c.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 50, right: 20, top: 20, bottom: 60, containLabel: true },
    xAxis: { type: 'category', data: data.map(i => i.name), axisLabel: { interval: 0, rotate: data.length > 6 ? 30 : 0 } },
    yAxis: { type: 'value' },
    series: [{
      type: 'bar', data: data.map(i => i.value),
      barWidth: '50%',
      itemStyle: { borderRadius: [4, 4, 0, 0], color: '#2B8E9E' }
    }]
  }, true)
  charts.push(c)
}

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('/api/analysis/distribution')
    const d = res.data || res

    await nextTick()
    /* 车辆类别 - 饼图 */
    if (d.car_category) renderPie(categoryRef.value, d.car_category)
    /* 动力类型 - 饼图 */
    if (d.power_type) renderPie(powerRef.value, d.power_type)
    /* 购车渠道 - 柱状图 */
    if (d.purchase_channel) renderBar(channelRef.value, d.purchase_channel)
    /* 配置等级 - 柱状图 */
    if (d.config_level) renderBar(configRef.value, d.config_level)
    /* 车龄 - 柱状图 */
    if (d.car_age) renderBar(ageRef.value, d.car_age)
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
  min-width: 320px;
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
