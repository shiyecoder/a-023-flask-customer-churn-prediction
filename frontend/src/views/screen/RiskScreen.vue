<template>
  <div class="screen-container">
    <div class="screen-header">
      <h1>流失风险大屏</h1>
      <span class="screen-time">{{ currentTime }}</span>
    </div>
    <div class="screen-body">
      <div class="screen-row">
        <div class="screen-card">
          <div class="card-title">风险总览</div>
          <div class="stat-grid">
            <div class="stat-item" v-for="item in stats" :key="item.label">
              <div class="stat-num" :style="{ color: item.color }">{{ item.value }}</div>
              <div class="stat-desc">{{ item.label }}</div>
            </div>
          </div>
        </div>
        <div class="screen-card">
          <div class="card-title">风险等级分布</div>
          <div ref="riskPieRef" class="chart-area"></div>
        </div>
        <div class="screen-card">
          <div class="card-title">各类别风险分布</div>
          <div ref="categoryBarRef" class="chart-area"></div>
        </div>
      </div>
      <div class="screen-row">
        <div class="screen-card wide">
          <div class="card-title">年度风险趋势</div>
          <div ref="trendRef" class="chart-area"></div>
        </div>
        <div class="screen-card">
          <div class="card-title">风险因素TOP5</div>
          <div ref="factorRef" class="chart-area"></div>
        </div>
      </div>
      <div class="screen-row">
        <div class="screen-card">
          <div class="card-title">满意度与风险关联</div>
          <div ref="satRef" class="chart-area"></div>
        </div>
        <div class="screen-card">
          <div class="card-title">投诉类型分布</div>
          <div ref="complaintRef" class="chart-area"></div>
        </div>
        <div class="screen-card">
          <div class="card-title">积分使用状态</div>
          <div ref="pointsRef" class="chart-area"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import request from '@/utils/request'

const darkAxis = { axisLine: { lineStyle: { color: '#304a6e' } }, axisLabel: { color: '#8fb0d4' }, splitLine: { lineStyle: { color: '#1a3050' } } }

const currentTime = ref('')
const stats = reactive([
  { label: '监控客户', value: '--', color: '#00d4ff' },
  { label: '高风险', value: '--', color: '#ff6b6b' },
  { label: '中风险', value: '--', color: '#ffd93d' },
  { label: '低风险', value: '--', color: '#00e5a0' }
])

const riskPieRef = ref(null)
const categoryBarRef = ref(null)
const trendRef = ref(null)
const factorRef = ref(null)
const satRef = ref(null)
const complaintRef = ref(null)
const pointsRef = ref(null)

let charts = []
let timer = null

const ic = (el) => { const c = echarts.init(el); charts.push(c); return c }

const updateTime = () => {
  const d = new Date()
  const pad = n => String(n).padStart(2, '0')
  currentTime.value = `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

const loadData = async () => {
  try {
    const res = await request.get('/api/screen/risk')
    const d = res.data || res
    if (d.total !== undefined) stats[0].value = d.total.toLocaleString()
    if (d.high_risk !== undefined) stats[1].value = d.high_risk.toLocaleString()
    if (d.medium_risk !== undefined) stats[2].value = d.medium_risk.toLocaleString()
    if (d.low_risk !== undefined) stats[3].value = d.low_risk.toLocaleString()
    await nextTick()
    renderCharts(d)
  } catch {
    await nextTick()
    renderCharts({})
  }
}

const renderCharts = (d) => {
  /* 风险饼图 */
  const c1 = ic(riskPieRef.value)
  c1.setOption({
    tooltip: { trigger: 'item' }, color: ['#ff6b6b', '#ffd93d', '#00e5a0'],
    legend: { bottom: 5, textStyle: { color: '#8fb0d4', fontSize: 11 } },
    series: [{ type: 'pie', radius: ['35%', '60%'], center: ['50%', '42%'], label: { show: false },
      data: d.risk_distribution || [{ name: '高风险', value: 15 }, { name: '中风险', value: 45 }, { name: '低风险', value: 40 }]
    }]
  })
  /* 类别风险 */
  const c2 = ic(categoryBarRef.value)
  const cr = d.category_risk || { categories: ['SUV', '轿车', 'MPV'], series: [{ name: '高风险', data: [30, 25, 10] }, { name: '中风险', data: [50, 40, 20] }, { name: '低风险', data: [120, 100, 50] }] }
  c2.setOption({
    tooltip: { trigger: 'axis' }, color: ['#ff6b6b', '#ffd93d', '#00e5a0'],
    legend: { data: (cr.series || []).map(s => s.name), bottom: 0, textStyle: { color: '#8fb0d4', fontSize: 11 } },
    grid: { left: 40, right: 12, top: 12, bottom: 40 },
    xAxis: { type: 'category', data: cr.categories || [], ...darkAxis },
    yAxis: { type: 'value', ...darkAxis },
    series: (cr.series || []).map(s => ({ name: s.name, type: 'bar', stack: 'total', data: s.data }))
  })
  /* 趋势 */
  const c3 = ic(trendRef.value)
  const yt = d.yearly_trend || { years: ['2023', '2024', '2025'], series: [{ name: '高风险', data: [10, 12, 15] }, { name: '中风险', data: [40, 45, 50] }, { name: '低风险', data: [50, 43, 35] }] }
  c3.setOption({
    tooltip: { trigger: 'axis' }, color: ['#ff6b6b', '#ffd93d', '#00e5a0'],
    legend: { data: (yt.series || []).map(s => s.name), bottom: 0, textStyle: { color: '#8fb0d4', fontSize: 11 } },
    grid: { left: 40, right: 12, top: 12, bottom: 40 },
    xAxis: { type: 'category', data: yt.years || yt.categories || [], ...darkAxis },
    yAxis: { type: 'value', ...darkAxis },
    series: (yt.series || []).map(s => ({ name: s.name, type: 'line', data: s.data, smooth: true, areaStyle: { opacity: 0.15 } }))
  })
  /* 风险因素 */
  const c4 = ic(factorRef.value)
  const factors = d.factors || [{ name: '满意度低', value: 85 }, { name: '投诉多', value: 72 }, { name: '到店少', value: 60 }, { name: '消费低', value: 55 }, { name: '积分未用', value: 40 }]
  const sorted = [...factors].sort((a, b) => a.value - b.value)
  c4.setOption({
    tooltip: { trigger: 'axis' }, color: ['#ff6b6b'],
    grid: { left: 70, right: 12, top: 12, bottom: 20 },
    xAxis: { type: 'value', ...darkAxis },
    yAxis: { type: 'category', data: sorted.map(i => i.name), ...darkAxis },
    series: [{ type: 'bar', data: sorted.map(i => i.value), barWidth: '50%', itemStyle: { borderRadius: [0, 4, 4, 0] } }]
  })
  /* 满意度与风险 */
  const c5 = ic(satRef.value)
  const sat = d.satisfaction_risk || { categories: ['1-3分', '4-6分', '7-8分', '9-10分'], series: [{ name: '高风险', data: [50, 30, 10, 5] }, { name: '中风险', data: [30, 40, 35, 20] }, { name: '低风险', data: [20, 30, 55, 75] }] }
  c5.setOption({
    tooltip: { trigger: 'axis' }, color: ['#ff6b6b', '#ffd93d', '#00e5a0'],
    legend: { data: (sat.series || []).map(s => s.name), bottom: 0, textStyle: { color: '#8fb0d4', fontSize: 11 } },
    grid: { left: 40, right: 12, top: 12, bottom: 40 },
    xAxis: { type: 'category', data: sat.categories || [], ...darkAxis },
    yAxis: { type: 'value', ...darkAxis },
    series: (sat.series || []).map(s => ({ name: s.name, type: 'bar', stack: 'total', data: s.data, itemStyle: { borderRadius: [3, 3, 0, 0] } }))
  })
  /* 投诉 */
  const c6 = ic(complaintRef.value)
  c6.setOption({
    tooltip: { trigger: 'item' }, color: ['#00e5a0', '#ffd93d', '#ff6b6b', '#58d9f9', '#4992ff'],
    legend: { bottom: 5, textStyle: { color: '#8fb0d4', fontSize: 11 } },
    series: [{ type: 'pie', radius: ['35%', '58%'], center: ['50%', '42%'], label: { show: false },
      data: d.complaint_types || [{ name: '无', value: 70 }, { name: '产品质量', value: 15 }, { name: '服务态度', value: 10 }, { name: '其他', value: 5 }]
    }]
  })
  /* 积分使用 */
  const c7 = ic(pointsRef.value)
  c7.setOption({
    tooltip: { trigger: 'item' }, color: ['#00d4ff', '#ffd93d', '#00e5a0'],
    legend: { bottom: 5, textStyle: { color: '#8fb0d4', fontSize: 11 } },
    series: [{ type: 'pie', radius: ['35%', '58%'], center: ['50%', '42%'], label: { show: false },
      data: d.points_usage || [{ name: '低频', value: 50 }, { name: '中频', value: 30 }, { name: '高频', value: 20 }]
    }]
  })
}

const handleResize = () => charts.forEach(c => c.resize())

onMounted(() => {
  updateTime()
  timer = setInterval(updateTime, 1000)
  loadData()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  clearInterval(timer)
  window.removeEventListener('resize', handleResize)
  charts.forEach(c => c.dispose())
  charts = []
})
</script>

<style scoped>
.screen-container {
  width: 100vw; height: 100vh; background: #0a1929;
  display: flex; flex-direction: column; overflow: hidden; padding: 12px;
}
.screen-header {
  display: flex; justify-content: space-between; align-items: center;
  padding: 8px 20px; background: linear-gradient(90deg, rgba(255,107,107,0.1), transparent);
  border-bottom: 1px solid #1a3050;
}
.screen-header h1 { color: #ff6b6b; font-size: 22px; letter-spacing: 4px; }
.screen-time { color: #8fb0d4; font-size: 14px; }
.screen-body { flex: 1; display: flex; flex-direction: column; gap: 10px; padding-top: 10px; overflow: hidden; }
.screen-row { flex: 1; display: flex; gap: 10px; min-height: 0; }
.screen-card {
  flex: 1; background: rgba(13,36,63,0.8); border: 1px solid #1a3050;
  border-radius: 6px; padding: 10px; display: flex; flex-direction: column;
}
.screen-card.wide { flex: 2; }
.card-title { color: #00d4ff; font-size: 13px; font-weight: 600; margin-bottom: 6px; }
.chart-area { flex: 1; min-height: 0; }
.stat-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; flex: 1; align-content: center; }
.stat-item { text-align: center; }
.stat-num { font-size: 26px; font-weight: 700; }
.stat-desc { font-size: 12px; color: #8fb0d4; margin-top: 4px; }
</style>
