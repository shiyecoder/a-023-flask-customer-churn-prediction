<template>
  <div class="page-card">
    <h3 style="margin-bottom: 16px; color: #1B3A5C">模型评估</h3>
    <div class="search-bar">
      <el-select v-model="selectedModel" placeholder="选择模型" style="width: 180px" @change="loadEvaluation">
        <el-option v-for="m in modelList" :key="m.id" :label="(m.model_name || m.model_type) + ' #' + m.id" :value="m.id" />
      </el-select>
    </div>
    <div v-loading="loading">
      <!-- 分类报告表格 -->
      <div v-if="classReport" style="margin-bottom: 20px;">
        <h4 style="color: #1B3A5C; margin-bottom: 12px;">分类报告</h4>
        <el-table :data="classReportRows" border stripe>
          <el-table-column prop="label" label="类别" />
          <el-table-column prop="precision" label="精确率">
            <template #default="{ row }">{{ row.precision?.toFixed(4) || '--' }}</template>
          </el-table-column>
          <el-table-column prop="recall" label="召回率">
            <template #default="{ row }">{{ row.recall?.toFixed(4) || '--' }}</template>
          </el-table-column>
          <el-table-column prop="f1_score" label="F1分数">
            <template #default="{ row }">{{ row.f1_score?.toFixed(4) || '--' }}</template>
          </el-table-column>
          <el-table-column prop="support" label="支持数" />
        </el-table>
      </div>
      <!-- 图表 -->
      <div style="display: flex; gap: 16px; flex-wrap: wrap;">
        <div class="chart-box">
          <div class="chart-title">混淆矩阵</div>
          <div ref="cmRef" style="width: 100%; height: 380px"></div>
        </div>
        <div class="chart-box">
          <div class="chart-title">ROC 曲线</div>
          <div ref="rocRef" style="width: 100%; height: 380px"></div>
        </div>
      </div>
      <!-- 特征重要性 -->
      <div class="chart-box" style="margin-top: 16px;">
        <div class="chart-title">特征重要性</div>
        <div ref="featureRef" style="width: 100%; height: 380px"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import request from '@/utils/request'

const riskColors = ['#c0392b', '#e6a23c', '#27ae60']
const palette = ['#1B3A5C', '#2B8E9E', '#4BA3B7']
const loading = ref(false)
const modelList = ref([])
const selectedModel = ref('')
const classReport = ref(null)
const cmRef = ref(null)
const rocRef = ref(null)
const featureRef = ref(null)
let charts = []

/* 分类报告转表格行 */
const classReportRows = computed(() => {
  if (!classReport.value) return []
  return Object.entries(classReport.value)
    .filter(([k]) => !['accuracy', 'macro avg', 'weighted avg'].includes(k))
    .map(([label, v]) => ({
      label,
      precision: v.precision,
      recall: v.recall,
      f1_score: v['f1-score'] || v.f1_score,
      support: v.support
    }))
    .concat(
      ['macro avg', 'weighted avg']
        .filter(k => classReport.value[k])
        .map(k => ({
          label: k,
          precision: classReport.value[k].precision,
          recall: classReport.value[k].recall,
          f1_score: classReport.value[k]['f1-score'] || classReport.value[k].f1_score,
          support: classReport.value[k].support
        }))
    )
})

const loadModelList = async () => {
  try {
    const res = await request.get('/api/model/list', { params: { page: 1, page_size: 100 } })
    const d = res.data || res
    modelList.value = d.list || d.items || (Array.isArray(d) ? d : [])
  } catch { /* 错误已在拦截器中处理 */ }
}

const loadEvaluation = async () => {
  if (!selectedModel.value) return
  loading.value = true
  /* 销毁旧图表 */
  charts.forEach(c => c.dispose())
  charts = []
  try {
    const res = await request.get(`/api/model/evaluate/${selectedModel.value}`)
    const d = res.data || res

    classReport.value = d.classification_report || null

    await nextTick()

    /* 混淆矩阵 */
    const cm = d.confusion_matrix || []
    if (cm.length) {
      const c1 = echarts.init(cmRef.value)
      const labels = cm.length === 3 ? ['高风险', '中风险', '低风险'] : ['类别0', '类别1']
      const cmData = []
      for (let i = 0; i < cm.length; i++) {
        for (let j = 0; j < cm[i].length; j++) {
          cmData.push([j, i, cm[i][j]])
        }
      }
      c1.setOption({
        tooltip: { formatter: (p) => `预测${labels[p.value[0]]} / 实际${labels[p.value[1]]}: ${p.value[2]}` },
        grid: { left: 80, right: 40, top: 40, bottom: 40 },
        xAxis: { type: 'category', data: labels, name: '预测值' },
        yAxis: { type: 'category', data: labels, name: '实际值' },
        visualMap: { min: 0, max: Math.max(...cmData.map(i => i[2]), 1), inRange: { color: ['#D4E3EC', '#1B3A5C'] }, show: false },
        series: [{ type: 'heatmap', data: cmData, label: { show: true, fontSize: 14, color: '#fff' } }]
      }, true)
      charts.push(c1)
    }

    /* ROC 曲线 */
    const roc = d.roc_curves || {}
    const rocSeries = []
    const legendData = []
    Object.entries(roc).forEach(([name, curve], idx) => {
      legendData.push(name)
      const fpr = curve.fpr || []
      const tpr = curve.tpr || []
      rocSeries.push({
        name, type: 'line', smooth: true,
        data: fpr.map((v, i) => [v, tpr[i]]),
        color: palette[idx % palette.length],
        areaStyle: { opacity: 0.08 }
      })
    })
    rocSeries.push({ name: '随机', type: 'line', data: [[0, 0], [1, 1]], lineStyle: { type: 'dashed', color: '#ccc' }, symbol: 'none' })
    if (rocSeries.length > 1) {
      const c2 = echarts.init(rocRef.value)
      c2.setOption({
        tooltip: { trigger: 'axis' },
        legend: { data: legendData, bottom: 0 },
        grid: { left: 50, right: 20, top: 40, bottom: 50 },
        xAxis: { type: 'value', name: 'FPR', max: 1 },
        yAxis: { type: 'value', name: 'TPR', max: 1 },
        series: rocSeries
      }, true)
      charts.push(c2)
    }

    /* 特征重要性 */
    const features = d.feature_importance || []
    if (features.length) {
      const sorted = [...features].sort((a, b) => a.value - b.value)
      const c3 = echarts.init(featureRef.value)
      c3.setOption({
        tooltip: { trigger: 'axis' },
        grid: { left: 170, right: 30, top: 20, bottom: 20, containLabel: true },
        xAxis: { type: 'value' },
        yAxis: { type: 'category', data: sorted.map(i => i.name) },
        series: [{ type: 'bar', data: sorted.map(i => i.value), itemStyle: { color: '#2B8E9E', borderRadius: [0, 4, 4, 0] } }]
      }, true)
      charts.push(c3)
    }
  } catch { /* 错误已在拦截器中处理 */ } finally {
    loading.value = false
  }
}

const handleResize = () => charts.forEach(c => c.resize())

onMounted(() => {
  loadModelList()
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
