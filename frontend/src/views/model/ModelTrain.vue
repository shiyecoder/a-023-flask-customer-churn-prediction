<template>
  <div class="page-card">
    <h3 style="margin-bottom: 20px; color: #1B3A5C">模型训练</h3>
    <el-form :model="form" label-width="140px" style="max-width: 600px">
      <el-form-item label="选择算法">
        <el-select v-model="form.model_type" placeholder="请选择算法" style="width: 180px">
          <el-option label="随机森林" value="RandomForest" />
          <el-option label="XGBoost" value="XGBoost" />
          <el-option label="LightGBM" value="LightGBM" />
          <el-option label="梯度提升" value="GradientBoosting" />
          <el-option label="深度神经网络" value="DNN" />
        </el-select>
      </el-form-item>
      <el-form-item label="测试集比例">
        <el-slider v-model="testSizePct" :min="10" :max="50" :step="5" :format-tooltip="v => v + '%'" style="width: 300px" />
      </el-form-item>
      <el-form-item label="使用SMOTE过采样">
        <el-switch v-model="form.use_smote" active-text="是" inactive-text="否" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" :loading="training" @click="startTrain">
          <el-icon><VideoPlay /></el-icon>开始训练
        </el-button>
      </el-form-item>
    </el-form>
    <!-- 训练结果 -->
    <div v-if="result" style="margin-top: 20px">
      <el-alert :title="'训练完成，模型ID: ' + result.model_id" type="success" show-icon :closable="false" />
      <el-descriptions title="模型指标" :column="2" border style="margin-top: 16px">
        <el-descriptions-item label="模型名称">{{ result.model_name || '--' }}</el-descriptions-item>
        <el-descriptions-item label="准确率">{{ safeFixed(result.accuracy) }}</el-descriptions-item>
        <el-descriptions-item label="精确率(加权)">{{ safeFixed(result.precision) }}</el-descriptions-item>
        <el-descriptions-item label="召回率(加权)">{{ safeFixed(result.recall) }}</el-descriptions-item>
        <el-descriptions-item label="F1分数(加权)">{{ safeFixed(result.f1_score) }}</el-descriptions-item>
        <el-descriptions-item label="AUC(加权)">{{ safeFixed(result.auc_score) }}</el-descriptions-item>
      </el-descriptions>
    </div>
    <!-- 历史模型列表 -->
    <h4 style="margin: 24px 0 12px; color: #1B3A5C">历史训练记录</h4>
    <el-table :data="modelList" v-loading="listLoading" border stripe>
      <el-table-column prop="id" label="ID" />
      <el-table-column prop="model_name" label="模型名称" />
      <el-table-column label="准确率">
        <template #default="{ row }">{{ safeFixed(row.accuracy) }}</template>
      </el-table-column>
      <el-table-column label="精确率">
        <template #default="{ row }">{{ safeFixed(row.precision_score) }}</template>
      </el-table-column>
      <el-table-column label="召回率">
        <template #default="{ row }">{{ safeFixed(row.recall_score) }}</template>
      </el-table-column>
      <el-table-column label="F1分数">
        <template #default="{ row }">{{ safeFixed(row.f1_score) }}</template>
      </el-table-column>
      <el-table-column label="AUC">
        <template #default="{ row }">{{ safeFixed(row.auc_score) }}</template>
      </el-table-column>
      <el-table-column prop="created_at" label="训练时间">
        <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
      </el-table-column>
    </el-table>
    <div class="pagination-wrap">
      <el-pagination
        v-model:current-page="listPage"
        v-model:page-size="listPageSize"
        :total="listTotal"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadModels"
        @current-change="loadModels"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/utils/request'
import { formatTime } from '@/utils/time'

const training = ref(false)
const result = ref(null)
const modelList = ref([])
const listLoading = ref(false)
const listTotal = ref(0)
const listPage = ref(1)
const listPageSize = ref(10)
const testSizePct = ref(20)

const form = ref({
  model_type: 'RandomForest',
  use_smote: true
})

const safeFixed = (val, digits = 4) => {
  if (val === null || val === undefined) return '--'
  const n = Number(val)
  return isNaN(n) ? '--' : n.toFixed(digits)
}

/* 加载模型列表 */
const loadModels = async () => {
  listLoading.value = true
  try {
    const res = await request.get('/api/model/list', {
      params: { page: listPage.value, page_size: listPageSize.value }
    })
    const d = res.data || res
    modelList.value = d.list || d.items || (Array.isArray(d) ? d : [])
    listTotal.value = d.total ?? modelList.value.length
  } catch { /* 错误已在拦截器中处理 */ } finally {
    listLoading.value = false
  }
}

/* 开始训练 */
const startTrain = async () => {
  training.value = true
  result.value = null
  try {
    const res = await request.post('/api/model/train', {
      model_type: form.value.model_type,
      test_size: testSizePct.value / 100,
      use_smote: form.value.use_smote
    })
    result.value = res.data || res
    ElMessage.success('模型训练完成')
    loadModels()
  } catch { /* 错误已在拦截器中处理 */ } finally {
    training.value = false
  }
}

onMounted(() => {
  loadModels()
})
</script>
