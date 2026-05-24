<template>
  <div class="detail">
    <Header :last-updated="lastUpdated" :show-nav="true" />
    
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
          <el-card shadow="hover" class="detail-card">
            <template #header>
              <div class="card-header">
                <h2 class="repo-name">{{ opportunityDetail?.repoName }}</h2>
                <el-button type="primary" @click="goBack">返回</el-button>
              </div>
            </template>
            <div class="card-content">
              <div class="summary-section">
                <h3 class="section-subtitle">项目摘要</h3>
                <p class="summary">{{ opportunityDetail?.summary }}</p>
              </div>
              
              <div class="info-section">
                <h3 class="section-subtitle">目标用户</h3>
                <div class="tag-list">
                  <el-tag v-for="(user, index) in opportunityDetail?.targetUsers" :key="index" size="medium">
                    {{ user }}
                  </el-tag>
                </div>
              </div>
              
              <div class="info-section">
                <h3 class="section-subtitle">可提供服务</h3>
                <div class="tag-list">
                  <el-tag v-for="(service, index) in opportunityDetail?.possibleServices" :key="index" size="medium" type="success">
                    {{ service }}
                  </el-tag>
                </div>
              </div>
              
              <div class="info-section">
                <h3 class="section-subtitle">变现方式</h3>
                <div class="tag-list">
                  <el-tag v-for="(method, index) in opportunityDetail?.monetizationMethods" :key="index" size="medium" type="warning">
                    {{ method }}
                  </el-tag>
                </div>
              </div>
            </div>
          </el-card>
        </section>
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import Header from '../components/Header.vue'
import { useOpportunityStore } from '../store/opportunity'

const router = useRouter()
const route = useRoute()
const store = useOpportunityStore()
const lastUpdated = ref('')

const opportunityDetail = computed(() => store.opportunityDetail)
const loading = computed(() => store.loading)
const error = computed(() => store.error)

const goBack = () => {
  router.back()
}

onMounted(async () => {
  const repo = route.params.repo as string
  try {
    await store.fetchOpportunityDetail(repo)
    lastUpdated.value = new Date().toLocaleString()
  } catch (error) {
    console.error('Failed to load opportunity detail:', error)
  }
})
</script>

<style scoped>
.detail {
  width: 100%;
  min-height: 100vh;
  background-color: #f5f7fa;
}

.container {
  max-width: 1000px;
  margin: 0 auto;
  padding: 24px;
}

.section {
  margin-bottom: 32px;
}

.detail-card {
  width: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.repo-name {
  margin: 0;
  font-size: 20px;
  font-weight: bold;
  color: #333;
}

.card-content {
  padding: 24px;
}

.summary-section {
  margin-bottom: 24px;
}

.info-section {
  margin-bottom: 24px;
}

.section-subtitle {
  font-size: 16px;
  font-weight: bold;
  margin-bottom: 12px;
  color: #333;
}

.summary {
  line-height: 1.6;
  color: #666;
  margin: 0;
}

.tag-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.error-alert {
  margin-bottom: 24px;
}

@media (max-width: 768px) {
  .container {
    padding: 16px;
  }
  
  .repo-name {
    font-size: 18px;
  }
  
  .card-content {
    padding: 16px;
  }
}
</style>