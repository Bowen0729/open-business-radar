<template>
  <div class="analysis-page">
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
      
      <section class="section">
        <div class="section-header">
          <h2 class="section-title">智能分析中心</h2>
          <p class="section-desc">选择分析方式，获取技术趋势和商业机会</p>
        </div>
      </section>
      
      <div class="analysis-grid">
        <!-- Pipeline 分析卡片 -->
        <el-card class="analysis-card pipeline-card">
          <template #header>
            <div class="card-header">
              <div class="header-left">
                <el-icon class="card-icon" :size="32" color="#409EFF">
                  <TrendCharts />
                </el-icon>
                <div class="header-text">
                  <h3 class="card-title">Pipeline 流程分析</h3>
                  <p class="card-desc">完整的数据采集与分析流程</p>
                </div>
              </div>
              <el-tag :type="pipelineStatus.status" size="small">
                {{ getStatusText(pipelineStatus.status) }}
              </el-tag>
            </div>
          </template>
          
          <div class="card-content">
            <div class="status-section">
              <PipelineStatusCard 
                v-if="showPipelineStatus"
                :status="pipelineStatus.status"
                :progress="pipelineStatus.progress"
                :current-step="pipelineStatus.current_step"
                :message="pipelineStatus.message"
                :duration="pipelineStatus.duration_seconds"
              />
            </div>
            
            <div class="action-section">
              <el-button 
                type="primary" 
                size="large"
                @click="handleRunPipeline"
                :loading="isRunningPipeline"
                :disabled="isRunningPipeline"
                class="action-button"
              >
                <el-icon class="button-icon"><VideoPlay /></el-icon>
                {{ isRunningPipeline ? '执行中...' : '运行Pipeline' }}
              </el-button>
              
              <el-button 
                type="default" 
                @click="refreshPipeline"
                :loading="isRefreshingPipeline"
              >
                <el-icon><Refresh /></el-icon>
                刷新
              </el-button>
            </div>
          </div>
          
          <div class="info-section">
            <el-descriptions :column="2" border>
              <el-descriptions-item label="上次运行">
                {{ pipelineLastUpdated || '未运行' }}
              </el-descriptions-item>
              <el-descriptions-item label="分析仓库数">
                {{ pipelineStats.repo_count || '-' }}
              </el-descriptions-item>
              <el-descriptions-item label="商机数">
                {{ pipelineStats.opportunity_count || '-' }}
              </el-descriptions-item>
            </el-descriptions>
          </div>
        </el-card>
        
        <!-- 多Agent 分析卡片 -->
        <el-card class="analysis-card agent-card">
          <template #header>
            <div class="card-header">
              <div class="header-left">
                <el-icon class="card-icon" :size="32" color="#67C23A">
                  <Grid />
                </el-icon>
                <div class="header-text">
                  <h3 class="card-title">多Agent 智能分析</h3>
                  <p class="card-desc">AI驱动的多维分析系统</p>
                </div>
              </div>
              <el-tag :type="agentStatus?.all_available ? 'success' : 'warning'" size="small">
                {{ agentStatus?.all_available ? '全部可用' : '部分可用' }}
              </el-tag>
            </div>
          </template>
          
          <div class="card-content">
            <div class="status-section">
              <div class="agent-status-grid" v-if="agentStatus?.agents">
                <div 
                  v-for="(available, name) in agentStatus.agents" 
                  :key="name"
                  class="agent-status-item"
                >
                  <el-icon 
                    :size="20" 
                    :color="available ? '#67C23A' : '#909399'"
                  >
                    <component :is="getAgentIcon(name)" />
                  </el-icon>
                  <span class="agent-name">{{ getAgentDisplayName(name) }}</span>
                  <el-tag :type="available ? 'success' : 'danger'" size="small">
                    {{ available ? '可用' : '不可用' }}
                  </el-tag>
                </div>
              </div>
              <div v-else class="empty-agents">
                <el-empty description="Agent状态加载中..." :image-size="80" />
              </div>
            </div>
            
            <div class="action-section">
              <el-button 
                type="primary" 
                size="large"
                @click="handleRunMultiAgent"
                :loading="isRunningAgent"
                :disabled="isRunningAgent"
                class="action-button"
              >
                <el-icon class="button-icon"><MagicStick /></el-icon>
                {{ isRunningAgent ? '分析中...' : '执行多Agent分析' }}
              </el-button>
              
              <el-button 
                type="default" 
                @click="refreshMultiAgent"
                :loading="isRefreshingAgent"
              >
                <el-icon><Refresh /></el-icon>
                刷新
              </el-button>
            </div>
          </div>
          
          <div class="info-section">
            <el-descriptions :column="2" border>
              <el-descriptions-item label="上次运行">
                {{ agentLastUpdated || '未运行' }}
              </el-descriptions-item>
              <el-descriptions-item label="分析状态">
                {{ getAgentStatusSummary() }}
              </el-descriptions-item>
            </el-descriptions>
          </div>
          
          <div class="view-result-section" v-if="agentResult && hasAgentResult">
            <el-button 
              type="success" 
              @click="router.push('/multi-agent-result')"
            >
              <el-icon><Link /></el-icon>
              查看完整分析结果
            </el-button>
          </div>
        </el-card>
      </div>
      
      <!-- 快捷入口 -->
      <section class="section quick-access">
        <h3 class="section-title">快捷入口</h3>
        <div class="quick-access-grid">
          <el-card 
            class="quick-access-card"
            shadow="hover"
          >
            <div class="quick-access-content" @click="router.push('/trending')">
              <el-icon :size="32" color="#409EFF"><TrendCharts /></el-icon>
              <div class="quick-access-text">
                <h4>技术趋势</h4>
                <p>查看 GitHub Trending 数据</p>
              </div>
            </div>
          </el-card>
          
          <el-card 
            class="quick-access-card"
            shadow="hover"
          >
            <div class="quick-access-content" @click="router.push('/multi-agent-result')">
              <el-icon :size="32" color="#67C23A"><DataAnalysis /></el-icon>
              <div class="quick-access-text">
                <h4>Agent结果</h4>
                <p>查看多Agent分析结果</p>
              </div>
            </div>
          </el-card>
          
          <el-card 
            class="quick-access-card"
            shadow="hover"
          >
            <div class="quick-access-content" @click="router.push('/intelligence')">
              <el-icon :size="32" color="#E6A23C"><Reading /></el-icon>
              <div class="quick-access-text">
                <h4>行业情报</h4>
                <p>查看每日行业情报</p>
              </div>
            </div>
          </el-card>
          
          <el-card 
            class="quick-access-card"
            shadow="hover"
          >
            <div class="quick-access-content" @click="router.push('/reports')">
              <el-icon :size="32" color="#F56C6C"><Document /></el-icon>
              <div class="quick-access-text">
                <h4>调研报告</h4>
                <p>查看深度调研报告</p>
              </div>
            </div>
          </el-card>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { 
  TrendCharts, 
  Grid, 
  MagicStick, 
  DataAnalysis, 
  Reading, 
  Document,
  Refresh,
  VideoPlay,
  Link,
  Warning
} from '@element-plus/icons-vue'
import Header from '../components/Header.vue'
import PipelineStatusCard from '../components/PipelineStatusCard.vue'
import { api } from '../services/api'

const router = useRouter()

const lastUpdated = ref('')
const error = ref<string | null>(null)

const pipelineStatus = ref({
  status: 'idle',
  progress: 0,
  current_step: '',
  message: '',
  duration_seconds: 0
})

const pipelineLastUpdated = ref('')
const pipelineStats = ref({
  repo_count: 0,
  opportunity_count: 0
})

const agentStatus = ref<any>(null)
const agentLastUpdated = ref('')
const agentResult = ref<any>(null)

const isRunningPipeline = ref(false)
const isRefreshingPipeline = ref(false)
const isRunningAgent = ref(false)
const isRefreshingAgent = ref(false)

const showPipelineStatus = ref(false)

const hasAgentResult = computed(() => {
  return agentResult.value && (
    (agentResult.value.trend_analysis?.trends?.length) ||
    (agentResult.value.intelligence_analysis?.insights?.length) ||
    (agentResult.value.opportunity_analysis?.opportunities?.length) ||
    (agentResult.value.risk_analysis?.risks?.length) ||
    (agentResult.value.report?.summary) ||
    (agentResult.value.meta?.final_decision)
  )
})

const handleRunPipeline = async () => {
  try {
    isRunningPipeline.value = true
    showPipelineStatus.value = true
    
    const result = await api.runPipeline()
    
    if (result.status === 'started' || result.status === 'running') {
      ElMessage.success('Pipeline 已启动')
      startPipelinePolling()
    } else {
      ElMessage.error(result.message || '启动失败')
    }
  } catch (err) {
    console.error('Failed to run pipeline:', err)
    ElMessage.error('执行失败')
  } finally {
    setTimeout(() => {
      isRunningPipeline.value = false
    }, 2000)
  }
}

const refreshPipeline = async () => {
  isRefreshingPipeline.value = true
  try {
    const status = await api.getPipelineStatus()
    pipelineStatus.value = status
    pipelineLastUpdated.value = new Date().toLocaleString()
    
    if (status.status === 'completed') {
      const trending = await api.getTrending()
      const opportunities = await api.getOpportunities()
      pipelineStats.value = {
        repo_count: trending.length,
        opportunity_count: opportunities.length
      }
    }
  } catch (err) {
    console.error('Failed to refresh pipeline:', err)
    ElMessage.error('刷新失败')
  } finally {
    isRefreshingPipeline.value = false
  }
}

const handleRunMultiAgent = async () => {
  try {
    isRunningAgent.value = true
    
    const response = await api.runMultiAgentAnalysis()
    
    if (response.status === 'success') {
      ElMessage.success('多Agent分析完成')
      agentLastUpdated.value = new Date().toLocaleString()
      await loadAgentResult()
    } else {
      ElMessage.error(response.message || '分析失败')
    }
  } catch (err) {
    console.error('Failed to run multi-agent analysis:', err)
    ElMessage.error('执行失败')
  } finally {
    setTimeout(() => {
      isRunningAgent.value = false
    }, 2000)
  }
}

const loadAgentResult = async () => {
  try {
    const result = await api.getMultiAgentResult()
    agentResult.value = result
  } catch (err) {
    console.error('Failed to load agent result:', err)
  }
}

const refreshMultiAgent = async () => {
  isRefreshingAgent.value = true
  try {
    await loadAgentResult()
    agentLastUpdated.value = new Date().toLocaleString()
    ElMessage.success('数据已刷新')
  } catch (err) {
    console.error('Failed to refresh multi-agent:', err)
    ElMessage.error('刷新失败')
  } finally {
    isRefreshingAgent.value = false
  }
}

let pipelinePollingTimer: number | null = null

const startPipelinePolling = () => {
  if (pipelinePollingTimer) {
    clearInterval(pipelinePollingTimer)
  }
  
  pipelinePollingTimer = window.setInterval(async () => {
    try {
      const status = await api.getPipelineStatus()
      pipelineStatus.value = status
      
      if (status.status !== 'running') {
        stopPipelinePolling()
        
        if (status.status === 'completed') {
          ElMessage.success('Pipeline 执行完成')
          await refreshPipeline()
        } else if (status.status === 'failed') {
          ElMessage.error('Pipeline 执行失败')
        }
        
        setTimeout(() => {
          showPipelineStatus.value = false
        }, 3000)
      }
    } catch (err) {
      console.error('Failed to poll pipeline status:', err)
    }
  }, 2000)
}

const stopPipelinePolling = () => {
  if (pipelinePollingTimer) {
    clearInterval(pipelinePollingTimer)
    pipelinePollingTimer = null
  }
}

const getStatusText = (status: string) => {
  const textMap: Record<string, string> = {
    'idle': '空闲',
    'running': '运行中',
    'completed': '已完成',
    'failed': '失败'
  }
  return textMap[status] || status
}

const getAgentDisplayName = (name: string) => {
  const nameMap: Record<string, string> = {
    'trend': '趋势分析',
    'intelligence': '产业意义',
    'opportunity': '商业机会',
    'risk': '风险评估',
    'report': '报告生成',
    'meta': '最终决策'
  }
  return nameMap[name] || name
}

const getAgentIcon = (name: string) => {
  const iconMap: Record<string, any> = {
    'trend': TrendCharts,
    'intelligence': Reading,
    'opportunity': DataAnalysis,
    'risk': Warning,
    'report': Document,
    'meta': MagicStick
  }
  return iconMap[name] || Grid
}

const getAgentStatusSummary = () => {
  if (!agentStatus.value || !agentStatus.value.agents) {
    return '未初始化'
  }
  
  const agents = agentStatus.value.agents
  const availableCount = Object.values(agents).filter((v: any) => v === true).length
  const totalCount = Object.keys(agents).length
  
  return `${availableCount}/${totalCount} 可用`
}

onMounted(async () => {
  lastUpdated.value = new Date().toLocaleString()
  
  try {
    const [pipelineStatusData, agentStatusData, agentResultData] = await Promise.all([
      api.getPipelineStatus(),
      api.getMultiAgentStatus(),
      api.getMultiAgentResult()
    ])
    
    pipelineStatus.value = pipelineStatusData
    agentStatus.value = agentStatusData
    agentResult.value = agentResultData
    
    if (pipelineStatusData.status === 'running') {
      showPipelineStatus.value = true
      startPipelinePolling()
    }
  } catch (err) {
    console.error('Failed to fetch initial status:', err)
  }
})

onUnmounted(() => {
  stopPipelinePolling()
})
</script>

<style scoped>
.analysis-page {
  width: 100%;
  min-height: 100vh;
  background-color: #f5f7fa;
}

.container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 24px;
}

.section {
  margin-bottom: 32px;
}

.section-header {
  text-align: center;
  margin-bottom: 24px;
}

.section-title {
  font-size: 24px;
  font-weight: bold;
  margin: 0 0 16px 0;
  color: #333;
}

.section-desc {
  font-size: 14px;
  color: #666;
  margin: 0;
}

.analysis-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
  gap: 24px;
  margin-bottom: 32px;
}

.analysis-card {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 16px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
}

.card-icon {
  flex-shrink: 0;
}

.header-text {
  flex: 1;
}

.card-title {
  font-size: 18px;
  font-weight: bold;
  margin: 0 0 4px 0;
  color: #333;
}

.card-desc {
  font-size: 13px;
  color: #666;
  margin: 0;
}

.card-content {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.status-section {
  margin-bottom: 20px;
}

.action-section {
  display: flex;
  gap: 12px;
  margin-top: auto;
}

.action-button {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.button-icon {
  margin-right: 6px;
}

.info-section {
  margin-top: 20px;
}

.pipeline-card {
  border-left: 4px solid #409EFF;
}

.agent-card {
  border-left: 4px solid #67C23A;
}

.view-result-section {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
  display: flex;
  justify-content: center;
}

.agent-status-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 12px;
  margin-bottom: 20px;
}

.agent-status-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 16px;
  background-color: #f9f9f9;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.agent-status-item:hover {
  background-color: #f0f0f0;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.agent-name {
  font-size: 14px;
  font-weight: 500;
  color: #333;
  margin: 8px 0 0;
  text-align: center;
}

.quick-access {
  margin-top: 32px;
}

.quick-access-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 16px;
}

.quick-access-card {
  transition: all 0.3s ease;
}

.quick-access-content {
  display: flex;
  align-items: center;
  gap: 16px;
  cursor: pointer;
}

.quick-access-content h4 {
  font-size: 16px;
  font-weight: bold;
  margin: 0 0 8px 0;
  color: #333;
}

.quick-access-content p {
  font-size: 13px;
  color: #666;
  margin: 0;
}

.error-alert {
  margin-bottom: 24px;
}

@media (max-width: 768px) {
  .container {
    padding: 16px;
  }
  
  .analysis-grid {
    grid-template-columns: 1fr;
  }
  
  .result-grid {
    grid-template-columns: 1fr;
  }
  
  .quick-access-grid {
    grid-template-columns: 1fr;
  }
  
  .action-section {
    flex-direction: column;
  }
}
</style>
