<template>
  <div class="app-login">
    <!-- ===== 动态渐变背景 ===== -->
    <div class="app-login__bg">
      <div class="app-login__bg-gradient"></div>
      <div class="app-login__bg-orb app-login__bg-orb--1"></div>
      <div class="app-login__bg-orb app-login__bg-orb--2"></div>
      <div class="app-login__bg-orb app-login__bg-orb--3"></div>
      <div class="app-login__bg-grid"></div>
      <div class="app-login__particles">
        <div
          v-for="i in 30"
          :key="i"
          class="app-login__particle"
          :style="getParticleStyle(i)"
        ></div>
      </div>
    </div>

    <!-- ===== 主容器 ===== -->
    <div class="app-login__container" :class="{ 'app-login__container--shifted': showWechatQr }">
      <!-- ===== 左侧品牌区 ===== -->
      <div class="app-login__brand">
        <transition name="brand-fade" appear>
          <div class="app-login__brand-inner">
            <div class="app-login__logo">
              <div class="app-login__logo-icon">
                <span class="app-login__logo-emoji">🧠</span>
              </div>
              <div class="app-login__logo-text">
                <h1>MEmoAdapt</h1>
                <p>多模态情绪感知与自适应交互平台</p>
              </div>
            </div>

            <p class="app-login__slogan">
              通过面部表情、语音和文本，<br />实时理解您的情绪状态
            </p>

            <div class="app-login__features">
              <div
                class="app-login__feature-card"
                v-for="(card, idx) in featureCards"
                :key="idx"
                :style="{ animationDelay: card.delay }"
              >
                <div class="app-login__feature-icon" :style="{ background: card.color }">
                  <el-icon :size="22"><component :is="card.icon" /></el-icon>
                </div>
                <div class="app-login__feature-info">
                  <strong>{{ card.title }}</strong>
                  <span>{{ card.desc }}</span>
                </div>
              </div>
            </div>
          </div>
        </transition>
      </div>

      <!-- ===== 右侧认证卡片 ===== -->
      <div class="app-login__card-wrap">
        <transition name="card-enter" appear>
          <div class="app-login__card">
            <!-- 头部 -->
            <div class="app-login__card-header">
              <h2>{{ isLogin ? '欢迎回来' : '创建账号' }}</h2>
              <p>{{ isLogin ? '选择登录方式继续使用 MEmoAdapt' : '注册后即可体验多模态情绪分析' }}</p>
            </div>

            <!-- ===== 登录模式：三个标签页切换 ===== -->
            <template v-if="isLogin">
              <div class="app-login__tabs">
                <button
                  v-for="tab in loginTabs"
                  :key="tab.key"
                  class="app-login__tab-btn"
                  :class="{ active: loginTab === tab.key }"
                  @click="loginTab = tab.key"
                >
                  <el-icon v-if="tab.icon"><component :is="tab.icon" /></el-icon>
                  <span>{{ tab.label }}</span>
                </button>
              </div>

              <!-- Tab 1: 账号密码登录 -->
              <div v-show="loginTab === 'password'" class="app-login__tab-body">
                <el-form
                  ref="pwdFormRef"
                  :model="pwdForm"
                  :rules="pwdRules"
                  label-position="top"
                  @submit.prevent="handlePwdLogin"
                >
                  <el-form-item label="邮箱 / 用户名" prop="account">
                    <el-input
                      v-model="pwdForm.account"
                      placeholder="请输入邮箱或用户名"
                      size="large"
                      clearable
                    >
                      <template #prefix>
                        <el-icon><Message /></el-icon>
                      </template>
                    </el-input>
                  </el-form-item>

                  <el-form-item label="密码" prop="password">
                    <el-input
                      v-model="pwdForm.password"
                      type="password"
                      placeholder="请输入密码"
                      size="large"
                      show-password
                      clearable
                    >
                      <template #prefix>
                        <el-icon><Lock /></el-icon>
                      </template>
                    </el-input>
                  </el-form-item>

                  <div class="app-login__form-options">
                    <el-checkbox v-model="rememberMe">记住我</el-checkbox>
                    <el-button text type="primary" size="small" @click="handleForgotPwd">
                      忘记密码?
                    </el-button>
                  </div>

                  <el-button
                    native-type="submit"
                    :loading="loading"
                    class="app-login__btn app-login__btn--gradient"
                    size="large"
                    round
                  >
                    登 录
                  </el-button>
                </el-form>
              </div>

              <!-- Tab 2: 手机验证码登录 -->
              <div v-show="loginTab === 'phone'" class="app-login__tab-body">
                <el-form
                  ref="phoneFormRef"
                  :model="phoneForm"
                  :rules="phoneRules"
                  label-position="top"
                  @submit.prevent="handlePhoneLogin"
                >
                  <el-form-item label="手机号码" prop="phone">
                    <div class="app-login__phone-group">
                      <el-select
                        v-model="phoneForm.countryCode"
                        class="app-login__country-code"
                        size="large"
                      >
                        <el-option label="+86 中国" value="+86" />
                        <el-option label="+852 香港" value="+852" />
                        <el-option label="+853 澳门" value="+853" />
                        <el-option label="+886 台湾" value="+886" />
                        <el-option label="+1 美国" value="+1" />
                        <el-option label="+81 日本" value="+81" />
                        <el-option label="+82 韩国" value="+82" />
                      </el-select>
                      <el-input
                        v-model="phoneForm.phone"
                        placeholder="请输入手机号"
                        size="large"
                        maxlength="11"
                        clearable
                      >
                        <template #prefix>
                          <el-icon><Iphone /></el-icon>
                        </template>
                      </el-input>
                    </div>
                  </el-form-item>

                  <el-form-item label="验证码" prop="code">
                    <div class="app-login__sms-group">
                      <div class="app-login__code-boxes">
                        <input
                          v-for="(_, idx) in 6"
                          :key="idx"
                          :ref="(el) => { if (el) codeInputs[idx] = el as HTMLInputElement }"
                          v-model="codeDigits[idx]"
                          type="text"
                          maxlength="1"
                          class="app-login__code-input"
                          :class="{ filled: codeDigits[idx] }"
                          @input="onCodeInput(idx, $event)"
                          @keydown.delete="onCodeDelete(idx)"
                          @paste.prevent="onCodePaste"
                        />
                      </div>
                      <el-button
                        type="primary"
                        size="large"
                        :disabled="smsCountdown > 0 || phoneForm.phone.length < 11"
                        class="app-login__sms-btn"
                        @click="sendSmsCode"
                      >
                        {{ smsCountdown > 0 ? `${smsCountdown}s` : '发送验证码' }}
                      </el-button>
                    </div>
                  </el-form-item>

                  <el-button
                    native-type="submit"
                    :loading="loading"
                    class="app-login__btn app-login__btn--gradient"
                    size="large"
                    round
                  >
                    登 录
                  </el-button>
                </el-form>
              </div>

              <!-- Tab 3: 微信扫码登录 -->
              <div v-show="loginTab === 'wechat'" class="app-login__tab-body">
                <div class="app-login__wechat">
                  <div class="app-login__phone-mock">
                    <div class="app-login__phone-notch"></div>
                    <div class="app-login__phone-screen">
                      <div class="app-login__qr-label">扫一扫</div>
                      <div class="app-login__qr-code" ref="qrCodeRef">
                        <div
                          v-for="(row, ri) in qrMatrix"
                          :key="ri"
                          class="app-login__qr-row"
                        >
                          <div
                            v-for="(cell, ci) in row"
                            :key="ci"
                            class="app-login__qr-cell"
                            :class="{ active: cell === 1 }"
                          ></div>
                        </div>
                      </div>
                      <div class="app-login__qr-tip">
                        {{ wechatScanned ? '✓ 扫码成功，正在登录...' : '打开微信扫一扫' }}
                      </div>
                    </div>
                    <div class="app-login__phone-home"></div>
                  </div>
                  <div class="app-login__wechat-actions">
                    <el-button
                      text
                      type="primary"
                      size="small"
                      :icon="'Refresh'"
                      @click="refreshQrCode"
                    >
                      刷新二维码
                    </el-button>
                  </div>
                  <p class="app-login__wechat-hint">使用微信扫码登录</p>
                </div>
              </div>
            </template>

            <!-- ===== 注册模式 ===== -->
            <template v-else>
              <div class="app-login__register">
                <el-form
                  ref="regFormRef"
                  :model="regForm"
                  :rules="regRules"
                  label-position="top"
                  @submit.prevent="handleRegister"
                >
                  <el-form-item label="用户名" prop="username">
                    <el-input
                      v-model="regForm.username"
                      placeholder="3-20位字符"
                      size="large"
                      clearable
                    >
                      <template #prefix>
                        <el-icon><User /></el-icon>
                      </template>
                    </el-input>
                  </el-form-item>

                  <el-form-item label="邮箱" prop="email">
                    <el-input
                      v-model="regForm.email"
                      placeholder="请输入邮箱地址"
                      size="large"
                      clearable
                    >
                      <template #prefix>
                        <el-icon><Message /></el-icon>
                      </template>
                    </el-input>
                  </el-form-item>

                  <el-form-item label="密码" prop="password">
                    <el-input
                      v-model="regForm.password"
                      type="password"
                      placeholder="至少6位密码"
                      size="large"
                      show-password
                      clearable
                    >
                      <template #prefix>
                        <el-icon><Lock /></el-icon>
                      </template>
                    </el-input>
                  </el-form-item>

                  <el-form-item label="确认密码" prop="confirmPassword">
                    <el-input
                      v-model="regForm.confirmPassword"
                      type="password"
                      placeholder="请再次输入密码"
                      size="large"
                      show-password
                      clearable
                    >
                      <template #prefix>
                        <el-icon><Lock /></el-icon>
                      </template>
                    </el-input>
                  </el-form-item>

                  <el-form-item prop="agree">
                    <el-checkbox v-model="regForm.agree">
                      我已阅读并同意
                      <el-button text type="primary" size="small" @click="handleTerms">
                        《服务条款与隐私政策》
                      </el-button>
                    </el-checkbox>
                  </el-form-item>

                  <el-button
                    native-type="submit"
                    :loading="loading"
                    class="app-login__btn app-login__btn--gradient"
                    size="large"
                    round
                  >
                    注 册
                  </el-button>
                </el-form>
              </div>
            </template>

            <!-- ===== 社交登录 ===== -->
            <template v-if="isLogin">
              <div class="app-login__divider">
                <span>或使用第三方登录</span>
              </div>
              <div class="app-login__social">
                <button
                  v-for="s in socialList"
                  :key="s.name"
                  class="app-login__social-btn"
                  :style="{ '--social-color': s.color, '--social-bg': s.bg }"
                  :title="s.name"
                  @click="handleSocial(s.name)"
                >
                  <span v-html="s.icon"></span>
                </button>
              </div>
            </template>

            <!-- ===== 切换登录/注册 ===== -->
            <div class="app-login__switch">
              <span>{{ isLogin ? '还没有账号?' : '已有账号?' }}</span>
              <el-button text type="primary" @click="toggleMode">
                {{ isLogin ? '切换至注册' : '切换至登录' }}
              </el-button>
            </div>

            <!-- ===== 错误提示 ===== -->
            <transition name="shake">
              <div v-if="errorMsg" class="app-login__error">
                <el-icon><WarningFilled /></el-icon>
                <span>{{ errorMsg }}</span>
              </div>
            </transition>
          </div>
        </transition>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/stores/user'
import {
  User, Message, Lock, Iphone, Camera, Microphone,
  EditPen, WarningFilled, Refresh, ChatLineSquare,
  ChatDotSquare, Promotion, Monitor, Chrome
} from '@element-plus/icons-vue'
import type { FormInstance, FormRules } from 'element-plus'

// ===== Store =====
const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const loading = computed(() => userStore.loading)
const errorMsg = ref('')

// ===== 状态 =====
const isLogin = ref(true)
const rememberMe = ref(true)
const loginTab = ref<'password' | 'phone' | 'wechat'>('password')
const smsCountdown = ref(0)
let smsTimer: ReturnType<typeof setInterval> | null = null

// ===== 微信扫码 =====
const showWechatQr = ref(false)
const wechatScanned = ref(false)
const qrMatrix = ref<number[][]>([])
let wechatTimer: ReturnType<typeof setTimeout> | null = null

function generateQrMatrix(): number[][] {
  const size = 8
  const matrix: number[][] = []
  for (let r = 0; r < size; r++) {
    const row: number[] = []
    for (let c = 0; c < size; c++) {
      // 边框为黑色，内部随机
      if (r === 0 || r === size - 1 || c === 0 || c === size - 1) {
        row.push(1)
      } else {
        row.push(Math.random() > 0.5 ? 1 : 0)
      }
    }
    matrix.push(row)
  }
  // 三个定位图案
  for (let r = 1; r <= 2; r++) {
    for (let c = 1; c <= 2; c++) {
      matrix[r][c] = 1
      matrix[r][size - 1 - c] = 1
      matrix[size - 1 - r][c] = 1
    }
  }
  return matrix
}

function refreshQrCode() {
  qrMatrix.value = generateQrMatrix()
  wechatScanned.value = false
  if (wechatTimer) clearTimeout(wechatTimer)
  wechatTimer = setTimeout(() => {
    wechatScanned.value = true
    // 模拟自动登录
    setTimeout(() => {
      errorMsg.value = ''
      userStore.error = null
      userStore.loading = true
      setTimeout(() => {
        userStore.loading = false
        const redirect = (route.query.redirect as string) || '/dashboard'
        router.push(redirect)
      }, 800)
    }, 500)
  }, 5000)
}

watch(() => loginTab.value, (tab) => {
  if (tab === 'wechat') {
    showWechatQr.value = true
    refreshQrCode()
  } else {
    showWechatQr.value = false
    if (wechatTimer) clearTimeout(wechatTimer)
    wechatScanned.value = false
  }
})

// ===== 登录标签页 =====
const loginTabs = [
  { key: 'password', label: '账号密码', icon: User },
  { key: 'phone', label: '手机验证码', icon: Iphone },
  { key: 'wechat', label: '微信扫码', icon: ChatLineSquare },
]

// ===== 左侧特性卡片 =====
const featureCards = [
  { title: '面部识别', desc: '表情情绪分析', icon: Camera, color: 'linear-gradient(135deg, #667eea, #764ba2)', delay: '0s' },
  { title: '语音分析', desc: '语调情绪识别', icon: Microphone, color: 'linear-gradient(135deg, #f093fb, #f5576c)', delay: '0.3s' },
  { title: '文本分析', desc: '语义情感理解', icon: EditPen, color: 'linear-gradient(135deg, #4facfe, #00f2fe)', delay: '0.6s' },
]

// ===== 社交登录列表 =====
const socialList = [
  { name: '微信', color: '#07c160', bg: 'rgba(7,193,96,0.12)', icon: '微' },
  { name: 'QQ', color: '#12b7f5', bg: 'rgba(18,183,245,0.12)', icon: 'Q' },
  { name: '微博', color: '#ff8200', bg: 'rgba(255,130,0,0.12)', icon: '博' },
  { name: 'Apple', color: '#333', bg: 'rgba(51,51,51,0.12)', icon: '' },
  { name: 'Google', color: '#ea4335', bg: 'rgba(234,67,53,0.10)', icon: 'G' },
]

function handleSocial(name: string) {
  // 模拟社交登录
  errorMsg.value = `${name} 登录功能开发中...`
  setTimeout(() => { errorMsg.value = '' }, 2000)
}

// ===== 账号密码表单 =====
const pwdFormRef = ref<FormInstance>()
const pwdForm = reactive({
  account: '',
  password: '',
})
const pwdRules: FormRules = {
  account: [
    { required: true, message: '请输入邮箱或用户名', trigger: 'blur' },
    { min: 3, message: '至少3个字符', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' },
  ],
}

async function handlePwdLogin() {
  const valid = await pwdFormRef.value?.validate().catch(() => false)
  if (!valid) return
  errorMsg.value = ''
  userStore.error = null
  try {
    await userStore.login({
      email: pwdForm.account,
      password: pwdForm.password,
      remember: rememberMe.value,
    })
    const redirect = (route.query.redirect as string) || '/dashboard'
    router.push(redirect)
  } catch {
    errorMsg.value = userStore.error || '登录失败，请检查账号密码'
    if (pwdFormRef.value) {
      const el = pwdFormRef.value.$el as HTMLElement
      el.classList.add('shake-anim')
      setTimeout(() => el.classList.remove('shake-anim'), 600)
    }
  }
}

function handleForgotPwd() {
  errorMsg.value = '密码重置功能开发中...'
  setTimeout(() => { errorMsg.value = '' }, 2000)
}

// ===== 手机验证码表单 =====
const phoneFormRef = ref<FormInstance>()
const phoneForm = reactive({
  countryCode: '+86',
  phone: '',
  code: '',
})
const phoneRules: FormRules = {
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^\d{11}$/, message: '请输入11位手机号', trigger: 'blur' },
  ],
}

// 6位验证码输入
const codeInputs = ref<HTMLInputElement[]>([])
const codeDigits = reactive(['', '', '', '', '', ''])

watch(codeDigits, (val) => {
  phoneForm.code = val.join('')
})

function onCodeInput(idx: number, e: Event) {
  const input = e.target as HTMLInputElement
  if (input.value && idx < 5) {
    codeInputs.value[idx + 1]?.focus()
  }
}

function onCodeDelete(idx: number) {
  if (!codeDigits[idx] && idx > 0) {
    codeInputs.value[idx - 1]?.focus()
  }
}

function onCodePaste(e: ClipboardEvent) {
  const text = e.clipboardData?.getData('text') || ''
  const digits = text.replace(/\D/g, '').slice(0, 6).split('')
  digits.forEach((d, i) => {
    if (i < 6) codeDigits[i] = d
  })
  const nextIdx = Math.min(digits.length, 5)
  codeInputs.value[nextIdx]?.focus()
}

function sendSmsCode() {
  if (phoneForm.phone.length < 11 || smsCountdown.value > 0) return
  smsCountdown.value = 60
  smsTimer = setInterval(() => {
    smsCountdown.value--
    if (smsCountdown.value <= 0 && smsTimer) {
      clearInterval(smsTimer)
      smsTimer = null
    }
  }, 1000)
  errorMsg.value = '验证码已发送（模拟）'
  setTimeout(() => { errorMsg.value = '' }, 2000)
}

async function handlePhoneLogin() {
  const valid = await phoneFormRef.value?.validate().catch(() => false)
  if (!valid) return
  if (phoneForm.code.length < 6) {
    errorMsg.value = '请输入完整的6位验证码'
    return
  }
  errorMsg.value = ''
  userStore.error = null
  try {
    await userStore.login({
      phone: phoneForm.countryCode + phoneForm.phone,
      code: phoneForm.code,
    })
    const redirect = (route.query.redirect as string) || '/dashboard'
    router.push(redirect)
  } catch {
    errorMsg.value = userStore.error || '登录失败'
  }
}

// ===== 注册表单 =====
const regFormRef = ref<FormInstance>()
const regForm = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
  agree: false,
})
const regRules: FormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名3-20个字符', trigger: 'blur' },
    { pattern: /^[a-zA-Z0-9_\u4e00-\u9fa5]+$/, message: '用户名含非法字符', trigger: 'blur' },
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '邮箱格式无效', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' },
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    {
      validator: (_, value, callback) => {
        if (value !== regForm.password) {
          callback(new Error('两次密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur',
    },
  ],
  agree: [
    { required: true, message: '请阅读并同意服务条款', trigger: 'change', type: 'boolean' as any },
  ],
}

async function handleRegister() {
  const valid = await regFormRef.value?.validate().catch(() => false)
  if (!valid) return
  errorMsg.value = ''
  userStore.error = null
  try {
    await userStore.register({
      username: regForm.username,
      email: regForm.email,
      password: regForm.password,
    })
    const redirect = (route.query.redirect as string) || '/dashboard'
    router.push(redirect)
  } catch {
    errorMsg.value = userStore.error || '注册失败'
  }
}

function handleTerms() {
  errorMsg.value = '服务条款页面开发中...'
  setTimeout(() => { errorMsg.value = '' }, 2000)
}

// ===== 切换模式 =====
function toggleMode() {
  isLogin.value = !isLogin.value
  errorMsg.value = ''
  userStore.error = null
  loginTab.value = 'password'
  // 重置所有表单
  pwdFormRef.value?.resetFields()
  phoneFormRef.value?.resetFields()
  regFormRef.value?.resetFields()
  codeDigits.fill('')
}

// ===== 粒子效果 =====
function getParticleStyle(i: number): Record<string, string> {
  const left = Math.random() * 100
  const size = 2 + Math.random() * 4
  const delay = Math.random() * 8
  const duration = 8 + Math.random() * 12
  const opacity = 0.15 + Math.random() * 0.35
  return {
    left: `${left}%`,
    width: `${size}px`,
    height: `${size}px`,
    animationDelay: `${delay}s`,
    animationDuration: `${duration}s`,
    opacity,
  }
}

// ===== 生命周期 =====
onMounted(() => {
  // 从store获取记住状态
  if (userStore.lastAccount) {
    pwdForm.account = userStore.lastAccount
  }
})

onUnmounted(() => {
  if (smsTimer) clearInterval(smsTimer)
  if (wechatTimer) clearTimeout(wechatTimer)
})
</script>

<style lang="scss" scoped>
// ========================================
//  VARIABLES
// ========================================
$primary: #667eea;
$secondary: #764ba2;
$accent: #a29bfe;
$dark: #0d0d1a;
$card-bg: rgba(255, 255, 255, 0.96);
$text-primary: #1a1a2e;
$text-secondary: #6b6b8a;
$text-muted: #8a8aaa;
$radius: 20px;
$radius-sm: 12px;
$shadow-card: 0 24px 80px rgba(0, 0, 0, 0.25);
$shadow-glow: 0 8px 32px rgba(102, 126, 234, 0.3);

// ========================================
//  BASE
// ========================================
.app-login {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
  background: $dark;
  padding: 24px;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Noto Sans SC', sans-serif;
}

// ========================================
//  BACKGROUND
// ========================================
.app-login__bg {
  position: fixed;
  inset: 0;
  z-index: 0;
  overflow: hidden;
}

.app-login__bg-gradient {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    -45deg,
    #0d0d1a 0%,
    #1a1a3e 25%,
    #0d0d2a 50%,
    #1a0d2e 75%,
    #0d0d1a 100%
  );
  background-size: 400% 400%;
  animation: gradientShift 15s ease infinite;
}

.app-login__bg-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(100px);
  opacity: 0.25;
  animation: orbFloat 12s ease-in-out infinite;

  &--1 {
    width: 700px;
    height: 700px;
    background: $primary;
    top: -250px;
    right: -200px;
    animation-delay: 0s;
  }
  &--2 {
    width: 550px;
    height: 550px;
    background: $secondary;
    bottom: -200px;
    left: -150px;
    animation-delay: -4s;
  }
  &--3 {
    width: 400px;
    height: 400px;
    background: $accent;
    top: 40%;
    left: 50%;
    transform: translate(-50%, -50%);
    animation-delay: -8s;
    opacity: 0.15;
  }
}

.app-login__bg-grid {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(255, 255, 255, 0.025) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.025) 1px, transparent 1px);
  background-size: 50px 50px;
  mask-image: radial-gradient(ellipse at center, black 30%, transparent 70%);
  -webkit-mask-image: radial-gradient(ellipse at center, black 30%, transparent 70%);
}

// ===== 粒子 =====
.app-login__particles {
  position: absolute;
  inset: 0;
  pointer-events: none;
}

.app-login__particle {
  position: absolute;
  bottom: -10px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.4);
  animation: particleRise linear infinite;
}

// ========================================
//  CONTAINER
// ========================================
.app-login__container {
  position: relative;
  z-index: 1;
  display: flex;
  gap: 64px;
  align-items: center;
  max-width: 1100px;
  width: 100%;
  transition: all 0.4s ease;
}

// ========================================
//  BRAND SECTION (LEFT)
// ========================================
.app-login__brand {
  flex: 1;
  color: #fff;
  padding: 20px 0;
}

.app-login__brand-inner {
  max-width: 420px;
}

.app-login__logo {
  display: flex;
  align-items: center;
  gap: 18px;
  margin-bottom: 28px;
}

.app-login__logo-icon {
  width: 60px;
  height: 60px;
  border-radius: 18px;
  background: linear-gradient(135deg, $primary, $secondary);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: $shadow-glow;
  flex-shrink: 0;
}

.app-login__logo-emoji {
  font-size: 1.8rem;
  line-height: 1;
}

.app-login__logo-text {
  h1 {
    font-size: 2rem;
    font-weight: 800;
    background: linear-gradient(135deg, $primary, $accent);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -0.5px;
  }
  p {
    font-size: 0.85rem;
    color: rgba(255, 255, 255, 0.55);
    margin-top: 2px;
    letter-spacing: 0.5px;
  }
}

.app-login__slogan {
  font-size: 1.05rem;
  line-height: 1.8;
  color: rgba(255, 255, 255, 0.65);
  margin-bottom: 44px;
  padding-left: 2px;
  border-left: 3px solid $primary;
  padding-left: 16px;
}

// ===== 特性卡片 =====
.app-login__features {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.app-login__feature-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
  border-radius: $radius-sm;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(10px);
  transition: all 0.35s ease;
  animation: cardFloat 4s ease-in-out infinite;
  cursor: default;

  &:hover {
    background: rgba(255, 255, 255, 0.1);
    border-color: rgba(102, 126, 234, 0.3);
    transform: translateX(8px);
  }
}

.app-login__feature-icon {
  width: 44px;
  height: 44px;
  border-radius: $radius-sm;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  color: #fff;
}

.app-login__feature-info {
  display: flex;
  flex-direction: column;

  strong {
    font-size: 0.95rem;
    font-weight: 600;
    color: rgba(255, 255, 255, 0.9);
  }
  span {
    font-size: 0.78rem;
    color: rgba(255, 255, 255, 0.5);
    margin-top: 2px;
  }
}

// ========================================
//  CARD (RIGHT)
// ========================================
.app-login__card-wrap {
  flex: 0 0 420px;
  position: relative;
}

.app-login__card {
  background: $card-bg;
  backdrop-filter: blur(30px);
  border-radius: $radius * 1.2;
  padding: 40px 36px;
  box-shadow: $shadow-card;
  width: 100%;
  border: 1px solid rgba(255, 255, 255, 0.5);
  animation: fadeInUp 0.7s ease both;
}

.app-login__card-header {
  margin-bottom: 28px;
  text-align: center;

  h2 {
    font-size: 1.5rem;
    font-weight: 700;
    color: $text-primary;
    margin-bottom: 6px;
  }
  p {
    font-size: 0.88rem;
    color: $text-secondary;
  }
}

// ========================================
//  TABS
// ========================================
.app-login__tabs {
  display: flex;
  gap: 4px;
  margin-bottom: 24px;
  padding: 4px;
  background: #f0f0f8;
  border-radius: $radius-sm;
}

.app-login__tab-btn {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 10px 8px;
  border: none;
  border-radius: 10px;
  background: transparent;
  color: $text-secondary;
  font-size: 0.82rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;

  .el-icon {
    font-size: 1rem;
  }

  &:hover {
    color: $text-primary;
    background: rgba(102, 126, 234, 0.06);
  }

  &.active {
    background: #fff;
    color: $primary;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
    font-weight: 600;
  }
}

.app-login__tab-body {
  animation: fadeInUp 0.35s ease both;
}

// ========================================
//  FORM ELEMENTS
// ========================================
.app-login__form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 22px;
  font-size: 0.85rem;
}

// ===== 主按钮 =====
.app-login__btn {
  width: 100%;
  height: 48px;
  font-size: 1rem;
  font-weight: 600;
  letter-spacing: 2px;
  border: none;
  transition: all 0.3s ease;

  &--gradient {
    background: linear-gradient(135deg, $primary 0%, $secondary 100%);
    color: #fff;
    box-shadow: 0 8px 24px rgba(102, 126, 234, 0.35);

    &:hover {
      transform: translateY(-2px);
      box-shadow: 0 12px 36px rgba(102, 126, 234, 0.5);
    }

    &:active {
      transform: translateY(0);
    }

    &.is-loading {
      box-shadow: 0 4px 16px rgba(102, 126, 234, 0.25);
    }
  }
}

// ===== Input 全局样式 =====
:deep(.el-form-item) {
  margin-bottom: 20px;
}

:deep(.el-form-item__label) {
  font-weight: 600;
  font-size: 0.85rem;
  color: $text-primary;
  padding-bottom: 6px;
}

:deep(.el-input__wrapper) {
  border-radius: $radius-sm;
  padding: 4px 16px;
  box-shadow: 0 0 0 1px #e8e8f0 inset;
  transition: all 0.3s ease;
  background: #fafafe;

  &:hover {
    box-shadow: 0 0 0 1px $primary inset;
  }
}

:deep(.el-input.is-focus .el-input__wrapper) {
  box-shadow: 0 0 0 2px $primary inset, 0 0 0 4px rgba(102, 126, 234, 0.1);
  background: #fff;
}

:deep(.el-input__prefix-inner) {
  color: $text-muted;
}

:deep(.el-input.is-focus .el-input__prefix-inner) {
  color: $primary;
}

// ========================================
//  PHONE / SMS
// ========================================
.app-login__phone-group {
  display: flex;
  gap: 8px;

  :deep(.el-select) {
    width: 130px;
    flex-shrink: 0;
  }

  :deep(.el-input) {
    flex: 1;
  }
}

.app-login__sms-group {
  display: flex;
  flex-direction: column;
  gap: 12px;
  width: 100%;
}

// ===== 6位验证码输入框 =====
.app-login__code-boxes {
  display: flex;
  gap: 8px;
  justify-content: center;
}

.app-login__code-input {
  width: 44px;
  height: 52px;
  text-align: center;
  font-size: 1.3rem;
  font-weight: 700;
  border: 2px solid #e0e0ec;
  border-radius: $radius-sm;
  outline: none;
  transition: all 0.25s ease;
  background: #fafafe;
  color: $text-primary;
  caret-color: $primary;

  &:focus {
    border-color: $primary;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.15);
    background: #fff;
  }

  &.filled {
    border-color: $primary;
    background: rgba(102, 126, 234, 0.05);
  }
}

.app-login__sms-btn {
  width: 100%;
  height: 44px;
  font-size: 0.9rem;
  border-radius: $radius-sm;
  transition: all 0.3s ease;

  &:hover:not(:disabled) {
    transform: translateY(-1px);
    box-shadow: 0 4px 16px rgba(102, 126, 234, 0.3);
  }
}

// ========================================
//  WECHAT LOGIN
// ========================================
.app-login__wechat {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  padding: 10px 0;
}

.app-login__phone-mock {
  width: 180px;
  background: #1a1a2e;
  border-radius: 24px;
  padding: 10px 8px;
  box-shadow:
    0 8px 40px rgba(0, 0, 0, 0.3),
    inset 0 0 0 2px #333;
  position: relative;
}

.app-login__phone-notch {
  width: 60px;
  height: 6px;
  background: #333;
  border-radius: 3px;
  margin: 0 auto 8px;
}

.app-login__phone-screen {
  background: #fff;
  border-radius: 14px;
  padding: 12px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  min-height: 180px;
  justify-content: center;
}

.app-login__qr-label {
  font-size: 0.75rem;
  color: #666;
  font-weight: 600;
  letter-spacing: 2px;
}

.app-login__qr-code {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 6px;
  background: #fff;
  border: 1px solid #eee;
  border-radius: 6px;
}

.app-login__qr-row {
  display: flex;
  gap: 2px;
}

.app-login__qr-cell {
  width: 10px;
  height: 10px;
  border-radius: 1px;
  background: #fff;
  transition: background 0.3s;

  &.active {
    background: #1a1a2e;
  }
}

.app-login__qr-tip {
  font-size: 0.7rem;
  color: #07c160;
  font-weight: 600;
  text-align: center;
  min-height: 1.2em;
}

.app-login__phone-home {
  width: 30px;
  height: 4px;
  background: #444;
  border-radius: 2px;
  margin: 8px auto 0;
}

.app-login__wechat-actions {
  display: flex;
  gap: 12px;
}

.app-login__wechat-hint {
  font-size: 0.85rem;
  color: $text-secondary;
  text-align: center;
}

// ========================================
//  DIVIDER
// ========================================
.app-login__divider {
  display: flex;
  align-items: center;
  gap: 16px;
  margin: 22px 0 18px;

  &::before,
  &::after {
    content: '';
    flex: 1;
    height: 1px;
    background: linear-gradient(to right, transparent, #e0e0ec, transparent);
  }

  span {
    font-size: 0.78rem;
    color: $text-muted;
    white-space: nowrap;
  }
}

// ========================================
//  SOCIAL BUTTONS
// ========================================
.app-login__social {
  display: flex;
  justify-content: center;
  gap: 14px;
  margin-bottom: 22px;
}

.app-login__social-btn {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  border: 1px solid #eee;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1rem;
  font-weight: 700;
  color: var(--social-color);
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;

  &:hover {
    background: var(--social-bg);
    border-color: var(--social-color);
    transform: translateY(-3px) scale(1.05);
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.1);
  }

  &:active {
    transform: translateY(0) scale(0.98);
  }

  span {
    line-height: 1;
  }
}

// ========================================
//  SWITCH
// ========================================
.app-login__switch {
  text-align: center;
  font-size: 0.88rem;
  color: $text-secondary;

  .el-button {
    font-weight: 600;
    font-size: 0.88rem;
  }
}

// ========================================
//  ERROR
// ========================================
.app-login__error {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 16px;
  padding: 12px 16px;
  border-radius: $radius-sm;
  background: rgba(255, 77, 77, 0.08);
  border: 1px solid rgba(255, 77, 77, 0.2);
  color: #e74c3c;
  font-size: 0.85rem;
  font-weight: 500;
}

// ========================================
//  ANIMATIONS
// ========================================
@keyframes gradientShift {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

@keyframes orbFloat {
  0%, 100% { transform: translate(0, 0) scale(1); }
  33% { transform: translate(40px, -40px) scale(1.08); }
  66% { transform: translate(-30px, 30px) scale(0.92); }
}

@keyframes particleRise {
  0% {
    transform: translateY(0) rotate(0deg);
    opacity: 0;
  }
  10% { opacity: var(--opacity, 0.3); }
  90% { opacity: var(--opacity, 0.3); }
  100% {
    transform: translateY(-100vh) rotate(720deg);
    opacity: 0;
  }
}

@keyframes cardFloat {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

// ===== Transition classes =====
.brand-fade-enter-active {
  transition: all 0.8s ease 0.1s;
}
.brand-fade-enter-from {
  opacity: 0;
  transform: translateX(-40px);
}

.card-enter-enter-active {
  transition: all 0.7s ease 0.2s;
}
.card-enter-enter-from {
  opacity: 0;
  transform: translateX(40px);
}

.shake-enter-active,
.shake-leave-active {
  transition: all 0.4s ease;
}
.shake-enter-from,
.shake-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

// ===== Shake animation for error =====
:deep(.shake-anim) {
  animation: shakeError 0.5s ease;
}

@keyframes shakeError {
  0%, 100% { transform: translateX(0); }
  10%, 50%, 90% { transform: translateX(-6px); }
  30%, 70% { transform: translateX(6px); }
}

// ========================================
//  RESPONSIVE
// ========================================
@media (max-width: 1024px) {
  .app-login__container {
    gap: 40px;
  }
  .app-login__card-wrap {
    flex: 0 0 380px;
  }
}

@media (max-width: 820px) {
  .app-login__brand {
    display: none;
  }
  .app-login__container {
    justify-content: center;
  }
  .app-login__card-wrap {
    flex: 0 0 100%;
    max-width: 440px;
  }
  .app-login__card {
    padding: 32px 28px;
  }
}

@media (max-width: 480px) {
  .app-login {
    padding: 12px;
  }
  .app-login__card {
    padding: 24px 18px;
    border-radius: 16px;
  }
  .app-login__card-header h2 {
    font-size: 1.25rem;
  }
  .app-login__tab-btn {
    font-size: 0.75rem;
    padding: 8px 4px;
    gap: 4px;

    .el-icon { display: none; }
  }
  .app-login__phone-group {
    flex-direction: column;
    :deep(.el-select) { width: 100%; }
  }
  .app-login__code-input {
    width: 38px;
    height: 46px;
    font-size: 1.1rem;
  }
  .app-login__social-btn {
    width: 38px;
    height: 38px;
    font-size: 0.85rem;
  }
  .app-login__features {
    display: none;
  }
}
</style>
