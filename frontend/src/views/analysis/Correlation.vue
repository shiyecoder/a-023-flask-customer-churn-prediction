<template>
  <div class="page-card">
    <h3 style="margin-bottom: 16px; color: #1B3A5C">相关性分析</h3>
    <div v-loading="loading">
      <div ref="heatmapRef" style="width: 100%; height: 560px"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import request from '@/utils/request'

const loading = ref(false)
const heatmapRef = ref(null)
let chart = null

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('/api/analysis/correlation')
    const d = res.data || res
    const features = d.features || []
    const heatmap = d.heatmap || []

    await nextTick()
    if (!chart) chart = echarts.init(heatmapRef.value)

    if (features.length && heatmap.length) {
      /* heatmap 格式已经是 [[x, y, val], ...] */
      const heatData = heatmap.map(item => [item[0], item[1], Number(item[2].toFixed(2))])
      const vals = heatData.map(i => i[2])
      const minVal = Math.min(...vals)
      const maxVal = Math.max(...vals)

      chart.setOption({
        tooltip: {
          formatter: (p) => `${features[p.value[1]]} & ${features[p.value[0]]}: ${p.value[2]}`
        },
        grid: { left: 120, right: 80, top: 20, bottom: 80 },
        xAxis: { type: 'category', data: features, axisLabel: { rotate: 45, fontSize: 11 } },
        yAxis: { type: 'category', data: features, axisLabel: { fontSize: 11 } },
        visualMap: {
          min: minVal, max: maxVal, calculable: true,
          orient: 'vertical', right: 0, top: 'center',
          inRange: { color: ['#1B3A5C', '#f5f5f5', '#2B8E9E'] }
        },
        series: [{ type: 'heatmap', data: heatData, label: { show: true, fontSize: 9 } }]
      }, true)
    } else {
      chart.setOption({
        title: { text: '暂无数据', left: 'center', top: 'center', textStyle: { color: '#909399' } }
      }, true)
    }
  } catch {
    /* 错误已在拦截器中处理 */
  } finally {
    loading.value = false
  }
}

const handleResize = () => chart?.resize()

onMounted(() => {
  loadData()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  chart?.dispose()
})
</script>
