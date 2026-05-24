<template>
  <el-card 
    class="opportunity-card" 
    shadow="hover"
    @click="navigateToDetail"
  >
    <div class="card-content">
      <h3 class="repo-name">{{ opportunity.repo_name }}</h3>
      <div class="score-container">
        <div class="score-item">
          <span class="score-label">📈 今日 Stars:</span>
          <span class="score-value">{{ opportunity.stars_today }}</span>
        </div>
        <div class="score-item">
          <span class="score-label">💰 机会评分:</span>
          <span class="score-value">{{ opportunity.opportunity_score.toFixed(2) }}</span>
        </div>
      </div>
      <div class="potential">
        <el-tag :type="potentialType" size="small">{{ potentialLabel }}</el-tag>
      </div>
      <div class="summary">
        {{ opportunity.summary }}
      </div>
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { Opportunity } from '../store/opportunity'

interface Props {
  opportunity: Opportunity
}

const props = defineProps<Props>()
const router = useRouter()

const potentialType = computed(() => {
  const map: Record<string, string> = {
    high: 'success',
    medium: 'warning',
    low: 'info'
  }
  return map[props.opportunity.business_potential] || 'info'
})

const potentialLabel = computed(() => {
  const map: Record<string, string> = {
    high: '高潜力',
    medium: '中潜力',
    low: '低潜力'
  }
  return map[props.opportunity.business_potential] || '未知'
})

const navigateToDetail = () => {
  router.push(`/opportunity/${props.opportunity.repo_name}`)
}
</script>

<style scoped>
.opportunity-card {
  cursor: pointer;
  transition: transform 0.2s ease;
  margin-bottom: 16px;
}

.opportunity-card:hover {
  transform: translateY(-2px);
}

.card-content {
  padding: 8px;
}

.repo-name {
  margin: 0 0 12px 0;
  font-size: 16px;
  font-weight: bold;
  color: #333;
  word-break: break-all;
}

.score-container {
  display: flex;
  gap: 16px;
  margin-bottom: 12px;
}

.score-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.score-label {
  font-size: 14px;
  color: #666;
}

.score-value {
  font-size: 14px;
  font-weight: bold;
  color: #333;
}

.potential {
  margin-bottom: 8px;
}

.summary {
  font-size: 14px;
  line-height: 1.5;
  color: #666;
}
</style>
