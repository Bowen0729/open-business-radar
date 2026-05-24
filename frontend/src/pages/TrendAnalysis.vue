<template>
  <div class="trend-analysis-page">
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
          <h2 class="section-title">趋势分析报告</h2>
          <p class="section-desc">Pipeline 大模型分析生成的商业洞察</p>
        </div>
        
        <div class="action-bar">
          <el-button 
            type="primary" 
            @click="handleRunPipeline"
            :loading="isRunningPipeline"
            :disabled="isRunningPipeline"
          >
            <el-icon><VideoPlay /></el-icon>
            {{ isRunningPipeline ? '分析中...' : '执行分析' }}
          </el-button>
          
          <el-button 
            type="default" 
            @click="loadData"
            :loading="isRefreshing"
          >
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>
      </section>
      
      <div v-if="loading" class="loading-state">
        <el-skeleton :rows="10" animated />
      </div>
      
      <div v-else-if="!hasData" class="empty-state">
        <el-empty description="暂无分析结果，请先执行 Pipeline 分析">
          <el-button type="primary" @click="handleRunPipeline">
            <el-icon><VideoPlay /></el-icon>
            执行分析
          </el-button>
        </el-empty>
      </div>
      
      <div v-else class="content-wrapper">
        <div class="summary-section" v-if="dailyInsight?.summary">
          <el-card class="summary-card">
            <template #header>
              <div class="card-header">
                <el-icon :size="24" color="#409EFF"><DataAnalysis /></el-icon>
                <h3>今日洞察摘要</h3>
                <el-tag v-if="dailyInsight.date" type="info" size="small">
                  {{ dailyInsight.date }}
                </el-tag>
              </div>
            </template>
            <p class="summary-text">{{ dailyInsight.summary }}</p>
            <div class="stats-row">
              <div class="stat-item">
                <span class="stat-value">{{ dailyInsight.total_repos || 0 }}</span>
                <span class="stat-label">总项目数</span>
              </div>
              <div class="stat-item">
                <span class="stat-value">{{ dailyInsight.analyzed_repos || 0 }}</span>
                <span class="stat-label">已分析</span>
              </div>
              <div class="stat-item">
                <span class="stat-value high">{{ dailyInsight.high_potential_count || 0 }}</span>
                <span class="stat-label">高潜力项目</span>
              </div>
            </div>
          </el-card>
        </div>
        
        <div class="grid-section">
          <el-card class="opportunities-card">
            <template #header>
              <div class="card-header">
                <el-icon :size="24" color="#67C23A"><Opportunity /></el-icon>
                <h3>商业机会分析</h3>
                <el-tag type="success" size="small">
                  {{ opportunities?.length || 0 }} 个机会
                </el-tag>
              </div>
            </template>
            <div class="opportunities-list" v-if="opportunities?.length">
              <div 
                v-for="(item, index) in opportunities" 
                :key="item.repo_name"
                class="opportunity-item"
              >
                <div class="opportunity-header">
                  <span class="opportunity-index">{{ index + 1 }}</span>
                  <a :href="item.repo_url" target="_blank" class="repo-link">
                    {{ item.repo_name }}
                  </a>
                  <el-tag 
                    :type="item.business_potential === 'high' ? 'success' : 'warning'" 
                    size="small"
                  >
                    {{ item.business_potential === 'high' ? '高潜力' : '中潜力' }}
                  </el-tag>
                  <el-tag type="info" size="small">{{ item.language }}</el-tag>
                </div>
                
                <div class="opportunity-body">
                  <p class="opportunity-summary">{{ item.summary }}</p>
                  
                  <div class="opportunity-details">
                    <div class="detail-row">
                      <span class="detail-label">目标用户:</span>
                      <span class="detail-value">{{ item.target_users }}</span>
                    </div>
                    <div class="detail-row">
                      <span class="detail-label">变现方式:</span>
                      <span class="detail-value">{{ item.monetization }}</span>
                    </div>
                    <div class="detail-row">
                      <span class="detail-label">推荐理由:</span>
                      <span class="detail-value">{{ item.reason }}</span>
                    </div>
                  </div>
                  
                  <div class="opportunity-stats">
                    <div class="stat">
                      <el-icon><Star /></el-icon>
                      <span>{{ formatNumber(item.stars) }}</span>
                    </div>
                    <div class="stat">
                      <el-icon><TrendCharts /></el-icon>
                      <span>+{{ formatNumber(item.stars_today) }} 今日</span>
                    </div>
                    <div class="stat">
                      <el-icon><TrendCharts /></el-icon>
                      <span>{{ (item.opportunity_score * 100).toFixed(0) }}分</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
            <el-empty v-else description="暂无商业机会数据" />
          </el-card>
          
          <div class="side-cards">
            <el-card class="top-opportunities-card" v-if="dailyInsight?.top_opportunities?.length">
              <template #header>
                <div class="card-header">
                  <el-icon :size="20" color="#E6A23C"><Trophy /></el-icon>
                  <h4>TOP 5 机会</h4>
                </div>
              </template>
              <div class="top-list">
                <div 
                  v-for="(item, index) in dailyInsight.top_opportunities" 
                  :key="item.repo_name"
                  class="top-item"
                >
                  <span class="top-rank" :class="'rank-' + (index + 1)">{{ index + 1 }}</span>
                  <div class="top-info">
                    <span class="top-name">{{ getRepoShortName(item.repo_name) }}</span>
                    <span class="top-summary">{{ item.summary }}</span>
                  </div>
                  <el-tag type="success" size="small">{{ (item.opportunity_score * 100).toFixed(0) }}分</el-tag>
                </div>
              </div>
            </el-card>
            
            <el-card class="languages-card" v-if="dailyInsight?.top_languages?.length">
              <template #header>
                <div class="card-header">
                  <el-icon :size="20" color="#909399"><Collection /></el-icon>
                  <h4>热门语言</h4>
                </div>
              </template>
              <div class="language-list">
                <div 
                  v-for="lang in dailyInsight.top_languages" 
                  :key="lang.language"
                  class="language-item"
                >
                  <span class="lang-name">{{ lang.language }}</span>
                  <el-progress 
                    :percentage="getLanguagePercentage(lang.count)" 
                    :stroke-width="8"
                    :show-text="false"
                  />
                  <span class="lang-count">{{ lang.count }}</span>
                </div>
              </div>
            </el-card>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import Header from '../components/Header.vue'
import { api } from '../services/api'
import { 
  VideoPlay, 
  Refresh, 
  DataAnalysis, 
  Opportunity,
  Star,
  TrendCharts,
  Trophy,
  Collection
} from '@element-plus/icons-vue'

interface DailyInsight {
  date: string
  summary: string
  total_repos: number
  analyzed_repos: number
  high_potential_count: number
  top_languages: Array<{ language: string; count: number }>
  top_opportunities: Array<{ repo_name: string; opportunity_score: number; summary: string }>
}

interface Opportunity {
  repo_name: string
  repo_url: string
  description: string
  language: string
  stars: number
  stars_today: number
  summary: string
  target_users: string
  monetization: string
  reason: string
  business_potential: string
  opportunity_score: number
}

const loading = ref(true)
const isRefreshing = ref(false)
const isRunningPipeline = ref(false)
const error = ref('')
const lastUpdated = ref('')
const dailyInsight = ref<DailyInsight | null>(null)
const opportunities = ref<Opportunity[]>([])

const hasData = computed(() => {
  return dailyInsight.value || opportunities.value?.length > 0
})

const loadData = async () => {
  isRefreshing.value = true
  error.value = ''
  
  try {
    const [insightData, oppData] = await Promise.all([
      api.getDailyInsight(),
      api.getOpportunities()
    ])
    
    dailyInsight.value = insightData
    opportunities.value = oppData
    
    if (insightData?.date) {
      lastUpdated.value = insightData.date
    }
  } catch (e: any) {
    error.value = e.message || '加载数据失败'
  } finally {
    loading.value = false
    isRefreshing.value = false
  }
}

const handleRunPipeline = async () => {
  isRunningPipeline.value = true
  error.value = ''
  
  try {
    await api.runPipeline()
    await loadData()
  } catch (e: any) {
    error.value = e.message || '执行分析失败'
  } finally {
    isRunningPipeline.value = false
  }
}

const formatNumber = (num: number) => {
  if (num >= 1000) {
    return (num / 1000).toFixed(1) + 'k'
  }
  return num.toString()
}

const getRepoShortName = (fullName: string) => {
  const parts = fullName.split('/')
  return parts[parts.length - 1]
}

const getLanguagePercentage = (count: number) => {
  if (!dailyInsight.value?.analyzed_repos) return 0
  return Math.round((count / dailyInsight.value.analyzed_repos) * 100)
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.trend-analysis-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
}

.container {
  max-width: 1400px;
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

.action-bar {
  display: flex;
  gap: 12px;
  align-items: center;
}

.loading-state,
.empty-state {
  padding: 60px 0;
  text-align: center;
}

.content-wrapper {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.summary-section {
  margin-bottom: 8px;
}

.summary-card {
  border-radius: 12px;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 12px;
}

.card-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.card-header h4 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.summary-text {
  font-size: 15px;
  line-height: 1.8;
  color: #606266;
  margin-bottom: 20px;
}

.stats-row {
  display: flex;
  gap: 40px;
  padding-top: 16px;
  border-top: 1px solid #ebeef5;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #409EFF;
}

.stat-value.high {
  color: #67C23A;
}

.stat-label {
  font-size: 13px;
  color: #909399;
  margin-top: 4px;
}

.grid-section {
  display: grid;
  grid-template-columns: 1fr 360px;
  gap: 24px;
}

.opportunities-card {
  border-radius: 12px;
}

.opportunities-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.opportunity-item {
  padding: 16px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #ebeef5;
  transition: all 0.3s;
}

.opportunity-item:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  border-color: #409EFF;
}

.opportunity-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.opportunity-index {
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #409EFF;
  color: white;
  border-radius: 50%;
  font-size: 12px;
  font-weight: 600;
}

.repo-link {
  font-size: 15px;
  font-weight: 600;
  color: #409EFF;
  text-decoration: none;
}

.repo-link:hover {
  text-decoration: underline;
}

.opportunity-body {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.opportunity-summary {
  font-size: 14px;
  color: #303133;
  font-weight: 500;
  margin: 0;
}

.opportunity-details {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.detail-row {
  display: flex;
  gap: 8px;
  font-size: 13px;
}

.detail-label {
  color: #909399;
  min-width: 70px;
}

.detail-value {
  color: #606266;
  flex: 1;
}

.opportunity-stats {
  display: flex;
  gap: 20px;
  padding-top: 12px;
  border-top: 1px dashed #dcdfe6;
}

.opportunity-stats .stat {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #606266;
}

.opportunity-stats .stat .el-icon {
  color: #909399;
}

.side-cards {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.top-opportunities-card,
.languages-card {
  border-radius: 12px;
}

.top-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.top-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px;
  background: #f8f9fa;
  border-radius: 6px;
}

.top-rank {
  width: 22px;
  height: 22px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  font-size: 12px;
  font-weight: 600;
  background: #909399;
  color: white;
}

.top-rank.rank-1 {
  background: linear-gradient(135deg, #FFD700, #FFA500);
}

.top-rank.rank-2 {
  background: linear-gradient(135deg, #C0C0C0, #A8A8A8);
}

.top-rank.rank-3 {
  background: linear-gradient(135deg, #CD7F32, #8B4513);
}

.top-info {
  flex: 1;
  min-width: 0;
}

.top-name {
  display: block;
  font-size: 13px;
  font-weight: 600;
  color: #303133;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.top-summary {
  display: block;
  font-size: 12px;
  color: #909399;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.language-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.language-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.lang-name {
  min-width: 80px;
  font-size: 13px;
  color: #606266;
}

.language-item .el-progress {
  flex: 1;
}

.lang-count {
  min-width: 30px;
  font-size: 13px;
  color: #909399;
  text-align: right;
}

@media (max-width: 1200px) {
  .grid-section {
    grid-template-columns: 1fr;
  }
  
  .side-cards {
    flex-direction: row;
  }
  
  .top-opportunities-card,
  .languages-card {
    flex: 1;
  }
}

@media (max-width: 768px) {
  .container {
    padding: 16px;
  }
  
  .stats-row {
    gap: 20px;
  }
  
  .stat-value {
    font-size: 24px;
  }
  
  .side-cards {
    flex-direction: column;
  }
}
</style>
