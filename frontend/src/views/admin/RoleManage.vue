<template>
  <div class="page-card">
    <div class="search-bar">
      <el-input v-model="query.keyword" placeholder="搜索角色名称" clearable style="width: 180px" @keyup.enter="search" />
      <el-button type="primary" @click="search"><el-icon><Search /></el-icon>查询</el-button>
      <el-button @click="resetQuery"><el-icon><Refresh /></el-icon>重置</el-button>
      <el-button type="success" @click="openAdd"><el-icon><Plus /></el-icon>新增角色</el-button>
    </div>
    <el-table :data="tableData" v-loading="loading" border stripe>
      <el-table-column prop="id" label="ID" />
      <el-table-column prop="role_name" label="角色名称" />
      <el-table-column prop="role_key" label="角色标识" />
      <el-table-column prop="description" label="描述" />
      <el-table-column prop="status" label="状态">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
            {{ row.status === 1 ? '启用' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间">
        <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
      </el-table-column>
      <el-table-column label="操作" min-width="200">
        <template #default="{ row }">
          <el-button type="primary" link size="small" @click="openEdit(row)">编辑</el-button>
          <el-button type="warning" link size="small" @click="openAssignMenu(row)">分配菜单</el-button>
          <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div class="pagination-wrap">
      <el-pagination
        v-model:current-page="query.page"
        v-model:page-size="query.page_size"
        :total="total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadData"
        @current-change="loadData"
      />
    </div>
    <!-- 新增/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑角色' : '新增角色'" width="500px">
      <el-form ref="formRef" :model="form" :rules="formRules" label-width="80px">
        <el-form-item label="角色名称" prop="role_name">
          <el-input v-model="form.role_name" placeholder="请输入角色名称" />
        </el-form-item>
        <el-form-item label="角色标识" prop="role_key">
          <el-input v-model="form.role_key" placeholder="请输入角色标识" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入描述" />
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
    <!-- 分配菜单对话框 -->
    <el-dialog v-model="menuDialogVisible" title="分配菜单" width="500px">
      <el-tree
        ref="menuTreeRef"
        :data="menuTreeData"
        :props="{ label: 'menu_name', children: 'children' }"
        show-checkbox
        node-key="id"
        :default-checked-keys="checkedMenuIds"
        check-strictly
      />
      <template #footer>
        <el-button @click="menuDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="menuSubmitLoading" @click="handleAssignMenu">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'
import { formatTime } from '@/utils/time'

const loading = ref(false)
const submitLoading = ref(false)
const menuSubmitLoading = ref(false)
const dialogVisible = ref(false)
const menuDialogVisible = ref(false)
const isEdit = ref(false)
const tableData = ref([])
const total = ref(0)
const formRef = ref(null)
const menuTreeRef = ref(null)
const menuTreeData = ref([])
const checkedMenuIds = ref([])
const currentRoleId = ref(null)

const query = ref({ keyword: '', page: 1, page_size: 10 })
const form = ref({ role_name: '', role_key: '', description: '', status: 1 })
const formRules = {
  role_name: [{ required: true, message: '请输入角色名称', trigger: 'blur' }],
  role_key: [{ required: true, message: '请输入角色标识', trigger: 'blur' }]
}

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('/api/admin/roles', { params: query.value })
    const d = res.data || res
    tableData.value = d.list || d.items || []
    total.value = d.total || 0
  } catch { /* 错误已在拦截器中处理 */ } finally { loading.value = false }
}

const search = () => { query.value.page = 1; loadData() }
const resetQuery = () => { query.value = { keyword: '', page: 1, page_size: 10 }; loadData() }

const openAdd = () => {
  isEdit.value = false
  form.value = { role_name: '', role_key: '', description: '', status: 1 }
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
      await request.put(`/api/admin/roles/${form.value.id}`, form.value)
      ElMessage.success('修改成功')
    } else {
      await request.post('/api/admin/roles', form.value)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadData()
  } catch { /* 错误已在拦截器中处理 */ } finally { submitLoading.value = false }
}

const handleDelete = (row) => {
  ElMessageBox.confirm(`确定删除角色 "${row.role_name}" 吗？`, '提示', { type: 'warning' })
    .then(async () => {
      await request.delete(`/api/admin/roles/${row.id}`)
      ElMessage.success('删除成功')
      loadData()
    }).catch(() => {})
}

/**
 * 将扁平菜单列表构建为树形结构，并过滤 visible=0 的菜单
 */
const buildVisibleTree = (flatList) => {
  const visibleList = flatList.filter(m => m.visible !== 0)
  const map = {}
  const tree = []
  visibleList.forEach(m => { map[m.id] = { ...m, children: [] } })
  visibleList.forEach(m => {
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

/* 打开分配菜单对话框 */
const openAssignMenu = async (row) => {
  currentRoleId.value = row.id
  try {
    /* 后端返回扁平列表，前端构建树 */
    const menusRes = await request.get('/api/admin/menus')
    const allMenus = menusRes.data || menusRes || []
    menuTreeData.value = buildVisibleTree(Array.isArray(allMenus) ? allMenus : allMenus.list || [])

    const roleMenusRes = await request.get(`/api/admin/roles/${row.id}/menus`)
    checkedMenuIds.value = roleMenusRes.data?.menu_ids || roleMenusRes.menu_ids || roleMenusRes.data || []
    menuDialogVisible.value = true
  } catch { /* 错误已在拦截器中处理 */ }
}

/* 提交菜单分配 */
const handleAssignMenu = async () => {
  menuSubmitLoading.value = true
  try {
    const checkedKeys = menuTreeRef.value.getCheckedKeys()
    const halfCheckedKeys = menuTreeRef.value.getHalfCheckedKeys()
    const menuIds = [...checkedKeys, ...halfCheckedKeys]
    await request.post(`/api/admin/roles/${currentRoleId.value}/menus`, { menu_ids: menuIds })
    ElMessage.success('菜单分配成功')
    menuDialogVisible.value = false
  } catch { /* 错误已在拦截器中处理 */ } finally { menuSubmitLoading.value = false }
}

onMounted(() => loadData())
</script>
