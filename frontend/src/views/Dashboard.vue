<template>
  <div class="dashboard">
    <!-- 第一行：统计卡片 -->
    <div class="stat-row">
      <div class="stat-card" v-for="item in statCards" :key="item.label">
        <div class="stat-icon" :style="{ background: item.bg }">
          <el-icon :size="20" color="#fff"><component :is="item.icon" /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ item.value }}</div>
          <div class="stat-label">{{ item.label }}</div>
        </div>
      </div>
    </div>
    <!-- 第二行：三个图表 -->
    <div class="chart-row three">
      <div class="chart-card">
        <div class="chart-title">客户流失风险分布</div>
        <div ref="riskPieRef" class="chart-box"></div>
      </div>
      <div class="chart-card">
        <div class="chart-title">车辆类别分布</div>
        <div ref="categoryPieRef" class="chart-box"></div>
      </div>
      <div class="chart-card">
        <div class="chart-title">客户满意度分布</div>
        <div ref="satisfactionBarRef" class="chart-box"></div>
      </div>
    </div>
    <!-- 第三行：两个图表 -->
    <div class="chart-row two">
      <div class="chart-card">
        <div class="chart-title">年度流失风险趋势</div>
        <div ref="trendLineRef" class="chart-box"></div>
      </div>
      <div class="chart-card">
        <div class="chart-title">动力类型分布</div>
        <div ref="powerPieRef" class="chart-box"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, reactive, nextTick } from 'vue'
import * as echarts from 'echarts'
import request from '@/utils/request'

const statCards = reactive([
  { label: '客户总数', value: '--', icon: 'User', bg: '#1B3A5C' },
  { label: '高风险客户', value: '--', icon: 'Warning', bg: '#c0392b' },
  { label: '平均满意度', value: '--', icon: 'Star', bg: '#2B8E9E' },
  { label: '投诉率', value: '--', icon: 'ChatDotRound', bg: '#34495e' }
])

const riskPieRef = ref(null)
const categoryPieRef = ref(null)
const satisfactionBarRef = ref(null)
const trendLineRef = ref(null)
const powerPieRef = ref(null)

let charts = []

const palette = ['#1B3A5C', '#2B8E9E', '#4BA3B7', '#7FC8C4', '#A0D2DB', '#34495e', '#5D8DAB']
const riskColors = { '高风险': '#c0392b', '中风险': '#e6a23c', '低风险': '#27ae60' }

const initPie = (el, data) => {
  if (!el) return
  const chart = echarts.init(el)
  chart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    color: palette,
    legend: { bottom: 0, textStyle: { fontSize: 10 }, itemWidth: 10, itemHeight: 10 },
    series: [{
      type: 'pie', radius: ['30%', '55%'], center: ['50%', '42%'],
      label: { show: false },
      data: data
    }]
  })
  charts.push(chart)
}

const initBar = (el, xData, yData) => {
  if (!el) return
  const chart = echarts.init(el)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    color: ['#2B8E9E'],
    grid: { left: 40, right: 10, top: 10, bottom: 24 },
    xAxis: { type: 'category', data: xData, axisLabel: { fontSize: 10 } },
    yAxis: { type: 'value', axisLabel: { fontSize: 10 } },
    series: [{ type: 'bar', data: yData, barWidth: '50%', itemStyle: { borderRadius: [3, 3, 0, 0] } }]
  })
  charts.push(chart)
}

const initTrendLine = (el, years, series) => {
  if (!el) return
  const chart = echarts.init(el)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    color: [riskColors['高风险'], riskColors['中风险'], riskColors['低风险']],
    legend: { bottom: 0, textStyle: { fontSize: 10 }, itemWidth: 10, itemHeight: 10 },
    grid: { left: 40, right: 10, top: 10, bottom: 30 },
    xAxis: { type: 'category', data: years, axisLabel: { fontSize: 10 } },
    yAxis: { type: 'value', axisLabel: { fontSize: 10 } },
    series: series.map(s => ({
      name: s.name, type: 'line', data: s.data, smooth: true
    }))
  })
  charts.push(chart)
}

const loadData = async () => {
  try {
    const res = await request.get('/api/analysis/dashboard')
    const d = res.data || res

    const s = d.summary || {}
    statCards[0].value = (s.total || 0).toLocaleString()
    statCards[1].value = (s.high_risk || 0).toLocaleString()
    statCards[2].value = (s.avg_satisfaction || 0).toFixed(1)
    statCards[3].value = (s.complaint_rate || 0).toFixed(1) + '%'

    await nextTick()

    const riskPie = d.risk_pie || []
    initPie(riskPieRef.value, riskPie.map(i => ({
      name: i.name, value: i.value,
      itemStyle: { color: riskColors[i.name] || undefined }
    })))

    initPie(categoryPieRef.value, (d.car_category || []).map(i => ({ name: i.name, value: i.value })))

    const satData = d.satisfaction || []
    initBar(satisfactionBarRef.value,
      satData.map(i => i.name + '分'),
      satData.map(i => i.value))

    const trend = d.yearly_trend || {}
    if (trend.years && trend.series) {
      initTrendLine(trendLineRef.value, trend.years.map(String), trend.series)
    }

    initPie(powerPieRef.value, (d.power_type || []).map(i => ({ name: i.name, value: i.value })))

  } catch {
    /* 异常时不渲染 */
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
/*
 * 关键：dashboard 用 calc 撑满一屏
 * 100vh - 56px(header) - 32px(content-area上下padding)
 */
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 10px;
  height: calc(100vh - 56px - 32px);
  min-height: 500px;
}

/* 统计卡片行 - 固定高度 */
.stat-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
  flex-shrink: 0;
}
.stat-card {
  background: #fff;
  border-radius: 6px;
  padding: 12px 14px;
  display: flex;
  align-items: center;
  gap: 12px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}
.stat-icon {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.stat-value {
  font-size: 20px;
  font-weight: 700;
  color: #1B3A5C;
  line-height: 1.2;
}
.stat-label {
  font-size: 12px;
  color: #909399;
  margin-top: 1px;
}

/* 图表行 - 弹性撑满剩余空间，二三行各占 1 份 */
.chart-row {
  display: grid;
  gap: 10px;
  flex: 1;
  min-height: 0;
}
.chart-row.three {
  grid-template-columns: repeat(3, 1fr);
}
.chart-row.two {
  grid-template-columns: repeat(2, 1fr);
}
.chart-card {
  background: #fff;
  border-radius: 6px;
  padding: 10px 12px 6px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
  display: flex;
  flex-direction: column;
  min-height: 0;
}
.chart-title {
  font-size: 13px;
  font-weight: 600;
  color: #303133;
  flex-shrink: 0;
}
/* 图表容器自适应撑满卡片剩余空间 */
.chart-box {
  width: 100%;
  flex: 1;
  min-height: 0;
}
</style>
