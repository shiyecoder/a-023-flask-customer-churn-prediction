<template>
  <div class="page-card">
    <div class="search-bar">
      <el-button type="success" @click="openAdd(0)"><el-icon><Plus /></el-icon>新增菜单</el-button>
      <el-button @click="loadData"><el-icon><Refresh /></el-icon>刷新</el-button>
    </div>
    <el-table :data="treeData" v-loading="loading" border stripe row-key="id" :tree-props="{ children: 'children' }">
      <el-table-column prop="menu_name" label="菜单名称" />
      <el-table-column prop="path" label="路由路径" />
      <el-table-column prop="component" label="组件" />
      <el-table-column prop="icon" label="图标" />
      <el-table-column prop="sort_order" label="排序" />
      <el-table-column prop="visible" label="是否可见">
        <template #default="{ row }">
          <el-tag :type="row.visible === 1 ? 'success' : 'info'" size="small">
            {{ row.visible === 1 ? '可见' : '隐藏' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
            {{ row.status === 1 ? '启用' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" min-width="220">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="openAdd(row.id)">新增子菜单</el-button>
          <el-button type="warning" link size="small" @click="openEdit(row)">编辑</el-button>
          <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <!-- 新增/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑菜单' : '新增菜单'" width="550px">
      <el-form ref="formRef" :model="form" :rules="formRules" label-width="100px">
        <el-form-item label="上级菜单">
          <el-input-number v-model="form.parent_id" :min="0" placeholder="0 表示顶级菜单" />
        </el-form-item>
        <el-form-item label="菜单名称" prop="menu_name">
          <el-input v-model="form.menu_name" placeholder="请输入菜单名称" />
        </el-form-item>
        <el-form-item label="路由路径">
          <el-input v-model="form.path" placeholder="如 /dashboard" />
        </el-form-item>
        <el-form-item label="组件路径">
          <el-input v-model="form.component" placeholder="如 views/Dashboard" />
        </el-form-item>
        <el-form-item label="图标">
          <el-input v-model="form.icon" placeholder="Element Plus 图标名称" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="form.sort_order" :min="0" :max="999" />
        </el-form-item>
        <el-form-item label="是否可见">
          <el-switch v-model="form.visible" :active-value="1" :inactive-value="0" active-text="可见" inactive-text="隐藏" />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="form.status" :active-value="1" :inactive-value="0" active-text="启用" inactive-text="禁用" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const loading = ref(false)
const submitLoading = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const treeData = ref([])
const formRef = ref(null)

const form = ref({
  parent_id: 0, menu_name: '', path: '', component: '', icon: '',
  sort_order: 0, visible: 1, status: 1
})
const formRules = {
  menu_name: [{ required: true, message: '请输入菜单名称', trigger: 'blur' }]
}

/**
 * 后端返回扁平菜单列表，前端构建树形结构
 * 隐藏 visible=0 的菜单节点
 */
const buildTree = (flatList) => {
  const filtered = flatList.filter(m => m.visible !== 0)
  const map = {}
  const tree = []
  filtered.forEach(m => { map[m.id] = { ...m, children: [] } })
  filtered.forEach(m => {
    if (m.parent_id && map[m.parent_id]) {
      map[m.parent_id].children.push(map[m.id])
    } else {
      tree.push(map[m.id])
    }
  })
  const sortFn = (a, b) => (a.sort_order || 0) - (b.sort_order || 0)
  const sortTree = (nodes) => {
    nodes.sort(sortFn)
    nodes.forEach(n => n.children && sortTree(n.children))
  }
  sortTree(tree)
  return tree
}

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('/api/admin/menus')
    const d = res.data || res
    const flat = Array.isArray(d) ? d : d.list || d.items || []
    treeData.value = buildTree(flat)
  } catch { /* 错误已在拦截器中处理 */ } finally { loading.value = false }
}

const openAdd = (parentId) => {
  isEdit.value = false
  form.value = {
    parent_id: parentId || 0, menu_name: '', path: '', component: '',
    icon: '', sort_order: 0, visible: 1, status: 1
  }
  dialogVisible.value = true
}

const openEdit = (row) => {
  isEdit.value = true
  form.value = { ...row }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitLoading.value = true
  try {
    if (isEdit.value) {
      await request.put(`/api/admin/menus/${form.value.id}`, form.value)
      ElMessage.success('修改成功')
    } else {
      await request.post('/api/admin/menus', form.value)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadData()
  } catch { /* 错误已在拦截器中处理 */ } finally { submitLoading.value = false }
}

const handleDelete = (row) => {
  ElMessageBox.confirm(`确定删除菜单 "${row.menu_name}" 吗？`, '提示', { type: 'warning' })
    .then(async () => {
      await request.delete(`/api/admin/menus/${row.id}`)
      ElMessage.success('删除成功')
      loadData()
    }).catch(() => {})
}

onMounted(() => loadData())
</script>
