<template>
  <div class="page-card">
    <h3 style="margin-bottom: 20px; color: #1B3A5C">单客户流失预测</h3>
    <el-form :model="form" label-width="140px" style="max-width: 800px">
      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="车型名称">
            <el-input v-model="form.car_model" placeholder="如：极狐 考拉" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="车辆类别">
            <el-select v-model="form.car_category" placeholder="请选择" style="width: 180px">
              <el-option label="SUV" value="SUV" />
              <el-option label="轿车" value="轿车" />
              <el-option label="MPV" value="MPV" />
              <el-option label="跑车/性能车" value="跑车/性能车" />
            </el-select>
          </el-form-item>
        </el-col>
      </el-row>
      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="动力类型">
            <el-select v-model="form.power_type" placeholder="请选择" style="width: 180px">
              <el-option label="纯电 (BEV)" value="纯电 (BEV)" />
              <el-option label="插混 (PHEV)" value="插混 (PHEV)" />
              <el-option label="增程 (REEV)" value="增程 (REEV)" />
              <el-option label="燃油 (ICE)" value="燃油 (ICE)" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="购车渠道">
            <el-select v-model="form.purchase_channel" placeholder="请选择" style="width: 180px">
              <el-option label="4S店" value="4S店" />
              <el-option label="品牌App直连" value="品牌App直连" />
              <el-option label="第三方渠道" value="第三方渠道" />
            </el-select>
          </el-form-item>
        </el-col>
      </el-row>
      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="配置等级">
            <el-input v-model="form.config_level" placeholder="如：四驱性能版" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="车龄">
            <el-input v-model="form.car_age" placeholder="如：1年" />
          </el-form-item>
        </el-col>
      </el-row>
      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="保养次数">
            <el-input-number v-model="form.maintenance_count" :min="0" :max="50" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="维修次数">
            <el-input-number v-model="form.repair_count" :min="0" :max="50" />
          </el-form-item>
        </el-col>
      </el-row>
      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="年均消费(元)">
            <el-input-number v-model="form.avg_annual_spend" :min="0" :step="1000" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="距上次消费(天)">
            <el-input-number v-model="form.days_since_last_spend" :min="0" :max="365" />
          </el-form-item>
        </el-col>
      </el-row>
      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="到店频次">
            <el-input-number v-model="form.visit_frequency" :min="0" :max="50" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="增值服务">
            <el-select v-model="form.has_value_added_service" placeholder="请选择" style="width: 180px">
              <el-option label="是" value="是" />
              <el-option label="否" value="否" />
            </el-select>
          </el-form-item>
        </el-col>
      </el-row>
      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="积分余额">
            <el-input-number v-model="form.points_balance" :min="0" :step="100" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="积分使用状态">
            <el-select v-model="form.points_usage_status" placeholder="请选择" style="width: 180px">
              <el-option label="低频" value="低频" />
              <el-option label="中频" value="中频" />
              <el-option label="高频" value="高频" />
            </el-select>
          </el-form-item>
        </el-col>
      </el-row>
      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="投诉次数">
            <el-input-number v-model="form.complaint_count" :min="0" :max="20" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="投诉类型">
            <el-input v-model="form.complaint_type" placeholder="如：无 / 产品质量 / 服务态度" />
          </el-form-item>
        </el-col>
      </el-row>
      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="满意度评分">
            <el-input-number v-model="form.satisfaction_score" :min="1" :max="10" />
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="参加营销活动">
            <el-select v-model="form.joined_marketing" placeholder="请选择" style="width: 180px">
              <el-option label="是" value="是" />
              <el-option label="否" value="否" />
            </el-select>
          </el-form-item>
        </el-col>
      </el-row>
      <el-row :gutter="20">
        <el-col :span="12">
          <el-form-item label="月度联系次数">
            <el-input-number v-model="form.monthly_service_contacts" :min="0" :max="30" />
          </el-form-item>
        </el-col>
      </el-row>
      <el-form-item>
        <el-button type="primary" :loading="loading" @click="predict">
          <el-icon><DataAnalysis /></el-icon>开始预测
        </el-button>
        <el-button @click="resetForm">重置</el-button>
      </el-form-item>
    </el-form>
    <!-- 预测结果 -->
    <div v-if="result" style="margin-top: 24px;">
      <el-card shadow="hover">
        <div style="display: flex; align-items: center; gap: 24px;">
          <div ref="gaugeRef" style="width: 220px; height: 220px;"></div>
          <div>
            <h4 style="margin-bottom: 8px; color: #1B3A5C">预测结果</h4>
            <el-tag
              :type="result.risk_level === '高风险' ? 'danger' : result.risk_level === '中风险' ? 'warning' : 'success'"
              size="large" style="font-size: 16px; padding: 8px 20px;"
            >
              {{ result.risk_level }}
            </el-tag>
            <div v-if="result.probabilities" style="margin-top: 12px; color: #606266;">
              <p v-for="(prob, level) in result.probabilities" :key="level">
                {{ level }}：<strong>{{ (prob * 100).toFixed(2) }}%</strong>
              </p>
            </div>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'
import request from '@/utils/request'

const loading = ref(false)
const result = ref(null)
const gaugeRef = ref(null)
let gaugeChart = null

const defaultForm = {
  car_model: '极狐 考拉',
  car_category: 'SUV',
  power_type: '纯电 (BEV)',
  purchase_channel: '4S店',
  config_level: '四驱性能版',
  car_age: '1年',
  maintenance_count: 3,
  repair_count: 0,
  avg_annual_spend: 6000,
  days_since_last_spend: 30,
  visit_frequency: 4,
  has_value_added_service: '否',
  points_balance: 2000,
  points_usage_status: '低频',
  complaint_count: 0,
  complaint_type: '无',
  satisfaction_score: 8,
  joined_marketing: '否',
  monthly_service_contacts: 1
}

const form = ref({ ...defaultForm })

const resetForm = () => {
  form.value = { ...defaultForm }
  result.value = null
}

const renderGauge = () => {
  if (!gaugeRef.value) return
  if (gaugeChart) {
    gaugeChart.dispose()
    gaugeChart = null
  }
  gaugeChart = echarts.init(gaugeRef.value)
  const highProb = (result.value.probabilities?.['高风险'] || 0) * 100
  gaugeChart.setOption({
    series: [{
      type: 'gauge', radius: '90%', min: 0, max: 100,
      axisLine: {
        lineStyle: {
          width: 15,
          color: [[0.3, '#27ae60'], [0.7, '#e6a23c'], [1, '#c0392b']]
        }
      },
      pointer: { width: 5 },
      axisTick: { show: false },
      splitLine: { show: false },
      axisLabel: { show: false },
      detail: { formatter: '{value}%', fontSize: 16, color: '#1B3A5C', offsetCenter: [0, '70%'] },
      data: [{ value: highProb.toFixed(1), name: '高风险概率' }]
    }]
  }, true)
}

const predict = async () => {
  loading.value = true
  result.value = null
  try {
    const res = await request.post('/api/predict/single', form.value)
    result.value = res.data || res

    await nextTick()
    if (gaugeRef.value) {
      renderGauge()
    } else {
      setTimeout(renderGauge, 100)
    }

    ElMessage.success('预测完成')
  } catch { /* 错误已在拦截器中处理 */ } finally {
    loading.value = false
  }
}

onBeforeUnmount(() => { gaugeChart?.dispose() })
</script>
