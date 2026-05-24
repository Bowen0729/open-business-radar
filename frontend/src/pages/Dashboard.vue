<template>
  <div class="dashboard-page">
    <Header :last-updated="lastUpdated" :show-nav="false" />
    
    <div class="container">
      <!-- 页面标题 -->
      <div class="page-header">
        <div class="header-content">
          <h1 class="main-title">智能分析中心</h1>
          <p class="sub-title">全面的技术趋势分析、多智能体决策和行业情报系统</p>
        </div>
      </div>
      
      <!-- 一级Tab导航 -->
      <div class="tab-navigation">
        <div 
          v-for="tab in tabs" 
          :key="tab.key"
          :class="['tab-item', { active: activeTab === tab.key }]"
          @click="activeTab = tab.key"
        >
          <div class="tab-icon-wrapper" :style="{ background: tab.gradient }">
            <el-icon :size="24"><component :is="tab.icon" /></el-icon>
          </div>
          <div class="tab-info">
            <span class="tab-name">{{ tab.name }}</span>
            <span class="tab-desc">{{ tab.desc }}</span>
          </div>
        </div>
      </div>
      
      <!-- Tab内容区域 -->
      <div class="tab-content-wrapper">
        <!-- Tab 1: 趋势分析 -->
        <div v-show="activeTab === 'trend'" class="tab-content">
          <div class="content-grid">
            <!-- 左侧主卡片 -->
            <div class="main-card">
              <div class="card-header">
                <div class="header-left">
                  <div class="icon-box blue">
                    <el-icon :size="28"><TrendCharts /></el-icon>
                  </div>
                  <div class="title-group">
                    <h3>Pipeline 流程分析</h3>
                    <p>完整的数据采集与分析流程</p>
                  </div>
                </div>
                <el-tag :type="getTagType(pipelineStatus.status)" effect="dark" round>
                  {{ getStatusText(pipelineStatus.status) }}
                </el-tag>
              </div>
              
              <div class="card-body">
                <PipelineStatusCard 
                  v-if="showPipelineStatus"
                  :status="pipelineStatus.status"
                  :progress="pipelineStatus.progress"
                  :current-step="pipelineStatus.current_step"
                  :message="pipelineStatus.message"
                  :duration="pipelineStatus.duration_seconds"
                />
                
                <div class="stats-row" v-if="pipelineStats.repo_count">
                  <div class="stat-item">
                    <span class="stat-value">{{ pipelineStats.repo_count }}</span>
                    <span class="stat-label">分析仓库</span>
                  </div>
                  <div class="stat-divider"></div>
                  <div class="stat-item">
                    <span class="stat-value">{{ pipelineStats.opportunity_count }}</span>
                    <span class="stat-label">发现商机</span>
                  </div>
                </div>
                
                <div class="action-row">
                  <el-button 
                    type="primary" 
                    size="large"
                    @click="handleRunPipeline"
                    :loading="isRunningPipeline"
                    :disabled="isRunningPipeline"
                    class="primary-btn"
                  >
                    <el-icon><VideoPlay /></el-icon>
                    {{ isRunningPipeline ? '执行中...' : '运行分析' }}
                  </el-button>
                  <el-button 
                    size="large"
                    @click="refreshPipeline"
                    :loading="isRefreshingPipeline"
                    class="secondary-btn"
                  >
                    <el-icon><Refresh /></el-icon>
                    刷新状态
                  </el-button>
                </div>
              </div>
            </div>
            
            <!-- 右侧快捷入口 -->
            <div class="side-cards">
              <div class="quick-card" @click="router.push('/trending')">
                <div class="quick-icon blue">
                  <el-icon :size="24"><DataLine /></el-icon>
                </div>
                <div class="quick-content">
                  <h4>技术趋势</h4>
                  <p>查看 GitHub Trending</p>
                </div>
                <el-icon class="quick-arrow"><ArrowRight /></el-icon>
              </div>
              
              <div class="quick-card" @click="router.push('/trend-analysis')">
                <div class="quick-icon purple">
                  <el-icon :size="24"><DataAnalysis /></el-icon>
                </div>
                <div class="quick-content">
                  <h4>分析报告</h4>
                  <p>查看 Pipeline 分析结果</p>
                </div>
                <el-icon class="quick-arrow"><ArrowRight /></el-icon>
              </div>
            </div>
          </div>
        </div>
        
        <!-- Tab 2: 多智能体分析 -->
        <div v-show="activeTab === 'agent'" class="tab-content">
          <div class="content-grid">
            <!-- 左侧主卡片 -->
            <div class="main-card">
              <div class="card-header">
                <div class="header-left">
                  <div class="icon-box green">
                    <el-icon :size="28"><Grid /></el-icon>
                  </div>
                  <div class="title-group">
                    <h3>多Agent 智能分析</h3>
                    <p>AI驱动的多维分析系统</p>
                  </div>
                </div>
                <el-tag :type="agentStatus?.all_available ? 'success' : 'warning'" effect="dark" round>
                  {{ agentStatus?.all_available ? '全部可用' : '部分可用' }}
                </el-tag>
              </div>
              
              <div class="card-body">
                <div class="agent-grid" v-if="agentStatus?.agents">
                  <div 
                    v-for="(available, name) in agentStatus.agents" 
                    :key="name"
                    :class="['agent-item', { active: available }]"
                  >
                    <div class="agent-icon" :class="{ active: available }">
                      <el-icon :size="20"><component :is="getAgentIcon(name)" /></el-icon>
                    </div>
                    <span class="agent-name">{{ getAgentDisplayName(name) }}</span>
                    <div class="agent-status-dot" :class="{ active: available }"></div>
                  </div>
                </div>
                
                <div class="action-row">
                  <el-button 
                    type="primary" 
                    size="large"
                    @click="handleRunMultiAgent"
                    :loading="isRunningAgent"
                    :disabled="isRunningAgent"
                    class="primary-btn green"
                  >
                    <el-icon><MagicStick /></el-icon>
                    {{ isRunningAgent ? '分析中...' : '执行分析' }}
                  </el-button>
                  <el-button 
                    size="large"
                    @click="refreshMultiAgent"
                    :loading="isRefreshingAgent"
                    class="secondary-btn"
                  >
                    <el-icon><Refresh /></el-icon>
                    刷新状态
                  </el-button>
                </div>
                
                <div class="view-result-btn" v-if="agentResult && hasAgentResult">
                  <el-button type="success" size="large" @click="router.push('/multi-agent-result')">
                    <el-icon><DataAnalysis /></el-icon>
                    查看完整分析结果
                  </el-button>
                </div>
              </div>
            </div>
            
            <!-- 右侧快捷入口 -->
            <div class="side-cards">
              <div class="quick-card" @click="router.push('/multi-agent-result')">
                <div class="quick-icon green">
                  <el-icon :size="24"><DataAnalysis /></el-icon>
                </div>
                <div class="quick-content">
                  <h4>Agent结果</h4>
                  <p>查看分析报告</p>
                </div>
                <el-icon class="quick-arrow"><ArrowRight /></el-icon>
              </div>
            </div>
          </div>
        </div>
        
        <!-- Tab 3: 每日行业情报 -->
        <div v-show="activeTab === 'intelligence'" class="tab-content">
          <div class="content-grid">
            <!-- 左侧主卡片 -->
            <div class="main-card">
              <div class="card-header">
                <div class="header-left">
                  <div class="icon-box orange">
                    <el-icon :size="28"><Reading /></el-icon>
                  </div>
                  <div class="title-group">
                    <h3>每日行业情报</h3>
                    <p>AI生成的行业情报简报</p>
                  </div>
                </div>
                <el-tag type="info" effect="dark" round>
                  {{ intelligence.date || '未生成' }}
                </el-tag>
              </div>
              
              <div class="card-body">
                <div class="intelligence-cards">
                  <div class="intel-card" :class="{ generated: intelligence.ai_summary }">
                    <div class="intel-icon blue">
                      <el-icon :size="28"><Cpu /></el-icon>
                    </div>
                    <div class="intel-info">
                      <h4>AI领域情报</h4>
                      <p>{{ intelligence.ai_summary ? '已生成最新情报' : '暂无数据' }}</p>
                    </div>
                    <el-tag v-if="intelligence.ai_summary" type="success" size="small" effect="dark" round>已生成</el-tag>
                    <el-tag v-else type="info" size="small" effect="plain" round>未生成</el-tag>
                  </div>
                  
                  <div class="intel-card" :class="{ generated: intelligence.industrial_summary }">
                    <div class="intel-icon green">
                      <el-icon :size="28"><Setting /></el-icon>
                    </div>
                    <div class="intel-info">
                      <h4>科学仪器软件情报</h4>
                      <p>{{ intelligence.industrial_summary ? '已生成最新情报' : '暂无数据' }}</p>
                    </div>
                    <el-tag v-if="intelligence.industrial_summary" type="success" size="small" effect="dark" round>已生成</el-tag>
                    <el-tag v-else type="info" size="small" effect="plain" round>未生成</el-tag>
                  </div>
                </div>
                
                <div class="action-row">
                  <el-button 
                    type="primary" 
                    size="large"
                    @click="router.push('/intelligence')"
                    class="primary-btn orange"
                  >
                    <el-icon><Reading /></el-icon>
                    查看完整情报
                  </el-button>
                  <el-button 
                    size="large"
                    @click="refreshIntelligence"
                    :loading="isRefreshingIntelligence"
                    class="secondary-btn"
                  >
                    <el-icon><Refresh /></el-icon>
                    刷新状态
                  </el-button>
                </div>
              </div>
            </div>
            
            <!-- 右侧说明 -->
            <div class="side-cards">
              <div class="info-card">
                <div class="info-header">
                  <el-icon :size="20" color="#E6A23C"><InfoFilled /></el-icon>
                  <span>情报说明</span>
                </div>
                <div class="info-content">
                  <p>AI情报：覆盖大模型、基础设施、应用、商业化、开源生态、政策监管</p>
                  <p>科学仪器情报：聚焦光谱检测、色谱软件、质谱分析、实验室自动化</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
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
  DataLine,
  ArrowRight,
  Cpu,
  Setting,
  InfoFilled
} from '@element-plus/icons-vue'
import Header from '../components/Header.vue'
import PipelineStatusCard from '../components/PipelineStatusCard.vue'
import { api } from '../services/api'

const router = useRouter()

const activeTab = ref('trend')
const lastUpdated = ref('')
const error = ref<string | null>(null)

const tabs = [
  { key: 'trend', name: '趋势分析', desc: 'Pipeline数据采集', icon: TrendCharts, gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' },
  { key: 'agent', name: '多智能体分析', desc: 'AI多维决策', icon: Grid, gradient: 'linear-gradient(135deg, #11998e 0%, #38ef7d 100%)' },
  { key: 'intelligence', name: '每日行业情报', desc: 'AI情报简报', icon: Reading, gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)' }
]

// Pipeline相关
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
const isRunningPipeline = ref(false)
const isRefreshingPipeline = ref(false)
const showPipelineStatus = ref(false)

// Agent相关
const agentStatus = ref<any>(null)
const agentLastUpdated = ref('')
const agentResult = ref<any>(null)
const isRunningAgent = ref(false)
const isRefreshingAgent = ref(false)

// Intelligence相关
const intelligence = ref({
  date: '',
  ai_summary: '',
  industrial_summary: ''
})
const isRefreshingIntelligence = ref(false)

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

// Pipeline方法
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

let pipelinePollingTimer: number | null = null

const startPipelinePolling = () => {
  if (pipelinePollingTimer) {
    clearInterval(pipelinePollingTimer)
  }
  
  pipelinePollingTimer = window.setInterval(async () => {
    try {
      const status = await api.getPipelineStatus()
      pipelineStatus.value = status
      
      if (status.status === 'completed' || status.status === 'failed') {
        if (pipelinePollingTimer) {
          clearInterval(pipelinePollingTimer)
          pipelinePollingTimer = null
        }
        pipelineLastUpdated.value = new Date().toLocaleString()
        
        if (status.status === 'completed') {
          const trending = await api.getTrending()
          const opportunities = await api.getOpportunities()
          pipelineStats.value = {
            repo_count: trending.length,
            opportunity_count: opportunities.length
          }
          ElMessage.success('Pipeline 执行完成')
        }
      }
    } catch (err) {
      console.error('Pipeline polling error:', err)
    }
  }, 2000)
}

// Agent方法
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

const getAgentIcon = (name: string) => {
  const iconMap: Record<string, any> = {
    'trend_agent': TrendCharts,
    'intelligence_agent': DataAnalysis,
    'opportunity_agent': MagicStick,
    'risk_agent': Document,
    'report_agent': Document,
    'meta_agent': Grid
  }
  return iconMap[name] || Grid
}

const getAgentDisplayName = (name: string) => {
  const nameMap: Record<string, string> = {
    'trend_agent': '趋势Agent',
    'intelligence_agent': '情报Agent',
    'opportunity_agent': '商机Agent',
    'risk_agent': '风险Agent',
    'report_agent': '报告Agent',
    'meta_agent': 'Meta Agent'
  }
  return nameMap[name] || name
}

// Intelligence方法
const refreshIntelligence = async () => {
  isRefreshingIntelligence.value = true
  try {
    const data = await api.getIntelligence()
    intelligence.value = data
    lastUpdated.value = new Date().toLocaleString()
    ElMessage.success('情报已刷新')
  } catch (err) {
    console.error('Failed to refresh intelligence:', err)
    ElMessage.error('刷新失败')
  } finally {
    isRefreshingIntelligence.value = false
  }
}

// 通用方法
const getStatusText = (status: string) => {
  const statusMap: Record<string, string> = {
    'idle': '空闲',
    'running': '运行中',
    'completed': '已完成',
    'failed': '失败'
  }
  return statusMap[status] || status
}

const getTagType = (status: string) => {
  const typeMap: Record<string, string> = {
    'idle': 'info',
    'running': 'warning',
    'completed': 'success',
    'failed': 'danger'
  }
  return typeMap[status] || 'info'
}

onMounted(() => {
  refreshPipeline()
  refreshMultiAgent()
  refreshIntelligence()
})

onUnmounted(() => {
  if (pipelinePollingTimer) {
    clearInterval(pipelinePollingTimer)
  }
})
</script>

<style scoped>
.dashboard-page {
  width: 100%;
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
}

.container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 32px 24px;
}

/* 页面标题 */
.page-header {
  text-align: center;
  margin-bottom: 40px;
}

.main-title {
  font-size: 36px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0 0 12px 0;
  letter-spacing: -0.5px;
}

.sub-title {
  font-size: 16px;
  color: #6b7280;
  margin: 0;
}

/* Tab导航 */
.tab-navigation {
  display: flex;
  gap: 16px;
  margin-bottom: 32px;
  padding: 8px;
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
}

.tab-item {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px 24px;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  background: transparent;
  border: 2px solid transparent;
}

.tab-item:hover {
  background: #f8fafc;
}

.tab-item.active {
  background: #fff;
  border-color: #e5e7eb;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.tab-icon-wrapper {
  width: 52px;
  height: 52px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
}

.tab-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.tab-name {
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
}

.tab-desc {
  font-size: 13px;
  color: #9ca3af;
}

/* Tab内容 */
.tab-content-wrapper {
  background: #fff;
  border-radius: 20px;
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.06);
  overflow: hidden;
}

.tab-content {
  padding: 32px;
}

.content-grid {
  display: grid;
  grid-template-columns: 1fr 320px;
  gap: 24px;
}

/* 主卡片 */
.main-card {
  background: #fff;
  border-radius: 16px;
  border: 1px solid #e5e7eb;
  overflow: hidden;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24px;
  background: linear-gradient(to right, #fafbfc, #fff);
  border-bottom: 1px solid #f0f0f0;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.icon-box {
  width: 56px;
  height: 56px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.icon-box.blue {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.icon-box.green {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
}

.icon-box.orange {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.title-group h3 {
  margin: 0 0 4px 0;
  font-size: 20px;
  font-weight: 600;
  color: #1f2937;
}

.title-group p {
  margin: 0;
  font-size: 14px;
  color: #6b7280;
}

.card-body {
  padding: 24px;
}

/* 统计行 */
.stats-row {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 32px;
  padding: 20px;
  background: #f8fafc;
  border-radius: 12px;
  margin-bottom: 24px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.stat-value {
  font-size: 32px;
  font-weight: 700;
  color: #1f2937;
}

.stat-label {
  font-size: 13px;
  color: #6b7280;
}

.stat-divider {
  width: 1px;
  height: 40px;
  background: #e5e7eb;
}

/* Agent网格 */
.agent-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 24px;
}

.agent-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 16px;
  background: #f8fafc;
  border-radius: 10px;
  border: 1px solid transparent;
  transition: all 0.2s;
}

.agent-item.active {
  background: #f0fdf4;
  border-color: #86efac;
}

.agent-icon {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #e5e7eb;
  color: #9ca3af;
}

.agent-icon.active {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  color: #fff;
}

.agent-name {
  flex: 1;
  font-size: 14px;
  font-weight: 500;
  color: #4b5563;
}

.agent-status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #d1d5db;
}

.agent-status-dot.active {
  background: #22c55e;
  box-shadow: 0 0 8px rgba(34, 197, 94, 0.5);
}

/* 情报卡片 */
.intelligence-cards {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 24px;
}

.intel-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  background: #f8fafc;
  border-radius: 12px;
  border: 1px solid transparent;
  transition: all 0.2s;
}

.intel-card.generated {
  background: #f0fdf4;
  border-color: #86efac;
}

.intel-icon {
  width: 52px;
  height: 52px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.intel-icon.blue {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.intel-icon.green {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
}

.intel-info {
  flex: 1;
}

.intel-info h4 {
  margin: 0 0 4px 0;
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
}

.intel-info p {
  margin: 0;
  font-size: 13px;
  color: #6b7280;
}

/* 操作按钮 */
.action-row {
  display: flex;
  gap: 12px;
}

.primary-btn {
  flex: 1;
  height: 48px;
  font-size: 15px;
  font-weight: 600;
  border-radius: 10px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
}

.primary-btn.green {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
}

.primary-btn.orange {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.secondary-btn {
  height: 48px;
  font-size: 15px;
  border-radius: 10px;
  background: #fff;
  border: 1px solid #e5e7eb;
  color: #4b5563;
}

.secondary-btn:hover {
  background: #f8fafc;
  border-color: #d1d5db;
}

.view-result-btn {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
  text-align: center;
}

/* 侧边卡片 */
.side-cards {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.quick-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  background: #fff;
  border-radius: 12px;
  border: 1px solid #e5e7eb;
  cursor: pointer;
  transition: all 0.3s ease;
}

.quick-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
  border-color: #d1d5db;
}

.quick-icon {
  width: 48px;
  height: 48px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}

.quick-icon.blue {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.quick-icon.green {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
}

.quick-icon.purple {
  background: linear-gradient(135deg, #a855f7 0%, #6366f1 100%);
}

.quick-icon.red {
  background: linear-gradient(135deg, #f87171 0%, #ef4444 100%);
}

.quick-content {
  flex: 1;
}

.quick-content h4 {
  margin: 0 0 4px 0;
  font-size: 15px;
  font-weight: 600;
  color: #1f2937;
}

.quick-content p {
  margin: 0;
  font-size: 13px;
  color: #6b7280;
}

.quick-arrow {
  color: #d1d5db;
  transition: transform 0.2s;
}

.quick-card:hover .quick-arrow {
  transform: translateX(4px);
  color: #9ca3af;
}

/* 信息卡片 */
.info-card {
  padding: 20px;
  background: #fffbeb;
  border-radius: 12px;
  border: 1px solid #fcd34d;
}

.info-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
  font-weight: 600;
  color: #92400e;
}

.info-content p {
  margin: 0 0 8px 0;
  font-size: 13px;
  color: #78350f;
  line-height: 1.6;
}

.info-content p:last-child {
  margin-bottom: 0;
}

/* 响应式 */
@media (max-width: 1024px) {
  .content-grid {
    grid-template-columns: 1fr;
  }
  
  .side-cards {
    flex-direction: row;
    flex-wrap: wrap;
  }
  
  .quick-card {
    flex: 1;
    min-width: 200px;
  }
}

@media (max-width: 768px) {
  .container {
    padding: 16px;
  }
  
  .main-title {
    font-size: 28px;
  }
  
  .tab-navigation {
    flex-direction: column;
  }
  
  .tab-item {
    padding: 16px;
  }
  
  .tab-content {
    padding: 20px;
  }
  
  .agent-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .action-row {
    flex-direction: column;
  }
  
  .side-cards {
    flex-direction: column;
  }
  
  .quick-card {
    min-width: 100%;
  }
}
</style>
