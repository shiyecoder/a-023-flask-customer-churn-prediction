<template>
  <div class="page-card">
    <h3 style="margin-bottom: 20px; color: #1B3A5C">数据上传</h3>
    <el-upload
      ref="uploadRef"
      action="/api/data/upload"
      name="file"
      :headers="uploadHeaders"
      :on-success="onSuccess"
      :on-error="onError"
      :before-upload="beforeUpload"
      :limit="1"
      :on-exceed="onExceed"
      drag
      accept=".csv,.xlsx,.xls"
    >
      <el-icon :size="48" color="#2B8E9E"><UploadFilled /></el-icon>
      <div class="el-upload__text">将文件拖到此处，或<em>点击上传</em></div>
      <template #tip>
        <div class="el-upload__tip">支持 CSV、Excel 格式，单个文件不超过 50MB</div>
      </template>
    </el-upload>
    <!-- 上传结果 -->
    <div v-if="uploadResult" style="margin-top: 20px">
      <el-alert title="上传成功" type="success" show-icon :closable="false" />
      <el-descriptions :column="2" border style="margin-top: 12px">
        <el-descriptions-item label="数据集ID">{{ uploadResult.dataset_id }}</el-descriptions-item>
        <el-descriptions-item label="文件名">{{ uploadResult.filename }}</el-descriptions-item>
        <el-descriptions-item label="数据行数">{{ uploadResult.row_count }}</el-descriptions-item>
        <el-descriptions-item label="列数">{{ uploadResult.column_count }}</el-descriptions-item>
      </el-descriptions>
    </div>
    <!-- 数据集列表 -->
    <div style="margin-top: 30px">
      <h4 style="margin-bottom: 12px; color: #1B3A5C">数据集列表</h4>
      <el-table :data="datasets" v-loading="loading" border stripe>
        <el-table-column prop="id" label="ID" />
        <el-table-column prop="filename" label="文件名" />
        <el-table-column prop="row_count" label="数据行数" />
        <el-table-column prop="column_count" label="列数" />
        <el-table-column prop="created_at" label="上传时间">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
      </el-table>
      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadDatasets"
          @current-change="loadDatasets"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/utils/request'
import { formatTime } from '@/utils/time'

const uploadRef = ref(null)
const loading = ref(false)
const datasets = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const uploadResult = ref(null)

/* 上传请求头，带 JWT */
const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${localStorage.getItem('token')}`
}))

const beforeUpload = (file) => {
  const isValid = /\.(csv|xlsx|xls)$/i.test(file.name)
  if (!isValid) {
    ElMessage.error('仅支持 CSV 和 Excel 格式')
    return false
  }
  if (file.size / 1024 / 1024 > 50) {
    ElMessage.error('文件大小不能超过 50MB')
    return false
  }
  return true
}

const onSuccess = (res) => {
  const d = res.data || res
  uploadResult.value = d
  ElMessage.success('数据上传成功')
  uploadRef.value?.clearFiles()
  loadDatasets()
}

const onError = () => {
  ElMessage.error('上传失败，请重试')
}

const onExceed = () => {
  ElMessage.warning('只能上传一个文件，请先移除已有文件')
}

/* 加载数据集列表 */
const loadDatasets = async () => {
  loading.value = true
  try {
    const res = await request.get('/api/data/datasets', { params: { page: page.value, page_size: pageSize.value } })
    const d = res.data || res
    datasets.value = d.list || d.items || []
    total.value = d.total || 0
  } catch {
    /* 错误已在拦截器中处理 */
  } finally {
    loading.value = false
  }
}

onMounted(() => loadDatasets())
</script>
