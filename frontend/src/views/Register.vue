<template>
  <div class="auth-page">
    <!-- 左侧品牌展示区 -->
    <div class="auth-brand">
      <div class="brand-overlay"></div>
      <div class="brand-content">
        <div class="brand-logo">
          <svg viewBox="0 0 40 40" class="logo-icon">
            <circle cx="20" cy="20" r="18" fill="none" stroke="rgba(255,255,255,0.9)" stroke-width="1.5"/>
            <path d="M12 24 L20 12 L28 24 Z" fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/>
            <line x1="14" y1="21" x2="26" y2="21" stroke="rgba(255,255,255,0.6)" stroke-width="1"/>
          </svg>
          <span class="brand-name">ChurnGuard</span>
        </div>
        <h1 class="brand-title">车企客户流失预测系统</h1>
        <p class="brand-desc">基于机器学习算法的智能客户流失风险评估与精准营销决策平台</p>
        <div class="brand-features">
          <div class="feature-item">
            <div class="feature-dot"></div>
            <span>多维度客户画像分析</span>
          </div>
          <div class="feature-item">
            <div class="feature-dot"></div>
            <span>集成学习与深度神经网络预测</span>
          </div>
          <div class="feature-item">
            <div class="feature-dot"></div>
            <span>风险分级与精准营销推荐</span>
          </div>
        </div>
      </div>
    </div>
    <!-- 右侧注册表单区 -->
    <div class="auth-form-area">
      <div class="form-wrapper">
        <div class="form-header">
          <h2>创建账户</h2>
          <p>注册一个新账户以开始使用系统</p>
        </div>
        <el-form ref="formRef" :model="form" :rules="rules" @keyup.enter="handleRegister" hide-required-asterisk>
          <div class="field-label">用户名</div>
          <el-form-item prop="username">
            <el-input
              v-model="form.username"
              placeholder="设置3-20个字符的用户名"
              size="large"
              :prefix-icon="User"
            />
          </el-form-item>
          <div class="field-label">密码</div>
          <el-form-item prop="password">
            <el-input
              v-model="form.password"
              type="password"
              placeholder="设置至少6位的密码"
              size="large"
              show-password
              :prefix-icon="Lock"
            />
          </el-form-item>
          <div class="field-label">确认密码</div>
          <el-form-item prop="confirmPassword">
            <el-input
              v-model="form.confirmPassword"
              type="password"
              placeholder="请再次输入密码"
              size="large"
              show-password
              :prefix-icon="Lock"
            />
          </el-form-item>
          <el-form-item style="margin-top: 8px">
            <el-button type="primary" size="large" :loading="loading" class="submit-btn" @click="handleRegister">
              注 册
            </el-button>
          </el-form-item>
        </el-form>
        <div class="form-footer">
          <span class="footer-text">已有账号？</span>
          <router-link to="/login" class="footer-link">返回登录</router-link>
        </div>
      </div>
      <div class="copyright">© 2026 车企客户流失预测系统</div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'
import request from '@/utils/request'

const router = useRouter()
const formRef = ref(null)
const loading = ref(false)

const form = ref({ username: '', password: '', confirmPassword: '' })

const validateConfirm = (rule, value, callback) => {
  if (value !== form.value.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度为3-20个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 20, message: '密码长度为6-20个字符', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请再次确认密码', trigger: 'blur' },
    { validator: validateConfirm, trigger: 'blur' }
  ]
}

const handleRegister = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  loading.value = true
  try {
    await request.post('/api/auth/register', {
      username: form.value.username,
      password: form.value.password
    })
    ElMessage.success('注册成功，请登录')
    router.push('/login')
  } catch (e) {
    /* 错误已在拦截器中处理 */
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-page {
  width: 100%;
  height: 100vh;
  display: flex;
  overflow: hidden;
}

/* ========== 左侧品牌区 ========== */
.auth-brand {
  flex: 1;
  position: relative;
  background: url('@/assets/login-bg.jpg') center/cover no-repeat;
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 0;
}
.brand-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(160deg, rgba(10, 25, 41, 0.55) 0%, rgba(27, 58, 92, 0.45) 100%);
}
.brand-content {
  position: relative;
  z-index: 1;
  padding: 0 60px;
  max-width: 520px;
}
.brand-logo {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 32px;
}
.logo-icon {
  width: 36px;
  height: 36px;
}
.brand-name {
  font-size: 16px;
  font-weight: 600;
  color: rgba(255, 255, 255, 0.85);
  letter-spacing: 2px;
  text-transform: uppercase;
}
.brand-title {
  font-size: 32px;
  font-weight: 700;
  color: #fff;
  line-height: 1.3;
  margin-bottom: 16px;
}
.brand-desc {
  font-size: 15px;
  color: rgba(255, 255, 255, 0.7);
  line-height: 1.7;
  margin-bottom: 36px;
}
.brand-features {
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.feature-item {
  display: flex;
  align-items: center;
  gap: 12px;
  color: rgba(255, 255, 255, 0.8);
  font-size: 14px;
}
.feature-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #4ecdc4;
  flex-shrink: 0;
  box-shadow: 0 0 8px rgba(78, 205, 196, 0.6);
}

/* ========== 右侧表单区 ========== */
.auth-form-area {
  width: 480px;
  flex-shrink: 0;
  background: #fff;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
  position: relative;
}
.form-wrapper {
  width: 100%;
  max-width: 360px;
}
.form-header {
  margin-bottom: 32px;
}
.form-header h2 {
  font-size: 26px;
  font-weight: 700;
  color: #1a2332;
  margin-bottom: 8px;
}
.form-header p {
  font-size: 14px;
  color: #8c939d;
}
.field-label {
  font-size: 13px;
  font-weight: 500;
  color: #4a5568;
  margin-bottom: 6px;
}
.submit-btn {
  width: 100%;
  height: 44px;
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 4px;
  background: #1a2e44;
  border-color: #1a2e44;
  border-radius: 8px;
  transition: all 0.25s;
}
.submit-btn:hover,
.submit-btn:focus {
  background: #243d58;
  border-color: #243d58;
}
.form-footer {
  text-align: center;
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid #f0f0f0;
}
.footer-text {
  font-size: 13px;
  color: #8c939d;
}
.footer-link {
  font-size: 13px;
  color: #2B8E9E;
  text-decoration: none;
  font-weight: 500;
  margin-left: 4px;
}
.footer-link:hover {
  color: #1B3A5C;
  text-decoration: underline;
}
.copyright {
  position: absolute;
  bottom: 24px;
  font-size: 12px;
  color: #c0c4cc;
}

/* ========== 输入框美化 ========== */
:deep(.el-input__wrapper) {
  border-radius: 8px;
  box-shadow: 0 0 0 1px #dcdfe6 inset;
  padding: 2px 12px;
  transition: box-shadow 0.2s;
}
:deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 1px #a0aec0 inset;
}
:deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 1.5px #1a2e44 inset !important;
}
:deep(.el-input__prefix) {
  color: #a0aec0;
}
:deep(.el-form-item) {
  margin-bottom: 18px;
}

/* ========== 响应式：小屏隐藏左侧 ========== */
@media (max-width: 900px) {
  .auth-brand {
    display: none;
  }
  .auth-form-area {
    width: 100%;
  }
}
</style>
