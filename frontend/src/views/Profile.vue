<template>
  <div class="page-card">
    <el-tabs v-model="activeTab">
      <!-- 基本信息 -->
      <el-tab-pane label="基本信息" name="info">
        <el-form ref="infoFormRef" :model="infoForm" label-width="100px" style="max-width: 500px; margin-top: 20px">
          <el-form-item label="用户名">
            <el-input v-model="infoForm.username" disabled />
          </el-form-item>
          <el-form-item label="昵称">
            <el-input v-model="infoForm.nickname" placeholder="请输入昵称" />
          </el-form-item>
          <el-form-item label="邮箱">
            <el-input v-model="infoForm.email" placeholder="请输入邮箱" />
          </el-form-item>
          <el-form-item label="手机号">
            <el-input v-model="infoForm.phone" placeholder="请输入手机号" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="saveLoading" @click="saveInfo">保存修改</el-button>
          </el-form-item>
        </el-form>
      </el-tab-pane>
      <!-- 修改密码 -->
      <el-tab-pane label="修改密码" name="password">
        <el-form ref="pwdFormRef" :model="pwdForm" :rules="pwdRules" label-width="100px" style="max-width: 500px; margin-top: 20px">
          <el-form-item label="旧密码" prop="old_password">
            <el-input v-model="pwdForm.old_password" type="password" show-password placeholder="请输入旧密码" />
          </el-form-item>
          <el-form-item label="新密码" prop="new_password">
            <el-input v-model="pwdForm.new_password" type="password" show-password placeholder="请输入新密码" />
          </el-form-item>
          <el-form-item label="确认密码" prop="confirm_password">
            <el-input v-model="pwdForm.confirm_password" type="password" show-password placeholder="请再次确认新密码" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="pwdLoading" @click="changePassword">修改密码</el-button>
          </el-form-item>
        </el-form>
      </el-tab-pane>
      <!-- 头像设置 -->
      <el-tab-pane label="头像设置" name="avatar">
        <div style="margin-top: 20px; display: flex; flex-direction: column; align-items: center; gap: 20px;">
          <el-avatar :size="120" :src="avatarUrl">
            <el-icon :size="48"><UserFilled /></el-icon>
          </el-avatar>
          <el-upload
            action="/api/auth/avatar"
            name="file"
            :headers="uploadHeaders"
            :show-file-list="false"
            :on-success="onAvatarSuccess"
            :before-upload="beforeAvatarUpload"
            accept="image/*"
          >
            <el-button type="primary">上传头像</el-button>
          </el-upload>
          <p style="color: #909399; font-size: 13px;">支持 jpg、png 格式，文件大小不超过 2MB</p>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'
import request from '@/utils/request'

const userStore = useUserStore()
const activeTab = ref('info')

/* ===== 基本信息 ===== */
const infoForm = ref({ username: '', nickname: '', email: '', phone: '' })
const infoFormRef = ref(null)
const saveLoading = ref(false)

const loadUserInfo = () => {
  const u = userStore.userInfo
  if (u) {
    infoForm.value = {
      username: u.username || '',
      nickname: u.nickname || '',
      email: u.email || '',
      phone: u.phone || ''
    }
  }
}

const saveInfo = async () => {
  saveLoading.value = true
  try {
    await request.put('/api/auth/info', {
      nickname: infoForm.value.nickname,
      email: infoForm.value.email,
      phone: infoForm.value.phone
    })
    userStore.setUserInfo(infoForm.value)
    ElMessage.success('保存成功')
  } catch {
    /* 错误已在拦截器中处理 */
  } finally {
    saveLoading.value = false
  }
}

/* ===== 修改密码 ===== */
const pwdForm = ref({ old_password: '', new_password: '', confirm_password: '' })
const pwdFormRef = ref(null)
const pwdLoading = ref(false)

const validateConfirm = (rule, value, callback) => {
  if (value !== pwdForm.value.new_password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const pwdRules = {
  old_password: [{ required: true, message: '请输入旧密码', trigger: 'blur' }],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码至少6个字符', trigger: 'blur' }
  ],
  confirm_password: [
    { required: true, message: '请再次确认密码', trigger: 'blur' },
    { validator: validateConfirm, trigger: 'blur' }
  ]
}

const changePassword = async () => {
  const valid = await pwdFormRef.value.validate().catch(() => false)
  if (!valid) return
  pwdLoading.value = true
  try {
    await request.put('/api/auth/password', {
      old_password: pwdForm.value.old_password,
      new_password: pwdForm.value.new_password
    })
    ElMessage.success('密码修改成功')
    pwdForm.value = { old_password: '', new_password: '', confirm_password: '' }
  } catch {
    /* 错误已在拦截器中处理 */
  } finally {
    pwdLoading.value = false
  }
}

/* ===== 头像上传 ===== */
const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${localStorage.getItem('token')}`
}))

const avatarUrl = computed(() => {
  const av = userStore.userInfo?.avatar
  return av || ''
})

const beforeAvatarUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  const isLt2M = file.size / 1024 / 1024 < 2
  if (!isImage) {
    ElMessage.error('只能上传图片文件')
    return false
  }
  if (!isLt2M) {
    ElMessage.error('图片大小不能超过2MB')
    return false
  }
  return true
}

/* 头像上传成功后同步到 pinia，刷新 Header 头像 */
const onAvatarSuccess = (res) => {
  const data = res.data || res
  const avatar = data.avatar || data.url
  if (avatar) {
    userStore.setUserInfo({ avatar })
    ElMessage.success('头像上传成功')
  }
}

onMounted(() => {
  loadUserInfo()
})
</script>
