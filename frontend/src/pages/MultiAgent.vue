<template>
  <div class="multi-agent-page">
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
      
      <section class="section">
        <div class="section-header">
          <h2 class="section-title">多Agent智能分析</h2>
          <div class="header-actions">
            <el-button 
              type="primary" 
              @click="handleRunAnalysis"
              :loading="isRunning"
              :disabled="isRunning"
            >
              {{ isRunning ? '分析中...' : '执行分析' }}
            </el-button>
            <el-button @click="refreshResult">
              刷新结果
            </el-button>
          </div>
        </div>
        
        <PipelineStatusCard 
          v-if="showStatus"
          :status="status"
          :progress="progress"
          :current-step="currentStep"
          :message="message"
        />
      </section>
      
      <section class="section" v-if="agentStatus">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>Agent状态</span>
              <el-tag :type="agentStatus.all_available ? 'success' : 'warning'">
                {{ agentStatus.all_available ? '全部可用' : '部分不可用' }}
              </el-tag>
            </div>
          </template>
          <div class="agent-status-list">
            <div 
              v-for="(available, name) in agentStatus.agents" 
              :key="name"
              class="agent-status-item"
            >
              <span class="agent-name">{{ getAgentDisplayName(name) }}</span>
              <el-tag :type="available ? 'success' : 'danger'" size="small">
                {{ available ? '可用' : '不可用' }}
              </el-tag>
            </div>
          </div>
        </el-card>
      </section>
      
      <section class="section" v-if="result">
        <el-tabs v-model="activeTab" type="card">
          <el-tab-pane label="趋势分析" name="trend">
            <el-card class="result-card">
              <template #header>
                <div class="card-header">
                  <span>技术趋势识别</span>
                  <el-tag :type="getStrengthType(result.trend_analysis?.strength)">
                    {{ result.trend_analysis?.strength || '未知' }}
                  </el-tag>
                </div>
              </template>
              <div class="result-content">
                <h4>识别的趋势：</h4>
                <el-tag 
                  v-for="(trend, index) in result.trend_analysis?.trends" 
                  :key="index"
                  class="trend-tag"
                  type="primary"
                  effect="dark"
                >
                  {{ trend }}
                </el-tag>
                <div v-if="!result.trend_analysis?.trends?.length" class="empty-text">
                  暂无趋势数据
                </div>
              </div>
            </el-card>
          </el-tab-pane>
          
          <el-tab-pane label="产业意义" name="intelligence">
            <el-card class="result-card">
              <template #header>
                <div class="card-header">
                  <span>产业意义分析</span>
                </div>
              </template>
              <div class="result-content">
                <div class="insight-section">
                  <h4>核心洞察：</h4>
                  <p>{{ result.intelligence_analysis?.insight || '暂无数据' }}</p>
                </div>
                <el-divider />
                <div class="insight-section">
                  <h4>产业影响：</h4>
                  <p>{{ result.intelligence_analysis?.industry_impact || '暂无数据' }}</p>
                </div>
              </div>
            </el-card>
          </el-tab-pane>
          
          <el-tab-pane label="商业机会" name="opportunity">
            <el-card class="result-card">
              <template #header>
                <div class="card-header">
                  <span>商业机会评估</span>
                  <el-tag :type="getScoreType(result.opportunity_analysis?.score)">
                    评分: {{ result.opportunity_analysis?.score || 0 }}/100
                  </el-tag>
                </div>
              </template>
              <div class="result-content">
                <div class="opportunity-section">
                  <h4>机会描述：</h4>
                  <p>{{ result.opportunity_analysis?.opportunity || '暂无数据' }}</p>
                </div>
                <el-divider />
                <div class="opportunity-section">
                  <h4>变现方式：</h4>
                  <el-tag type="success" effect="plain">
                    {{ result.opportunity_analysis?.monetization || '未知' }}
                  </el-tag>
                </div>
              </div>
            </el-card>
          </el-tab-pane>
          
          <el-tab-pane label="风险分析" name="risk">
            <el-card class="result-card">
              <template #header>
                <div class="card-header">
                  <span>风险评估</span>
                  <el-tag :type="result.risk_analysis?.is_hype ? 'danger' : 'success'">
                    {{ result.risk_analysis?.is_hype ? '炒作风险' : '相对稳定' }}
                  </el-tag>
                </div>
              </template>
              <div class="result-content">
                <h4>风险描述：</h4>
                <p>{{ result.risk_analysis?.risk || '暂无数据' }}</p>
              </div>
            </el-card>
          </el-tab-pane>
          
          <el-tab-pane label="综合报告" name="report">
            <el-card class="result-card">
              <template #header>
                <div class="card-header">
                  <span>综合分析报告</span>
                </div>
              </template>
              <div class="result-content">
                <h3 class="report-title">{{ result.report?.title || '暂无标题' }}</h3>
                <el-divider />
                <div class="report-section">
                  <h4>摘要：</h4>
                  <p>{{ result.report?.summary || '暂无摘要' }}</p>
                </div>
                <el-divider />
                <div class="report-section">
                  <h4>详细内容：</h4>
                  <div class="report-content-text">
                    {{ result.report?.content || '暂无内容' }}
                  </div>
                </div>
              </div>
            </el-card>
          </el-tab-pane>
        </el-tabs>
      </section>
      
      <div v-else-if="!loading" class="empty-state">
        <el-empty 
          description="暂无分析结果" 
          :image-size="200"
        />
        <p class="empty-text">点击"执行分析"按钮开始多Agent智能分析</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import Header from '../components/Header.vue'
import PipelineStatusCard from '../components/PipelineStatusCard.vue'
import { api } from '../services/api'

const lastUpdated = ref('')
const loading = ref(false)
const error = ref<string | null>(null)
const activeTab = ref('trend')

const isRunning = ref(false)
const showStatus = ref(false)
const status = ref('idle')
const progress = ref(0)
const currentStep = ref('')
const message = ref('')

const result = ref<any>(null)
const agentStatus = ref<any>(null)

const handleRunAnalysis = async () => {
  try {
    isRunning.value = true
    showStatus.value = true
    status.value = 'running'
    progress.value = 0
    currentStep.value = '初始化'
    message.value = '正在启动多Agent分析...'
    
    const response = await api.runMultiAgentAnalysis()
    
    if (response.status === 'success') {
      ElMessage.success('多Agent分析完成')
      result.value = response.data
      lastUpdated.value = new Date().toLocaleString()
      status.value = 'completed'
      progress.value = 100
      currentStep.value = '完成'
      message.value = '分析完成'
    } else {
      ElMessage.error(response.message || '分析失败')
      status.value = 'failed'
      message.value = response.message || '分析失败'
    }
  } catch (err) {
    console.error('Failed to run multi-agent analysis:', err)
    ElMessage.error('执行分析失败')
    status.value = 'failed'
    message.value = '执行失败'
  } finally {
    isRunning.value = false
  }
}

const refreshResult = async () => {
  loading.value = true
  error.value = null
  
  try {
    const data = await api.getMultiAgentResult()
    result.value = data
    lastUpdated.value = new Date().toLocaleString()
    
    if (Object.keys(data).some(key => Object.keys(data[key] || {}).length > 0)) {
      ElMessage.success('数据已刷新')
    }
  } catch (err) {
    console.error('Failed to fetch multi-agent result:', err)
    error.value = '获取分析结果失败'
  } finally {
    loading.value = false
  }
}

const fetchAgentStatus = async () => {
  try {
    const data = await api.getMultiAgentStatus()
    agentStatus.value = data
  } catch (err) {
    console.error('Failed to fetch agent status:', err)
  }
}

const getAgentDisplayName = (name: string) => {
  const nameMap: Record<string, string> = {
    'trend': '趋势分析Agent',
    'intelligence': '产业意义Agent',
    'opportunity': '商业机会Agent',
    'risk': '风险分析Agent',
    'report': '报告生成Agent'
  }
  return nameMap[name] || name
}

const getStrengthType = (strength: string) => {
  const typeMap: Record<string, string> = {
    'high': 'danger',
    'medium': 'warning',
    'low': 'info'
  }
  return typeMap[strength?.toLowerCase()] || 'info'
}

const getScoreType = (score: number) => {
  if (score >= 80) return 'success'
  if (score >= 60) return 'warning'
  return 'danger'
}

onMounted(() => {
  refreshResult()
  fetchAgentStatus()
})
</script>

<style scoped>
.multi-agent-page {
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

.header-actions {
  display: flex;
  gap: 12px;
}

.error-alert {
  margin-bottom: 24px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.agent-status-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 12px;
}

.agent-status-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  background-color: #f9f9f9;
  border-radius: 6px;
}

.agent-name {
  font-weight: 500;
  color: #333;
}

.result-card {
  margin-top: 16px;
}

.result-content {
  line-height: 1.6;
}

.result-content h4 {
  margin: 0 0 12px 0;
  color: #333;
}

.result-content p {
  margin: 0;
  color: #666;
  line-height: 1.8;
}

.trend-tag {
  margin: 4px;
}

.insight-section,
.opportunity-section,
.report-section {
  margin-bottom: 16px;
}

.report-title {
  font-size: 18px;
  font-weight: bold;
  color: #333;
  margin: 0 0 16px 0;
}

.report-content-text {
  white-space: pre-wrap;
  line-height: 1.8;
  color: #666;
}

.empty-state {
  text-align: center;
  padding: 60px 0;
}

.empty-text {
  margin-top: 16px;
  color: #999;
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
  
  .agent-status-list {
    grid-template-columns: 1fr;
  }
}
</style>
