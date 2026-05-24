<template>
  <div class="trending">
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
      
      <el-skeleton v-if="loading" :rows="5" animated />
      
      <template v-else>
        <section class="section">
          <h2 class="section-title">GitHub Trending</h2>
          <TrendingTable :trending-data="trending" />
        </section>
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import Header from '../components/Header.vue'
import TrendingTable from '../components/TrendingTable.vue'
import { useOpportunityStore } from '../store/opportunity'

const store = useOpportunityStore()
const lastUpdated = ref('')

const trending = computed(() => store.trending)
const loading = computed(() => store.loading)
const error = computed(() => store.error)

onMounted(async () => {
  try {
    await store.fetchTrending()
    lastUpdated.value = new Date().toLocaleString()
  } catch (error) {
    console.error('Failed to load trending data:', error)
  }
})
</script>

<style scoped>
.trending {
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

.section-title {
  font-size: 20px;
  font-weight: bold;
  margin-bottom: 16px;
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
}
</style>