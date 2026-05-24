<template>
  <div class="multi-agent-result-page">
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
      
      <section class="section header-section">
        <div class="section-header">
          <h2 class="section-title">多Agent 分析结果</h2>
          <p class="section-desc">AI智能分析生成的洞察报告</p>
        </div>
        
        <div class="action-bar">
          <el-button 
            type="primary" 
            @click="handleRunMultiAgent"
            :loading="isRunningAgent"
            :disabled="isRunningAgent"
          >
            <el-icon><MagicStick /></el-icon>
            {{ isRunningAgent ? '分析中...' : '重新分析' }}
          </el-button>
          
          <el-button 
            type="default" 
            @click="loadAgentResult"
            :loading="isRefreshing"
          >
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
          
          <el-tag v-if="agentResult?.meta?.confidence" :type="getConfidenceType(agentResult.meta.confidence)">
            置信度: {{ agentResult.meta.confidence }}
          </el-tag>
        </div>
      </section>
      
      <div v-if="!hasResult && !isRunningAgent" class="empty-state">
        <el-empty description="暂无分析结果，请先执行多Agent分析">
          <el-button type="primary" @click="handleRunMultiAgent">
            <el-icon><MagicStick /></el-icon>
            执行分析
          </el-button>
        </el-empty>
      </div>
      
      <div v-else class="result-grid">
        <!-- 趋势分析 -->
        <el-card class="result-card" v-if="agentResult?.trend_analysis?.trends?.length">
          <template #header>
            <div class="result-card-header">
              <el-icon :size="24" color="#409EFF"><TrendCharts /></el-icon>
              <h3>趋势分析</h3>
              <el-tag type="info" size="small">
                {{ agentResult.trend_analysis.trends.length }} 个趋势
              </el-tag>
            </div>
          </template>
          <div class="trend-list">
            <div 
              v-for="(trend, index) in agentResult.trend_analysis.trends" 
              :key="index"
              class="trend-item"
            >
              <div class="trend-header">
                <span class="trend-index">{{ index + 1 }}</span>
                <span class="trend-name">{{ trend.name }}</span>
                <div class="trend-tags">
                  <el-tag :type="getStrengthType(trend.strength)" size="small">
                    {{ trend.strength }}
                  </el-tag>
                  <el-tag type="info" size="small">{{ trend.source }}</el-tag>
                </div>
              </div>
              <p class="trend-desc">{{ trend.description }}</p>
            </div>
          </div>
        </el-card>
        
        <!-- 产业意义 -->
        <el-card class="result-card" v-if="agentResult?.intelligence_analysis?.insights?.length">
          <template #header>
            <div class="result-card-header">
              <el-icon :size="24" color="#67C23A"><Reading /></el-icon>
              <h3>产业意义</h3>
              <el-tag type="info" size="small">
                {{ agentResult.intelligence_analysis.insights.length }} 个洞察
              </el-tag>
            </div>
          </template>
          <div class="insight-list">
            <div 
              v-for="(insight, index) in agentResult.intelligence_analysis.insights" 
              :key="index"
              class="insight-item"
            >
              <div class="insight-header">
                <span class="insight-trend">{{ insight.trend }}</span>
                <el-tag :type="getMaturityType(insight.maturity)" size="small">
                  {{ insight.maturity }}
                </el-tag>
              </div>
              <div class="insight-content">
                <p><strong>驱动因素：</strong>{{ insight.drivers }}</p>
                <p><strong>产业影响：</strong>{{ insight.industry_impact }}</p>
              </div>
            </div>
          </div>
        </el-card>
        
        <!-- 商业机会 -->
        <el-card class="result-card" v-if="agentResult?.opportunity_analysis?.opportunities?.length">
          <template #header>
            <div class="result-card-header">
              <el-icon :size="24" color="#E6A23C"><DataAnalysis /></el-icon>
              <h3>商业机会</h3>
              <el-tag type="info" size="small">
                {{ agentResult.opportunity_analysis.opportunities.length }} 个机会
              </el-tag>
            </div>
          </template>
          <div class="opportunity-list">
            <div 
              v-for="(opp, index) in agentResult.opportunity_analysis.opportunities" 
              :key="index"
              class="opportunity-item"
            >
              <div class="opportunity-header">
                <span class="opp-trend">{{ opp.trend }}</span>
                <el-progress 
                  :percentage="opp.score" 
                  :color="getScoreColor(opp.score)"
                  :stroke-width="10"
                  style="width: 120px"
                >
                  <span class="score-text">{{ opp.score }}分</span>
                </el-progress>
              </div>
              <div class="opportunity-content" v-if="opp.has_opportunity">
                <p><strong>机会方向：</strong>{{ opp.idea }}</p>
                <p><strong>目标用户：</strong>{{ opp.target_users }}</p>
                <p><strong>变现方式：</strong>{{ opp.monetization }}</p>
              </div>
            </div>
          </div>
        </el-card>
        
        <!-- 风险评估 -->
        <el-card class="result-card" v-if="agentResult?.risk_analysis?.risks?.length">
          <template #header>
            <div class="result-card-header">
              <el-icon :size="24" color="#F56C6C"><Warning /></el-icon>
              <h3>风险评估</h3>
              <el-tag type="info" size="small">
                {{ agentResult.risk_analysis.risks.length }} 个风险
              </el-tag>
            </div>
          </template>
          <div class="risk-list">
            <div 
              v-for="(risk, index) in agentResult.risk_analysis.risks" 
              :key="index"
              class="risk-item"
            >
              <div class="risk-header">
                <span class="risk-trend">{{ risk.trend }}</span>
                <div class="risk-tags">
                  <el-tag :type="risk.is_hype ? 'danger' : 'success'" size="small">
                    {{ risk.is_hype ? '炒作风险' : '非炒作' }}
                  </el-tag>
                  <el-tag :type="getRiskLevelType(risk.risk_level)" size="small">
                    {{ risk.risk_level }}
                  </el-tag>
                </div>
              </div>
              <p class="risk-reason">{{ risk.reason }}</p>
            </div>
          </div>
        </el-card>
        
        <!-- 综合报告 -->
        <el-card class="result-card full-width" v-if="agentResult?.report?.summary">
          <template #header>
            <div class="result-card-header">
              <el-icon :size="24" color="#909399"><Document /></el-icon>
              <h3>综合报告</h3>
            </div>
          </template>
          <div class="report-content">
            <div class="report-summary">
              <h4>摘要</h4>
              <p>{{ agentResult.report.summary }}</p>
            </div>
            
            <div class="report-sections">
              <div class="report-section" v-if="getTopTrends.length">
                <h4>重要趋势</h4>
                <ul>
                  <li v-for="(trend, index) in getTopTrends" :key="index">
                    {{ trend }}
                  </li>
                </ul>
              </div>
              
              <div class="report-section" v-if="getTopOpportunities.length">
                <h4>值得关注机会</h4>
                <ul>
                  <li v-for="(opp, index) in getTopOpportunities" :key="index">
                    {{ opp }}
                  </li>
                </ul>
              </div>
              
              <div class="report-section" v-if="agentResult.report.risks">
                <h4>风险提示</h4>
                <p>{{ agentResult.report.risks }}</p>
              </div>
              
              <div class="report-section" v-if="agentResult.report.recommendation">
                <h4>行动建议</h4>
                <p class="recommendation">{{ agentResult.report.recommendation }}</p>
              </div>
            </div>
          </div>
        </el-card>
        
        <!-- 最终决策 -->
        <el-card class="result-card full-width decision-card" v-if="agentResult?.meta?.final_decision">
          <template #header>
            <div class="result-card-header">
              <el-icon :size="24" color="#9C27B0"><MagicStick /></el-icon>
              <h3>最终决策</h3>
            </div>
          </template>
          <div class="decision-content">
            <p>{{ agentResult.meta.final_decision }}</p>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { 
  TrendCharts, 
  MagicStick, 
  DataAnalysis, 
  Reading, 
  Document,
  Refresh,
  Warning 
} from '@element-plus/icons-vue'
import Header from '../components/Header.vue'
import { api } from '../services/api'

const lastUpdated = ref('')
const error = ref<string | null>(null)
const agentResult = ref<any>(null)
const isRunningAgent = ref(false)
const isRefreshing = ref(false)

const hasResult = computed(() => {
  return agentResult.value && (
    (agentResult.value.trend_analysis?.trends?.length) ||
    (agentResult.value.intelligence_analysis?.insights?.length) ||
    (agentResult.value.opportunity_analysis?.opportunities?.length) ||
    (agentResult.value.risk_analysis?.risks?.length) ||
    (agentResult.value.report?.summary) ||
    (agentResult.value.meta?.final_decision)
  )
})

const getTopTrends = computed(() => {
  const trends = agentResult.value?.report?.top_trends
  if (!trends) return []
  
  let trendList: any[] = []
  if (Array.isArray(trends)) {
    trendList = trends
  } else if (typeof trends === 'string') {
    try {
      const parsed = JSON.parse(trends)
      if (Array.isArray(parsed)) trendList = parsed
    } catch {}
  }
  
  return trendList.map((t: any) => {
    if (typeof t === 'string') return t
    if (t && typeof t === 'object' && t.name) return t.name
    return String(t)
  })
})

const getTopOpportunities = computed(() => {
  const opps = agentResult.value?.report?.top_opportunities
  if (!opps) return []
  
  let oppList: any[] = []
  if (Array.isArray(opps)) {
    oppList = opps
  } else if (typeof opps === 'string') {
    try {
      const parsed = JSON.parse(opps)
      if (Array.isArray(parsed)) oppList = parsed
    } catch {}
  }
  
  return oppList.map((o: any) => {
    if (typeof o === 'string') return o
    if (o && typeof o === 'object') {
      return o.idea || o.trend || o.name || String(o)
    }
    return String(o)
  })
})

const handleRunMultiAgent = async () => {
  try {
    isRunningAgent.value = true
    
    const response = await api.runMultiAgentAnalysis()
    
    if (response.status === 'success') {
      ElMessage.success('多Agent分析完成')
      lastUpdated.value = new Date().toLocaleString()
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
    }, 1000)
  }
}

const loadAgentResult = async () => {
  isRefreshing.value = true
  try {
    const result = await api.getMultiAgentResult()
    agentResult.value = result
    lastUpdated.value = new Date().toLocaleString()
  } catch (err) {
    console.error('Failed to load agent result:', err)
    error.value = '加载分析结果失败'
  } finally {
    isRefreshing.value = false
  }
}

const getStrengthType = (strength: string) => {
  const typeMap: Record<string, string> = {
    'high': 'danger',
    'medium': 'warning',
    'low': 'info'
  }
  return typeMap[strength] || 'info'
}

const getMaturityType = (maturity: string) => {
  const typeMap: Record<string, string> = {
    'early': 'info',
    'growing': 'warning',
    'mature': 'success'
  }
  return typeMap[maturity] || 'info'
}

const getScoreColor = (score: number) => {
  if (score >= 80) return '#67C23A'
  if (score >= 60) return '#E6A23C'
  return '#F56C6C'
}

const getRiskLevelType = (level: string) => {
  const typeMap: Record<string, string> = {
    'high': 'danger',
    'medium': 'warning',
    'low': 'success'
  }
  return typeMap[level] || 'info'
}

const getConfidenceType = (confidence: string) => {
  const typeMap: Record<string, string> = {
    'high': 'success',
    'medium': 'warning',
    'low': 'danger'
  }
  return typeMap[confidence] || 'info'
}

onMounted(async () => {
  await loadAgentResult()
})
</script>

<style scoped>
.multi-agent-result-page {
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
  margin-bottom: 24px;
}

.section-header {
  text-align: center;
  margin-bottom: 16px;
}

.section-title {
  font-size: 28px;
  font-weight: bold;
  margin: 0 0 8px 0;
  color: #333;
}

.section-desc {
  font-size: 14px;
  color: #666;
  margin: 0;
}

.header-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px;
}

.header-section .section-header {
  text-align: left;
  margin-bottom: 0;
}

.action-bar {
  display: flex;
  align-items: center;
  gap: 12px;
}

.empty-state {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
}

.result-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 24px;
}

.result-card {
  height: fit-content;
}

.result-card.full-width {
  grid-column: 1 / -1;
}

.result-card-header {
  display: flex;
  align-items: center;
  gap: 12px;
}

.result-card-header h3 {
  margin: 0;
  font-size: 18px;
  color: #333;
  flex: 1;
}

.trend-list,
.insight-list,
.opportunity-list,
.risk-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.trend-item,
.insight-item,
.opportunity-item,
.risk-item {
  padding: 16px;
  background-color: #f9f9f9;
  border-radius: 8px;
  border-left: 3px solid #409EFF;
}

.trend-header,
.insight-header,
.opportunity-header,
.risk-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.trend-index {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  background-color: #409EFF;
  color: white;
  border-radius: 50%;
  font-size: 12px;
  font-weight: bold;
}

.trend-name,
.insight-trend,
.opp-trend,
.risk-trend {
  font-weight: bold;
  font-size: 16px;
  color: #333;
  flex: 1;
}

.trend-tags,
.risk-tags {
  display: flex;
  gap: 8px;
}

.trend-desc,
.risk-reason {
  margin: 0;
  color: #666;
  line-height: 1.6;
}

.insight-content,
.opportunity-content {
  margin-top: 12px;
}

.insight-content p,
.opportunity-content p {
  margin: 8px 0;
  color: #555;
  line-height: 1.6;
}

.score-text {
  font-size: 12px;
  font-weight: bold;
}

.report-content {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.report-summary {
  padding: 20px;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e7ed 100%);
  border-radius: 8px;
}

.report-summary h4 {
  margin: 0 0 12px 0;
  color: #333;
  font-size: 16px;
}

.report-summary p {
  margin: 0;
  color: #555;
  line-height: 1.8;
  font-size: 15px;
}

.report-sections {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.report-section {
  padding: 16px;
  background-color: #f9f9f9;
  border-radius: 8px;
}

.report-section h4 {
  margin: 0 0 12px 0;
  color: #333;
  font-size: 15px;
}

.report-section p {
  margin: 0;
  color: #555;
  line-height: 1.6;
}

.report-section ul {
  margin: 8px 0 0 0;
  padding-left: 20px;
}

.report-section li {
  margin: 8px 0;
  color: #555;
  line-height: 1.6;
}

.recommendation {
  font-weight: 500;
  color: #409EFF;
}

.decision-card {
  border: 2px solid #9C27B0;
}

.decision-content {
  padding: 24px;
  background: linear-gradient(135deg, #f3e5f5 0%, #e1bee7 100%);
  border-radius: 8px;
}

.decision-content p {
  margin: 0;
  font-size: 18px;
  color: #333;
  line-height: 1.8;
  font-weight: 500;
}

.error-alert {
  margin-bottom: 24px;
}

@media (max-width: 1024px) {
  .result-grid {
    grid-template-columns: 1fr;
  }
  
  .report-sections {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .container {
    padding: 16px;
  }
  
  .header-section {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .header-section .section-header {
    text-align: center;
    width: 100%;
  }
  
  .action-bar {
    width: 100%;
    justify-content: center;
    flex-wrap: wrap;
  }
  
  .section-title {
    font-size: 24px;
  }
}
</style>
