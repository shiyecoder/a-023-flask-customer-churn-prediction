<template>
  <div class="screen-container">
    <!-- 顶部标题栏 -->
    <div class="screen-header">
      <h1>客户数据大屏</h1>
      <span class="screen-time">{{ currentTime }}</span>
    </div>
    <!-- 图表区域 -->
    <div class="screen-body">
      <div class="screen-row">
        <div class="screen-card">
          <div class="card-title">客户总览</div>
          <div class="stat-grid">
            <div class="stat-item" v-for="item in stats" :key="item.label">
              <div class="stat-num">{{ item.value }}</div>
              <div class="stat-desc">{{ item.label }}</div>
            </div>
          </div>
        </div>
        <div class="screen-card">
          <div class="card-title">车辆类别分布</div>
          <div ref="categoryRef" class="chart-area"></div>
        </div>
        <div class="screen-card">
          <div class="card-title">动力类型分布</div>
          <div ref="powerRef" class="chart-area"></div>
        </div>
      </div>
      <div class="screen-row">
        <div class="screen-card">
          <div class="card-title">购车渠道分布</div>
          <div ref="channelRef" class="chart-area"></div>
        </div>
        <div class="screen-card wide">
          <div class="card-title">风险等级分布</div>
          <div ref="riskRef" class="chart-area"></div>
        </div>
      </div>
      <div class="screen-row">
        <div class="screen-card">
          <div class="card-title">车龄分布</div>
          <div ref="ageRef" class="chart-area"></div>
        </div>
        <div class="screen-card">
          <div class="card-title">满意度评分分布</div>
          <div ref="satRef" class="chart-area"></div>
        </div>
        <div class="screen-card">
          <div class="card-title">消费金额分布</div>
          <div ref="spendRef" class="chart-area"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import request from '@/utils/request'

const palette = ['#00d4ff', '#00e5a0', '#4992ff', '#7cffb2', '#58d9f9', '#05c091', '#2B8E9E', '#7FC8C4']
const darkAxis = { axisLine: { lineStyle: { color: '#304a6e' } }, axisLabel: { color: '#8fb0d4' }, splitLine: { lineStyle: { color: '#1a3050' } } }

const currentTime = ref('')
const stats = reactive([
  { label: '客户总数', value: '--' },
  { label: '高风险', value: '--' },
  { label: '中风险', value: '--' },
  { label: '低风险', value: '--' }
])

const categoryRef = ref(null)
const powerRef = ref(null)
const channelRef = ref(null)
const riskRef = ref(null)
const ageRef = ref(null)
const satRef = ref(null)
const spendRef = ref(null)

let charts = []
let timer = null

const makePie = (el, data) => {
  const c = echarts.init(el)
  c.setOption({
    tooltip: { trigger: 'item' }, color: palette,
    legend: { bottom: 5, textStyle: { color: '#8fb0d4', fontSize: 11 } },
    series: [{ type: 'pie', radius: ['35%', '60%'], center: ['50%', '42%'], label: { show: false }, data }]
  })
  charts.push(c)
}

const makeBar = (el, xData, yData, color) => {
  const c = echarts.init(el)
  c.setOption({
    tooltip: { trigger: 'axis' }, color: [color || '#00d4ff'],
    grid: { left: 40, right: 12, top: 12, bottom: 28 },
    xAxis: { type: 'category', data: xData, ...darkAxis },
    yAxis: { type: 'value', ...darkAxis },
    series: [{ type: 'bar', data: yData, barWidth: '50%', itemStyle: { borderRadius: [3, 3, 0, 0] } }]
  })
  charts.push(c)
}

const updateTime = () => {
  const d = new Date()
  const pad = n => String(n).padStart(2, '0')
  currentTime.value = `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

const loadData = async () => {
  try {
    const res = await request.get('/api/screen/customer')
    const d = res.data || res
    if (d.total !== undefined) stats[0].value = d.total.toLocaleString()
    if (d.high_risk !== undefined) stats[1].value = d.high_risk.toLocaleString()
    if (d.medium_risk !== undefined) stats[2].value = d.medium_risk.toLocaleString()
    if (d.low_risk !== undefined) stats[3].value = d.low_risk.toLocaleString()

    await nextTick()
    if (d.car_category) makePie(categoryRef.value, d.car_category)
    if (d.power_type) makePie(powerRef.value, d.power_type)
    if (d.purchase_channel) makeBar(channelRef.value, d.purchase_channel.map(i => i.name), d.purchase_channel.map(i => i.value), '#00d4ff')
    if (d.risk_distribution) {
      const c = echarts.init(riskRef.value)
      c.setOption({
        tooltip: { trigger: 'item' }, color: ['#ff6b6b', '#ffd93d', '#00e5a0'],
        legend: { bottom: 5, textStyle: { color: '#8fb0d4', fontSize: 11 } },
        series: [{ type: 'pie', radius: ['35%', '60%'], center: ['50%', '42%'], label: { show: false }, data: d.risk_distribution }]
      })
      charts.push(c)
    }
    if (d.car_age) makeBar(ageRef.value, d.car_age.map(i => i.name), d.car_age.map(i => i.value), '#00e5a0')
    if (d.satisfaction) makeBar(satRef.value, d.satisfaction.map(i => i.name), d.satisfaction.map(i => i.value), '#58d9f9')
    if (d.spend) makeBar(spendRef.value, d.spend.map(i => i.name), d.spend.map(i => i.value), '#4992ff')
  } catch {
    /* 后端暂不可用，展示空图表 */
  }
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
  padding: 8px 20px; background: linear-gradient(90deg, rgba(0,212,255,0.1), transparent);
  border-bottom: 1px solid #1a3050;
}
.screen-header h1 { color: #00d4ff; font-size: 22px; letter-spacing: 4px; }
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
.stat-num { font-size: 26px; font-weight: 700; color: #00d4ff; }
.stat-desc { font-size: 12px; color: #8fb0d4; margin-top: 4px; }
</style>
