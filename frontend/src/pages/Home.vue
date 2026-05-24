<template>
  <div class="home">
    <Header :last-updated="lastUpdated" />
    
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
      
      <el-skeleton v-if="loading" :rows="5" animated />
      
      <template v-else>
        <section class="section">
          <div class="section-header">
            <h2 class="section-title">任务执行状态</h2>
            <el-button 
              type="primary" 
              @click="handleRunAnalysis"
              :loading="isRunningPipeline"
              :disabled="isRunningPipeline"
            >
              {{ isRunningPipeline ? '执行中...' : '运行分析' }}
            </el-button>
          </div>
          
          <PipelineStatusCard 
            v-if="showPipelineStatus"
            :status="pipelineStatus.status"
            :progress="pipelineStatus.progress"
            :current-step="pipelineStatus.current_step"
            :message="pipelineStatus.message"
            :duration="pipelineStatus.duration_seconds"
          />
        </section>
        
        <section v-if="dailyInsight" class="section">
          <DailyInsightCard 
            :date="dailyInsight.date" 
            :summary="dailyInsight.summary" 
          />
        </section>
        
        <section class="section">
          <h2 class="section-title">Top 10 商业机会</h2>
          <el-row :gutter="20">
            <el-col :xs="24" :sm="12" :md="8" v-for="(opportunity, index) in opportunities" :key="index">
              <OpportunityCard :opportunity="opportunity" />
            </el-col>
          </el-row>
        </section>
        
        <section class="section">
          <h2 class="section-title">GitHub Trending</h2>
          <TrendingTable :trending-data="trending" />
        </section>
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import Header from '../components/Header.vue'
import DailyInsightCard from '../components/DailyInsightCard.vue'
import OpportunityCard from '../components/OpportunityCard.vue'
import TrendingTable from '../components/TrendingTable.vue'
import PipelineStatusCard from '../components/PipelineStatusCard.vue'
import { useOpportunityStore } from '../store/opportunity'
import { api } from '../services/api'

const store = useOpportunityStore()
const lastUpdated = ref('')

const opportunities = computed(() => store.opportunities)
const trending = computed(() => store.trending)
const dailyInsight = computed(() => store.dailyInsight)
const loading = computed(() => store.loading)
const error = computed(() => store.error)

const isRunningPipeline = ref(false)
const showPipelineStatus = ref(false)
const pipelineStatus = ref({
  status: 'idle',
  progress: 0,
  current_step: '',
  message: '',
  duration_seconds: 0
})

let pollingTimer: number | null = null

const handleRunAnalysis = async () => {
  try {
    isRunningPipeline.value = true
    showPipelineStatus.value = true
    
    const result = await api.runPipeline()
    
    if (result.status === 'started') {
      ElMessage.success('Pipeline 已启动')
      startPolling()
    } else if (result.status === 'running') {
      ElMessage.info('Pipeline 正在运行中')
      startPolling()
    }
  } catch (error) {
    console.error('Failed to run pipeline:', error)
    ElMessage.error('启动 Pipeline 失败')
    isRunningPipeline.value = false
    showPipelineStatus.value = false
  }
}

const startPolling = () => {
  if (pollingTimer) {
    clearInterval(pollingTimer)
  }
  
  pollingTimer = window.setInterval(async () => {
    try {
      const status = await api.getPipelineStatus()
      pipelineStatus.value = status
      
      if (status.status !== 'running') {
        stopPolling()
        
        if (status.status === 'completed') {
          ElMessage.success('分析完成，数据已更新')
          await refreshData()
        } else if (status.status === 'failed') {
          ElMessage.error('分析失败，请查看日志')
        }
        
        setTimeout(() => {
          isRunningPipeline.value = false
        }, 2000)
      }
    } catch (error) {
      console.error('Failed to poll pipeline status:', error)
      stopPolling()
      ElMessage.error('获取状态失败，已停止轮询')
      isRunningPipeline.value = false
    }
  }, 2000)
}

const stopPolling = () => {
  if (pollingTimer) {
    clearInterval(pollingTimer)
    pollingTimer = null
  }
}

const refreshData = async () => {
  try {
    await Promise.all([
      store.fetchOpportunities(),
      store.fetchTrending(),
      store.fetchDailyInsight()
    ])
    lastUpdated.value = new Date().toLocaleString()
  } catch (error) {
    console.error('Failed to refresh data:', error)
  }
}

onMounted(async () => {
  try {
    await Promise.all([
      store.fetchOpportunities(),
      store.fetchTrending(),
      store.fetchDailyInsight()
    ])
    lastUpdated.value = new Date().toLocaleString()
    
    const status = await api.getPipelineStatus()
    if (status.status === 'running') {
      isRunningPipeline.value = true
      showPipelineStatus.value = true
      startPolling()
    }
  } catch (error) {
    console.error('Failed to load data:', error)
  }
})

onUnmounted(() => {
  stopPolling()
})
</script>

<style scoped>
.home {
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

.section-title {
  font-size: 20px;
  font-weight: bold;
  margin: 0;
  color: #333;
}

.error-alert {
  margin-bottom: 24px;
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
}
</style>