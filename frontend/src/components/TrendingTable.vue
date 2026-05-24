<template>
  <el-table :data="trendingData" style="width: 100%">
    <el-table-column prop="repo_name" label="仓库名称" width="300">
      <template #default="scope">
        <a :href="scope.row.repo_url" target="_blank" class="repo-link">
          {{ scope.row.repo_name }}
        </a>
      </template>
    </el-table-column>
    <el-table-column prop="language" label="语言" width="120">
      <template #default="scope">
        <el-tag size="small">{{ scope.row.language || '-' }}</el-tag>
      </template>
    </el-table-column>
    <el-table-column prop="stars_today" label="今日 Stars" width="120">
      <template #default="scope">
        <span class="stars-today">⭐ {{ scope.row.stars_today }}</span>
      </template>
    </el-table-column>
    <el-table-column prop="stars" label="总 Stars">
      <template #default="scope">
        <span>{{ scope.row.stars.toLocaleString() }}</span>
      </template>
    </el-table-column>
  </el-table>
</template>

<script setup lang="ts">
import { TrendingRepo } from '../store/opportunity'

interface Props {
  trendingData: TrendingRepo[]
}

defineProps<Props>()
</script>

<style scoped>
.repo-link {
  color: #409EFF;
  text-decoration: none;
}

.repo-link:hover {
  text-decoration: underline;
}

.stars-today {
  color: #67C23A;
  font-weight: bold;
}
</style>
