<template>
  <el-card class="insight-card" shadow="hover">
    <template #header>
      <div class="card-header">
        <span class="header-icon">📅</span>
        <span class="header-title">今日洞察</span>
        <span class="header-date">({{ date }})</span>
      </div>
    </template>
    <div class="insight-content">
      <p>{{ summary }}</p>
    </div>
  </el-card>
</template>

<script setup lang="ts">
interface Props {
  date: string
  summary: string
}

const props = defineProps<Props>()
</script>

<style scoped>
.insight-card {
  margin-bottom: 24px;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
}

.header-icon {
  font-size: 18px;
}

.header-title {
  font-size: 16px;
  font-weight: bold;
  color: #333;
}

.header-date {
  font-size: 14px;
  color: #666;
  margin-left: 8px;
}

.insight-content {
  margin-top: 12px;
}

.insight-content p {
  line-height: 1.6;
  color: #333;
  margin: 0;
}
</style>