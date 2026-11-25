<template>
  <div class="screen-container">
    <div class="screen-header">
      <h1>经营分析大屏</h1>
      <span class="screen-time">{{ currentTime }}</span>
    </div>
    <div class="screen-body">
      <div class="screen-row">
        <div class="screen-card">
          <div class="card-title">经营指标</div>
          <div class="stat-grid">
            <div class="stat-item" v-for="item in stats" :key="item.label">
              <div class="stat-num">{{ item.value }}</div>
              <div class="stat-desc">{{ item.label }}</div>
            </div>
          </div>
        </div>
        <div class="screen-card wide">
          <div class="card-title">月度消费趋势</div>
          <div ref="revenueRef" class="chart-area"></div>
        </div>
      </div>
      <div class="screen-row">
        <div class="screen-card">
          <div class="card-title">增值服务分布</div>
          <div ref="serviceRef" class="chart-area"></div>
        </div>
        <div class="screen-card">
          <div class="card-title">配置等级分布</div>
          <div ref="configRef" class="chart-area"></div>
        </div>
        <div class="screen-card">
          <div class="card-title">营销活动参与情况</div>
          <div ref="marketingRef" class="chart-area"></div>
        </div>
      </div>
      <div class="screen-row">
        <div class="screen-card">
          <div class="card-title">保养维修分布</div>
          <div ref="repairRef" class="chart-area"></div>
        </div>
        <div class="screen-card">
          <div class="card-title">满意度趋势</div>
          <div ref="satRef" class="chart-area"></div>
        </div>
        <div class="screen-card">
          <div class="card-title">积分使用分布</div>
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

const palette = ['#00d4ff', '#00e5a0', '#4992ff', '#7cffb2', '#58d9f9', '#ffd93d', '#ff6b6b']
const darkAxis = { axisLine: { lineStyle: { color: '#304a6e' } }, axisLabel: { color: '#8fb0d4' }, splitLine: { lineStyle: { color: '#1a3050' } } }

const currentTime = ref('')
const stats = reactive([
  { label: '平均年消费', value: '--' },
  { label: '平均满意度', value: '--' },
  { label: '月均到店', value: '--' },
  { label: '增值服务率', value: '--' }
])

const revenueRef = ref(null)
const serviceRef = ref(null)
const configRef = ref(null)
const marketingRef = ref(null)
const repairRef = ref(null)
const satRef = ref(null)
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
    const res = await request.get('/api/screen/business')
    const d = res.data || res
    if (d.avg_spend) stats[0].value = d.avg_spend
    if (d.avg_satisfaction) stats[1].value = d.avg_satisfaction
    if (d.avg_visit) stats[2].value = d.avg_visit
    if (d.service_rate) stats[3].value = d.service_rate
    await nextTick()
    renderCharts(d)
  } catch {
    await nextTick()
    renderCharts({})
  }
}

const renderCharts = (d) => {
  /* 月度消费趋势 */
  const c1 = ic(revenueRef.value)
  const trend = d.spend_trend || [{ name: '1月', value: 5000 }, { name: '2月', value: 5200 }, { name: '3月', value: 4800 }, { name: '4月', value: 5500 }, { name: '5月', value: 6000 }, { name: '6月', value: 5800 }]
  c1.setOption({
    tooltip: { trigger: 'axis' }, color: ['#00d4ff'],
    grid: { left: 50, right: 12, top: 12, bottom: 28 },
    xAxis: { type: 'category', data: trend.map(i => String(i.name)), ...darkAxis },
    yAxis: { type: 'value', ...darkAxis },
    series: [{ type: 'line', data: trend.map(i => Number(i.value)), smooth: true, areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: 'rgba(0,212,255,0.4)' }, { offset: 1, color: 'rgba(0,212,255,0.02)' }]) } }]
  })
  /* 增值服务 */
  const c2 = ic(serviceRef.value)
  c2.setOption({
    tooltip: { trigger: 'item' }, color: palette,
    legend: { bottom: 5, textStyle: { color: '#8fb0d4', fontSize: 11 } },
    series: [{ type: 'pie', radius: ['35%', '58%'], center: ['50%', '42%'], label: { show: false },
      data: d.value_added_service || d.value_added || [{ name: '已购买', value: 35 }, { name: '未购买', value: 65 }]
    }]
  })
  /* 配置等级 */
  const c3 = ic(configRef.value)
  const cfg = d.spend_by_config || d.config_level || [{ name: '标准版', value: 40 }, { name: '豪华版', value: 35 }, { name: '性能版', value: 25 }]
  c3.setOption({
    tooltip: { trigger: 'axis' }, color: ['#00e5a0'],
    grid: { left: 70, right: 12, top: 12, bottom: 20 },
    xAxis: { type: 'value', ...darkAxis },
    yAxis: { type: 'category', data: cfg.map(i => i.name), ...darkAxis },
    series: [{ type: 'bar', data: cfg.map(i => Number(i.value)), barWidth: '50%', itemStyle: { borderRadius: [0, 4, 4, 0] } }]
  })
  /* 营销活动 */
  const c4 = ic(marketingRef.value)
  c4.setOption({
    tooltip: { trigger: 'item' }, color: ['#00e5a0', '#ff6b6b'],
    legend: { bottom: 5, textStyle: { color: '#8fb0d4', fontSize: 11 } },
    series: [{ type: 'pie', radius: ['35%', '58%'], center: ['50%', '42%'], label: { show: false },
      data: d.marketing_rate || d.marketing || [{ name: '已参加', value: 30 }, { name: '未参加', value: 70 }]
    }]
  })
  /* 保养维修 */
  const c5 = ic(repairRef.value)
  const rep = d.maintenance || [{ name: '0次', value: 15 }, { name: '1-3次', value: 45 }, { name: '4-6次', value: 25 }, { name: '7+次', value: 15 }]
  c5.setOption({
    tooltip: { trigger: 'axis' }, color: ['#ffd93d'],
    grid: { left: 40, right: 12, top: 12, bottom: 28 },
    xAxis: { type: 'category', data: rep.map(i => i.name), ...darkAxis },
    yAxis: { type: 'value', ...darkAxis },
    series: [{ type: 'bar', data: rep.map(i => Number(i.value)), barWidth: '50%', itemStyle: { borderRadius: [3, 3, 0, 0], color: '#ffd93d' } }]
  })
  /* 满意度趋势 */
  const c6 = ic(satRef.value)
  const st = d.satisfaction_trend || [{ name: '2023', value: 7.5 }, { name: '2024', value: 7.8 }, { name: '2025', value: 8.0 }]
  c6.setOption({
    tooltip: { trigger: 'axis' }, color: ['#58d9f9'],
    grid: { left: 40, right: 12, top: 12, bottom: 28 },
    xAxis: { type: 'category', data: st.map(i => String(i.name)), ...darkAxis },
    yAxis: { type: 'value', min: 1, max: 10, ...darkAxis },
    series: [{ type: 'line', data: st.map(i => Number(i.value)), smooth: true, symbol: 'circle', symbolSize: 6 }]
  })
  /* 积分使用 */
  const c7 = ic(pointsRef.value)
  c7.setOption({
    tooltip: { trigger: 'item' }, color: palette,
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
  padding: 8px 20px; background: linear-gradient(90deg, rgba(0,229,160,0.1), transparent);
  border-bottom: 1px solid #1a3050;
}
.screen-header h1 { color: #00e5a0; font-size: 22px; letter-spacing: 4px; }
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
.stat-num { font-size: 26px; font-weight: 700; color: #00e5a0; }
.stat-desc { font-size: 12px; color: #8fb0d4; margin-top: 4px; }
</style>
