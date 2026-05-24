<template>
  <el-card class="pipeline-status-card" shadow="hover">
    <template #header>
      <div class="card-header">
        <span class="header-title">任务执行状态</span>
        <el-tag :type="statusType" size="small">{{ statusText }}</el-tag>
      </div>
    </template>
    
    <div class="status-content">
      <el-progress 
        :percentage="progress" 
        :status="progressStatus"
        :stroke-width="20"
        :text-inside="true"
      />
      
      <div class="step-info">
        <div class="info-item">
          <span class="label">当前步骤：</span>
          <span class="value">{{ currentStep || '等待开始' }}</span>
        </div>
        <div class="info-item">
          <span class="label">状态消息：</span>
          <span class="value">{{ message || '暂无消息' }}</span>
        </div>
      </div>
      
      <div v-if="duration" class="duration-info">
        <el-icon><Timer /></el-icon>
        <span>执行时长：{{ duration }}秒</span>
      </div>
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Timer } from '@element-plus/icons-vue'

interface Props {
  status: string
  progress: number
  currentStep: string
  message: string
  duration?: number
}

const props = defineProps<Props>()

const statusType = computed(() => {
  switch (props.status) {
    case 'running':
      return 'primary'
    case 'completed':
      return 'success'
    case 'failed':
      return 'danger'
    default:
      return 'info'
  }
})

const statusText = computed(() => {
  switch (props.status) {
    case 'idle':
      return '空闲'
    case 'running':
      return '运行中'
    case 'completed':
      return '已完成'
    case 'failed':
      return '失败'
    default:
      return '未知'
  }
})

const progressStatus = computed(() => {
  if (props.status === 'completed') return 'success'
  if (props.status === 'failed') return 'exception'
  return undefined
})
</script>

<style scoped>
.pipeline-status-card {
  margin-bottom: 24px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-title {
  font-size: 16px;
  font-weight: bold;
  color: #333;
}

.status-content {
  padding: 16px 0;
}

.step-info {
  margin-top: 20px;
}

.info-item {
  display: flex;
  margin-bottom: 12px;
}

.info-item .label {
  font-size: 14px;
  color: #666;
  min-width: 80px;
}

.info-item .value {
  font-size: 14px;
  color: #333;
  flex: 1;
}

.duration-info {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #eee;
  font-size: 14px;
  color: #666;
}
</style>