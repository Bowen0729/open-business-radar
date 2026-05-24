<template>
  <div class="task-scheduler-page">
    <Header :last-updated="lastUpdated" :show-nav="false" />
    
    <div class="container">
      <el-alert
        v-if="error"
        title="操作失败"
        type="error"
        :description="error"
        show-icon
        :closable="false"
        class="error-alert"
      />
      
      <section class="section">
        <div class="section-header">
          <h2 class="section-title">定时任务管理</h2>
          <p class="section-desc">设置和管理系统定时任务，自动执行分析并发送通知</p>
        </div>
      </section>
      
      <!-- 邮箱配置 -->
      <el-card class="config-card">
        <template #header>
          <div class="card-header">
            <el-icon :size="20" color="#67C23A"><Message /></el-icon>
            <h3>邮箱通知配置</h3>
          </div>
        </template>
        <div class="config-form">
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
        </div>
      </el-card>
      
      <!-- 任务列表 -->
      <el-card class="tasks-card" style="margin-top: 20px">
        <template #header>
          <div class="card-header">
            <el-icon :size="20" color="#67C23A"><Timer /></el-icon>
            <h3>定时任务列表</h3>
            <el-button 
              type="primary" 
              @click="showCreateDialog = true"
            >
              <el-icon><Plus /></el-icon>
              添加任务
            </el-button>
          </div>
        </template>
        
        <div v-if="loading" class="loading-state">
          <el-skeleton :rows="5" animated />
        </div>
        
        <div v-else-if="tasks.length === 0" class="empty-state">
          <el-empty description="暂无定时任务">
            <el-button type="primary" @click="showCreateDialog = true">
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
      </el-card>
    </div>
    
    <!-- 创建任务对话框 -->
    <el-dialog
      v-model="showCreateDialog"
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
          <el-button @click="showCreateDialog = false">取消</el-button>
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
import { ref, onMounted, reactive } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Timer, 
  Plus, 
  Delete, 
  Message 
} from '@element-plus/icons-vue'
import Header from '../components/Header.vue'
import { api } from '../services/api'

interface Task {
  id: string
  next_run_time: string
  trigger: string
}

const loading = ref(true)
const error = ref('')
const lastUpdated = ref('')
const tasks = ref<Task[]>([])
const showCreateDialog = ref(false)
const isCreatingTask = ref(false)
const isTestingEmail = ref(false)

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

const loadTasks = async () => {
  loading.value = true
  error.value = ''
  
  try {
    const response = await api.getSchedulerTasks()
    tasks.value = response
    lastUpdated.value = new Date().toLocaleString()
  } catch (e: any) {
    error.value = e.message || '获取任务列表失败'
  } finally {
    loading.value = false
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
    showCreateDialog.value = false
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

onMounted(() => {
  loadTasks()
})
</script>

<style scoped>
.task-scheduler-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
}

.container {
  max-width: 1000px;
  margin: 0 auto;
  padding: 24px;
}

.error-alert {
  margin-bottom: 20px;
}

.section {
  margin-bottom: 24px;
}

.section-header {
  margin-bottom: 16px;
}

.section-title {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px 0;
}

.section-desc {
  font-size: 14px;
  color: #909399;
  margin: 0;
}

.config-card,
.tasks-card {
  border-radius: 12px;
  overflow: hidden;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 12px;
}

.card-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.config-form {
  padding: 20px 0;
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
  
  .config-form .el-input {
    width: 100% !important;
  }
  
  .config-form .el-button {
    margin-left: 0 !important;
    margin-top: 10px;
  }
}
</style>
