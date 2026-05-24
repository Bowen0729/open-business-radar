<template>
  <div class="intelligence-page">
    <Header :last-updated="lastUpdated" :show-nav="false" />
    
    <div class="container">
      <el-alert
        v-if="error"
        title="加载失败"
        type="error"
        :description="error"
        show-icon
        :closable="false"
        class="error-alert"
      />
      
      <el-skeleton v-if="loading" :rows="10" animated />
      
      <template v-else>
        <section class="section">
          <div class="section-header">
            <h2 class="section-title">行业情报</h2>
            <div class="action-buttons">
              <el-button 
                type="primary" 
                @click="handleGenerateAI"
                :loading="isGeneratingAI"
                :disabled="isGeneratingAI || isGeneratingIndustrial"
              >
                <el-icon><Cpu /></el-icon>
                {{ isGeneratingAI ? '生成中...' : '生成AI情报' }}
              </el-button>
              <el-button 
                type="success" 
                @click="handleGenerateIndustrial"
                :loading="isGeneratingIndustrial"
                :disabled="isGeneratingAI || isGeneratingIndustrial"
              >
                <el-icon><Setting /></el-icon>
                {{ isGeneratingIndustrial ? '生成中...' : '生成工业情报' }}
              </el-button>
              <el-button 
                type="danger" 
                @click="handleGenerateAIProgramming"
                :loading="isGeneratingAIProgramming"
                :disabled="isGeneratingAI || isGeneratingIndustrial || isGeneratingAIProgramming"
              >
                <el-icon><Monitor /></el-icon>
                {{ isGeneratingAIProgramming ? '生成中...' : '生成AI编程情报' }}
              </el-button>
              <el-button 
                type="warning" 
                @click="handleExportMD"
                :disabled="!intelligence.ai_summary && !intelligence.industrial_summary && !intelligence.ai_programming_summary"
              >
                <el-icon><Download /></el-icon>
                导出MD
              </el-button>
              <el-button 
                type="info" 
                @click="showSchedulerDialog = true"
              >
                <el-icon><Timer /></el-icon>
                定时任务
              </el-button>
              <el-button 
                type="default" 
                @click="fetchIntelligence"
                :loading="loading"
              >
                <el-icon><Refresh /></el-icon>
                刷新
              </el-button>
            </div>
          </div>
        </section>
        
        <section class="section">
          <el-tabs v-model="activeTab" type="card">
            <el-tab-pane label="AI情报" name="ai">
              <el-card class="summary-card full-report">
                <template #header>
                  <div class="card-header">
                    <span>📊 每日AI情报简报</span>
                    <el-tag size="small" type="info">{{ intelligence.date || '无数据' }}</el-tag>
                  </div>
                </template>
                <div v-if="intelligence.ai_summary" class="report-content markdown-body" v-html="renderedAISummary"></div>
                <div v-else class="summary-content">
                  暂无情报数据，请点击"生成AI情报"按钮生成AI行业情报简报
                </div>
              </el-card>
            </el-tab-pane>
            
            <el-tab-pane label="科学仪器软件情报" name="industrial">
              <el-card class="summary-card full-report">
                <template #header>
                  <div class="card-header">
                    <span>📊 科学仪器软件 × AI 情报简报</span>
                    <el-tag size="small" type="info">{{ intelligence.date || '无数据' }}</el-tag>
                  </div>
                </template>
                <div v-if="intelligence.industrial_summary" class="report-content markdown-body" v-html="renderedIndustrialSummary"></div>
                <div v-else class="summary-content">
                  暂无情报数据，请点击"生成工业情报"按钮生成科学仪器软件行业情报简报
                </div>
              </el-card>
            </el-tab-pane>

            <el-tab-pane label="AI编程最佳实践" name="ai-programming">
              <el-card class="summary-card full-report">
                <template #header>
                  <div class="card-header">
                    <span>📊 AI编程最佳实践简报</span>
                    <el-tag size="small" type="info">{{ intelligence.date || '无数据' }}</el-tag>
                  </div>
                </template>
                <div v-if="intelligence.ai_programming_summary" class="report-content markdown-body" v-html="renderedAIProgrammingSummary"></div>
                <div v-else class="summary-content">
                  暂无情报数据，请点击"生成AI编程情报"按钮生成AI编程最佳实践简报
                </div>
              </el-card>
            </el-tab-pane>
            
            <el-tab-pane label="月度情报分析" name="monthly">
              <el-card class="summary-card full-report">
                <template #header>
                  <div class="card-header">
                    <span>📈 月度情报综合分析</span>
                    <div class="header-actions">
                      <el-select v-model="selectedMonth" size="small" style="width: 120px; margin-right: 10px;">
                        <el-option 
                          v-for="m in availableMonths" 
                          :key="m" 
                          :label="m" 
                          :value="m" 
                        />
                      </el-select>
                      <el-button 
                        type="primary"
                        size="small"
                        @click="handleGenerateMonthly"
                        :loading="isGeneratingMonthly"
                        style="margin-right: 10px;"
                      >
                        {{ isGeneratingMonthly ? '生成中...' : `生成${selectedMonth || '本月'}分析` }}
                      </el-button>
                      <el-button 
                        type="success" 
                        size="small"
                        @click="handleExportMonthlyMD"
                        :disabled="!monthlyIntelligence.ai_monthly_summary && !monthlyIntelligence.industrial_monthly_summary && !monthlyIntelligence.ai_programming_monthly_summary"
                      >
                        <el-icon><Download /></el-icon>
                        导出MD
                      </el-button>
                    </div>
                  </div>
                </template>
                
                <el-tabs v-model="monthlyActiveTab" type="border-card">
                  <el-tab-pane label="AI领域月度分析" name="ai">
                    <div v-if="monthlyIntelligence.ai_monthly_summary" class="report-content markdown-body" v-html="renderedMonthlyAI"></div>
                    <div v-else class="summary-content">
                      暂无月度分析数据，请选择月份并点击"生成本月分析"按钮
                    </div>
                  </el-tab-pane>
                  <el-tab-pane label="科学仪器软件月度分析" name="industrial">
                    <div v-if="monthlyIntelligence.industrial_monthly_summary" class="report-content markdown-body" v-html="renderedMonthlyIndustrial"></div>
                    <div v-else class="summary-content">
                      暂无月度分析数据，请选择月份并点击"生成本月分析"按钮
                    </div>
                  </el-tab-pane>
                  <el-tab-pane label="AI编程最佳实践月度分析" name="ai-programming">
                    <div v-if="monthlyIntelligence.ai_programming_monthly_summary" class="report-content markdown-body" v-html="renderedMonthlyAIProgramming"></div>
                    <div v-else class="summary-content">
                      暂无月度分析数据，请选择月份并点击"生成本月分析"按钮
                    </div>
                  </el-tab-pane>
                </el-tabs>
              </el-card>
            </el-tab-pane>
          </el-tabs>
        </section>
      </template>
    </div>
    
    <!-- 定时任务配置对话框 -->
    <el-dialog
      v-model="showSchedulerDialog"
      title="定时任务配置"
      width="700px"
      @open="loadTasks"
    >
      <el-tabs v-model="schedulerTab" type="card">
        <el-tab-pane label="邮箱配置" name="email">
          <el-form :model="emailConfig" label-width="120px">
            <el-form-item label="SMTP服务器">
              <el-input 
                v-model="emailConfig.smtpServer" 
                placeholder="例如: smtp.qq.com"
                style="width: 300px"
              />
            </el-form-item>
            <el-form-item label="SMTP端口">
              <el-input 
                v-model.number="emailConfig.smtpPort" 
                placeholder="默认: 587"
                type="number"
                style="width: 100px"
              />
            </el-form-item>
            <el-form-item label="发件人邮箱">
              <el-input 
                v-model="emailConfig.fromEmail" 
                placeholder="发件人邮箱地址"
                style="width: 300px"
              />
            </el-form-item>
            <el-form-item label="SMTP用户名">
              <el-input 
                v-model="emailConfig.smtpUser" 
                placeholder="SMTP登录用户名"
                style="width: 300px"
              />
            </el-form-item>
            <el-form-item label="SMTP密码">
              <el-input 
                v-model="emailConfig.smtpPassword" 
                placeholder="SMTP授权码"
                type="password"
                style="width: 300px"
              />
            </el-form-item>
            <el-form-item label="收件人邮箱">
              <el-input 
                v-model="emailConfig.toEmail" 
                placeholder="接收通知的邮箱地址"
                style="width: 300px"
              />
            </el-form-item>
            <el-form-item>
              <el-checkbox v-model="emailConfig.enabled">启用邮箱通知</el-checkbox>
            </el-form-item>
            <el-form-item>
              <el-button 
                type="primary" 
                @click="testNotification('email')"
                :loading="isTestingEmail"
              >
                <el-icon><Message /></el-icon>
                测试邮件
              </el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
        
        <el-tab-pane label="任务列表" name="tasks">
          <div class="task-actions">
            <el-button 
              type="primary" 
              @click="showCreateTaskDialog = true"
              size="small"
            >
              <el-icon><Plus /></el-icon>
              添加任务
            </el-button>
          </div>
          
          <div v-if="tasksLoading" class="loading-state">
            <el-skeleton :rows="5" animated />
          </div>
          
          <div v-else-if="tasks.length === 0" class="empty-state">
            <el-empty description="暂无定时任务">
              <el-button type="primary" @click="showCreateTaskDialog = true">
                <el-icon><Plus /></el-icon>
                添加任务
              </el-button>
            </el-empty>
          </div>
          
          <div v-else class="tasks-list">
            <el-table :data="tasks" style="width: 100%">
              <el-table-column prop="id" label="任务ID" width="180" />
              <el-table-column label="执行时间" width="150">
                <template #default="scope">
                  {{ formatTaskTime(scope.row.trigger) }}
                </template>
              </el-table-column>
              <el-table-column label="下次执行" width="200">
                <template #default="scope">
                  {{ formatDateTime(scope.row.next_run_time) }}
                </template>
              </el-table-column>
              <el-table-column label="操作" width="120">
                <template #default="scope">
                  <el-button 
                    type="danger" 
                    size="small" 
                    @click="confirmDeleteTask(scope.row.id)"
                  >
                    <el-icon><Delete /></el-icon>
                    删除
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-dialog>
    
    <!-- 创建任务对话框 -->
    <el-dialog
      v-model="showCreateTaskDialog"
      title="创建定时任务"
      width="500px"
    >
      <el-form :model="newTask" label-width="100px">
        <el-form-item label="任务ID" required>
          <el-input 
            v-model="newTask.taskId" 
            placeholder="请输入任务ID"
          />
        </el-form-item>
        <el-form-item label="执行时间" required>
          <el-time-picker
            v-model="newTask.time"
            format="HH:mm"
            value-format="HH:mm"
            placeholder="选择执行时间"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="任务类型" required>
          <el-select v-model="newTask.type" style="width: 100%">
            <el-option label="每日情报" value="intelligence" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showCreateTaskDialog = false">取消</el-button>
          <el-button 
            type="primary" 
            @click="createTask"
            :loading="isCreatingTask"
          >
            创建
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed, reactive, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Cpu, Setting, Refresh, Download, Timer, Plus, Delete, Message } from '@element-plus/icons-vue'
import { marked } from 'marked'
import Header from '../components/Header.vue'
import { api } from '../services/api'

const lastUpdated = ref('')
const loading = ref(false)
const error = ref<string | null>(null)
const activeTab = ref('ai')

const intelligence = ref({
  date: '',
  ai_insights: [] as any[],
  industrial_insights: [] as any[],
  ai_summary: '',
  industrial_summary: ''
})

const isGeneratingAI = ref(false)
const isGeneratingIndustrial = ref(false)

const showSchedulerDialog = ref(false)
const schedulerTab = ref('email')
const tasksLoading = ref(false)
const isCreatingTask = ref(false)
const isTestingEmail = ref(false)

const tasks = ref<any[]>([])

const emailConfig = reactive({
  smtpServer: '',
  smtpPort: 587,
  smtpUser: '',
  smtpPassword: '',
  fromEmail: '',
  toEmail: '',
  enabled: false
})

const newTask = reactive({
  taskId: '',
  time: '07:00',
  type: 'intelligence'
})

// AI编程最佳实践相关
const isGeneratingAIProgramming = ref(false)

const renderedAIProgrammingSummary = computed(() => {
  if (!intelligence.value.ai_programming_summary) return ''
  return marked(intelligence.value.ai_programming_summary)
})

// 月度情报相关
const monthlyIntelligence = ref({
  month: '',
  ai_monthly_summary: '',
  industrial_monthly_summary: '',
  ai_programming_monthly_summary: '',
  generated_at: ''
})
const selectedMonth = ref('')
const availableMonths = ref<string[]>([])
const monthlyActiveTab = ref('ai')
const isGeneratingMonthly = ref(false)

// 监听月份变化，自动获取该月度的情报数据
watch(selectedMonth, (newMonth) => {
  if (newMonth) {
    fetchMonthlyIntelligence()
  }
})

const renderedAISummary = computed(() => {
  if (!intelligence.value.ai_summary) return ''
  return marked(intelligence.value.ai_summary)
})

const renderedIndustrialSummary = computed(() => {
  if (!intelligence.value.industrial_summary) return ''
  return marked(intelligence.value.industrial_summary)
})

const renderedMonthlyAI = computed(() => {
  if (!monthlyIntelligence.value.ai_monthly_summary) return ''
  return marked(monthlyIntelligence.value.ai_monthly_summary)
})

const renderedMonthlyIndustrial = computed(() => {
  if (!monthlyIntelligence.value.industrial_monthly_summary) return ''
  return marked(monthlyIntelligence.value.industrial_monthly_summary)
})

const renderedMonthlyAIProgramming = computed(() => {
  if (!monthlyIntelligence.value.ai_programming_monthly_summary) return ''
  return marked(monthlyIntelligence.value.ai_programming_monthly_summary)
})

const handleGenerateAI = async () => {
  try {
    isGeneratingAI.value = true
    ElMessage.info('正在生成AI领域情报...')
    
    const result = await api.generateAIIntelligence()
    
    if (result.status === 'success') {
      ElMessage.success('AI情报生成成功')
      await fetchIntelligence()
    } else {
      ElMessage.error(result.message || '生成失败')
    }
  } catch (error) {
    console.error('Failed to generate AI intelligence:', error)
    ElMessage.error('生成AI情报失败')
  } finally {
    isGeneratingAI.value = false
  }
}

const handleGenerateIndustrial = async () => {
  try {
    isGeneratingIndustrial.value = true
    ElMessage.info('正在生成工业与检测领域情报...')
    
    const result = await api.generateIndustrialIntelligence()
    
    if (result.status === 'success') {
      ElMessage.success('工业情报生成成功')
      await fetchIntelligence()
    } else {
      ElMessage.error(result.message || '生成失败')
    }
  } catch (error) {
    console.error('Failed to generate industrial intelligence:', error)
    ElMessage.error('生成工业情报失败')
  } finally {
    isGeneratingIndustrial.value = false
  }
}

const handleGenerateAIProgramming = async () => {
  try {
    isGeneratingAIProgramming.value = true
    ElMessage.info('正在生成AI编程最佳实践情报...')
    
    const result = await api.generateAIProgrammingIntelligence()
    
    if (result.status === 'success') {
      ElMessage.success('AI编程情报生成成功')
      await fetchIntelligence()
    } else {
      ElMessage.error(result.message || '生成失败')
    }
  } catch (error) {
    console.error('Failed to generate AI programming intelligence:', error)
    ElMessage.error('生成AI编程情报失败')
  } finally {
    isGeneratingAIProgramming.value = false
  }
}

const fetchIntelligence = async () => {
  loading.value = true
  error.value = null
  try {
    const data = await api.getIntelligence()
    intelligence.value = data
    lastUpdated.value = new Date().toLocaleString()
  } catch (error) {
    console.error('Failed to fetch intelligence:', error)
    error.value = '获取行业情报失败'
  } finally {
    loading.value = false
  }
}

const handleExportMD = () => {
  const now = new Date()
  const localDate = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`
  const date = localDate
  
  let mdContent = ''
  let filename = ''
  
  if (activeTab.value === 'ai' && intelligence.value.ai_summary) {
    mdContent = `# AI行业情报简报\n\n`
    mdContent += `> 生成日期: ${date}\n\n`
    mdContent += intelligence.value.ai_summary
    filename = `AI行业情报简报_${date}.md`
  } else if (activeTab.value === 'industrial' && intelligence.value.industrial_summary) {
    mdContent = `# 科学仪器软件行业情报简报\n\n`
    mdContent += `> 生成日期: ${date}\n\n`
    mdContent += intelligence.value.industrial_summary
    filename = `科学仪器软件行业情报简报_${date}.md`
  } else if (activeTab.value === 'ai-programming' && intelligence.value.ai_programming_summary) {
    mdContent = `# AI编程最佳实践简报\n\n`
    mdContent += `> 生成日期: ${date}\n\n`
    mdContent += intelligence.value.ai_programming_summary
    filename = `AI编程最佳实践简报_${date}.md`
  } else {
    ElMessage.warning('当前标签页没有可导出的内容')
    return
  }
  
  const blob = new Blob([mdContent], { type: 'text/markdown;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
  
  ElMessage.success('导出成功')
}

const loadTasks = async () => {
  tasksLoading.value = true
  
  try {
    const response = await api.getSchedulerTasks()
    tasks.value = response
  } catch (e: any) {
    ElMessage.error(e.message || '获取任务列表失败')
  } finally {
    tasksLoading.value = false
  }
}

const createTask = async () => {
  if (!newTask.taskId) {
    ElMessage.warning('请输入任务ID')
    return
  }
  
  if (!newTask.time) {
    ElMessage.warning('请选择执行时间')
    return
  }
  
  const [hour, minute] = newTask.time.split(':').map(Number)
  
  isCreatingTask.value = true
  
  try {
    await api.createSchedulerTask({
      taskId: newTask.taskId,
      hour,
      minute,
      taskType: newTask.type
    })
    
    ElMessage.success('任务创建成功')
    showCreateTaskDialog.value = false
    await loadTasks()
  } catch (e: any) {
    ElMessage.error(e.message || '任务创建失败')
  } finally {
    isCreatingTask.value = false
  }
}

const confirmDeleteTask = async (taskId: string) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除任务 ${taskId} 吗？`,
      '删除任务',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await api.deleteSchedulerTask(taskId)
    ElMessage.success('任务删除成功')
    await loadTasks()
  } catch (e) {
    // 取消删除
  }
}

const testNotification = async (channel: string) => {
  if (channel === 'email') {
    if (!emailConfig.smtpServer || !emailConfig.fromEmail || !emailConfig.toEmail) {
      ElMessage.warning('请填写完整的邮箱配置')
      return
    }
    
    isTestingEmail.value = true
    
    try {
      const response = await api.testEmailNotification()
      if (response.status === 'success') {
        ElMessage.success('测试邮件发送成功，请查收邮箱')
      } else {
        ElMessage.error(response.message || '测试邮件发送失败')
      }
    } catch (e: any) {
      ElMessage.error(e.message || '测试邮件失败')
    } finally {
      isTestingEmail.value = false
    }
  }
}

const formatTaskTime = (trigger: string): string => {
  const match = trigger.match(/hour=(\d+), minute=(\d+)/)
  if (match) {
    const [, hour, minute] = match
    return `${hour.padStart(2, '0')}:${minute.padStart(2, '0')}`
  }
  return trigger
}

const formatDateTime = (dateTime: string): string => {
  if (!dateTime) return '无'
  const date = new Date(dateTime)
  return date.toLocaleString()
}

const getHypeType = (hype: string) => {
  const typeMap: Record<string, string> = {
    '高': 'danger',
    '中': 'warning',
    '低': 'info'
  }
  return typeMap[hype] || 'info'
}

// 生成可用月份列表（最近12个月）
const generateAvailableMonths = () => {
  const months: string[] = []
  const now = new Date()
  for (let i = 0; i < 12; i++) {
    const d = new Date(now.getFullYear(), now.getMonth() - i, 1)
    const monthStr = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`
    months.push(monthStr)
  }
  availableMonths.value = months
  selectedMonth.value = months[0]
}

// 获取月度情报
const fetchMonthlyIntelligence = async () => {
  if (!selectedMonth.value) return
  
  try {
    const result = await api.getMonthlyIntelligence(selectedMonth.value)
    if (result.status === 'success' && result.data) {
      monthlyIntelligence.value = result.data
    } else if (result.status === 'not_found') {
      monthlyIntelligence.value = {
        month: selectedMonth.value,
        ai_monthly_summary: '',
        industrial_monthly_summary: '',
        ai_programming_monthly_summary: '',
        generated_at: ''
      }
      ElMessage.info(`${selectedMonth.value} 月度情报不存在，请点击"生成${selectedMonth.value}分析"按钮生成`)
    } else {
      monthlyIntelligence.value = {
        month: selectedMonth.value,
        ai_monthly_summary: '',
        industrial_monthly_summary: '',
        ai_programming_monthly_summary: '',
        generated_at: ''
      }
    }
  } catch (error) {
    console.error('Failed to fetch monthly intelligence:', error)
    monthlyIntelligence.value = {
      month: selectedMonth.value,
      ai_monthly_summary: '',
      industrial_monthly_summary: '',
      ai_programming_monthly_summary: '',
      generated_at: ''
    }
  }
}

// 生成月度情报
const handleGenerateMonthly = async () => {
  if (!selectedMonth.value) {
    ElMessage.warning('请选择月份')
    return
  }
  
  try {
    isGeneratingMonthly.value = true
    ElMessage.info(`正在生成 ${selectedMonth.value} 月度情报分析，这可能需要一些时间...`)
    
    const result = await api.generateMonthlyIntelligence(selectedMonth.value)
    
    if (result.status === 'success') {
      ElMessage.success('月度情报生成成功')
      await fetchMonthlyIntelligence()
    } else {
      ElMessage.error(result.message || '生成失败')
    }
  } catch (error) {
    console.error('Failed to generate monthly intelligence:', error)
    ElMessage.error('生成月度情报失败')
  } finally {
    isGeneratingMonthly.value = false
  }
}

// 导出月度分析为MD文件
const handleExportMonthlyMD = () => {
  if (!monthlyIntelligence.value.ai_monthly_summary && !monthlyIntelligence.value.industrial_monthly_summary && !monthlyIntelligence.value.ai_programming_monthly_summary) {
    ElMessage.warning('暂无月度分析数据可导出')
    return
  }
  
  let mdContent = ''
  let filename = ''
  
  const month = monthlyIntelligence.value.month || selectedMonth.value
  
  if (monthlyActiveTab.value === 'ai' && monthlyIntelligence.value.ai_monthly_summary) {
    mdContent = monthlyIntelligence.value.ai_monthly_summary
    filename = `AI行业月度情报_${month}.md`
  } else if (monthlyActiveTab.value === 'industrial' && monthlyIntelligence.value.industrial_monthly_summary) {
    mdContent = monthlyIntelligence.value.industrial_monthly_summary
    filename = `科学仪器软件月度情报_${month}.md`
  } else if (monthlyActiveTab.value === 'ai-programming' && monthlyIntelligence.value.ai_programming_monthly_summary) {
    mdContent = monthlyIntelligence.value.ai_programming_monthly_summary
    filename = `AI编程最佳实践月度情报_${month}.md`
  } else {
    // 导出全部
    if (monthlyIntelligence.value.ai_monthly_summary) {
      mdContent += `# AI行业月度情报分析\n\n`
      mdContent += monthlyIntelligence.value.ai_monthly_summary
      mdContent += `\n\n---\n\n`
    }
    if (monthlyIntelligence.value.industrial_monthly_summary) {
      mdContent += `# 科学仪器软件月度情报分析\n\n`
      mdContent += monthlyIntelligence.value.industrial_monthly_summary
      mdContent += `\n\n---\n\n`
    }
    if (monthlyIntelligence.value.ai_programming_monthly_summary) {
      mdContent += `# AI编程最佳实践月度情报分析\n\n`
      mdContent += monthlyIntelligence.value.ai_programming_monthly_summary
    }
    filename = `月度情报综合分析_${month}.md`
  }
  
  // 创建下载链接
  const blob = new Blob([mdContent], { type: 'text/markdown;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  link.click()
  URL.revokeObjectURL(url)
  
  ElMessage.success('月度分析已导出为MD文件')
}

onMounted(() => {
  fetchIntelligence()
  generateAvailableMonths()
  fetchMonthlyIntelligence()
})

onUnmounted(() => {
})
</script>

<style scoped>
.intelligence-page {
  width: 100%;
  min-height: 100vh;
  background-color: #f5f7fa;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px;
}

.section {
  margin-bottom: 32px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.action-buttons {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.section-title {
  font-size: 20px;
  font-weight: bold;
  margin: 0;
  color: #333;
}

.error-alert {
  margin-bottom: 24px;
}

.summary-card {
  margin-bottom: 24px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.summary-content {
  line-height: 1.6;
  color: #666;
}

.full-report .report-content {
  max-height: 1200px;
  overflow-y: auto;
}

.markdown-body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  font-size: 14px;
  line-height: 1.8;
  color: #333;
}

.markdown-body h1 {
  font-size: 24px;
  font-weight: bold;
  margin: 24px 0 16px 0;
  padding-bottom: 8px;
  border-bottom: 2px solid #e0e0e0;
  color: #1a1a1a;
}

.markdown-body h2 {
  font-size: 20px;
  font-weight: bold;
  margin: 20px 0 12px 0;
  color: #2c3e50;
}

.markdown-body h3 {
  font-size: 16px;
  font-weight: bold;
  margin: 16px 0 10px 0;
  color: #34495e;
}

.markdown-body h4 {
  font-size: 15px;
  font-weight: bold;
  margin: 14px 0 8px 0;
  color: #34495e;
}

.markdown-body p {
  margin: 8px 0;
  line-height: 1.8;
}

.markdown-body ul, .markdown-body ol {
  margin: 8px 0;
  padding-left: 24px;
}

.markdown-body li {
  margin: 4px 0;
  line-height: 1.6;
}

.markdown-body strong {
  font-weight: bold;
  color: #1a1a1a;
}

.markdown-body em {
  font-style: italic;
}

.markdown-body code {
  background: #f5f5f5;
  padding: 2px 6px;
  border-radius: 4px;
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 13px;
}

.markdown-body pre {
  background: #f8f8f8;
  padding: 12px;
  border-radius: 6px;
  overflow-x: auto;
  margin: 12px 0;
}

.markdown-body pre code {
  background: transparent;
  padding: 0;
}

.markdown-body blockquote {
  border-left: 4px solid #409eff;
  padding-left: 16px;
  margin: 12px 0;
  color: #666;
  background: #f9f9f9;
  padding: 12px 16px;
  border-radius: 0 6px 6px 0;
}

.markdown-body hr {
  border: none;
  border-top: 1px solid #e0e0e0;
  margin: 20px 0;
}

.markdown-body table {
  width: 100%;
  border-collapse: collapse;
  margin: 12px 0;
}

.markdown-body th, .markdown-body td {
  border: 1px solid #e0e0e0;
  padding: 8px 12px;
  text-align: left;
}

.markdown-body th {
  background: #f5f5f5;
  font-weight: bold;
}

.markdown-body a {
  color: #409eff;
  text-decoration: none;
}

.markdown-body a:hover {
  text-decoration: underline;
}

.report-text {
  white-space: pre-wrap;
  word-wrap: break-word;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  font-size: 14px;
  line-height: 1.8;
  color: #333;
  margin: 0;
  padding: 0;
  background: transparent;
  border: none;
}

.insights-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.insight-card {
  margin-bottom: 0;
}

.insight-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.insight-title {
  font-size: 16px;
  font-weight: bold;
  margin: 0;
  color: #333;
}

.insight-content {
  margin-top: 12px;
}

.insight-item {
  margin-bottom: 8px;
  display: flex;
  align-items: flex-start;
}

.insight-label {
  font-weight: bold;
  color: #666;
  width: 100px;
  flex-shrink: 0;
}

.insight-value {
  color: #333;
  flex: 1;
  line-height: 1.4;
}

.insight-item.source {
  margin-top: 16px;
  padding-top: 12px;
  border-top: 1px solid #f0f0f0;
}

.task-actions {
  margin-bottom: 16px;
}

.loading-state,
.empty-state {
  padding: 40px 0;
  text-align: center;
}

.tasks-list {
  padding: 10px 0;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

@media (max-width: 768px) {
  .container {
    padding: 16px;
  }
  
  .section-title {
    font-size: 18px;
  }
  
  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .action-buttons {
    width: 100%;
  }
  
  .action-buttons .el-button {
    flex: 1;
    min-width: 120px;
  }
  
  .insight-item {
    flex-direction: column;
  }
  
  .insight-label {
    width: 100%;
    margin-bottom: 4px;
  }
}
</style>
