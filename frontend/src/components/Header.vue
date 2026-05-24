<template>
  <div class="header">
    <el-container>
      <el-header height="60px" class="header-container">
        <div class="header-left">
          <el-button 
            type="text" 
            @click="$router.push('/')"
            class="home-button"
          >
            <el-icon :size="20"><HomeFilled /></el-icon>
          </el-button>
          <h1 class="header-title">Open Business Radar</h1>
        </div>
        <div class="header-right" v-if="showNav">
          <el-menu :router="true" mode="horizontal" class="nav-menu">
            <el-menu-item index="/" class="nav-item">首页</el-menu-item>
            <el-menu-item index="/trending" class="nav-item">技术趋势</el-menu-item>
            <el-menu-item index="/analysis" class="nav-item">智能分析</el-menu-item>
            <el-menu-item index="/multi-agent-result" class="nav-item">Agent结果</el-menu-item>
            <el-menu-item index="/intelligence" class="nav-item">行业情报</el-menu-item>
          </el-menu>
          <span class="update-time">
            Last updated: {{ lastUpdated || 'Loading...' }}
          </span>
        </div>
        <div class="header-right" v-else>
          <span class="update-time">
            Last updated: {{ lastUpdated || 'Loading...' }}
          </span>
        </div>
      </el-header>
      <el-main>
        <slot></slot>
      </el-main>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { HomeFilled } from '@element-plus/icons-vue'

interface Props {
  lastUpdated?: string
  showNav?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  lastUpdated: '',
  showNav: false
})
</script>

<style scoped>
.header {
  width: 100%;
}

.header-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  background-color: #fff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.home-button {
  padding: 8px;
  color: #409EFF;
}

.home-button:hover {
  color: #66b1ff;
  background-color: #f0f7ff;
}

.header-title {
  margin: 0;
  font-size: 20px;
  font-weight: bold;
  color: #333;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 24px;
}

.nav-menu {
  border-bottom: none;
}

.nav-item {
  font-size: 14px;
  margin: 0 8px;
}

.update-time {
  font-size: 14px;
  color: #666;
  margin-left: 16px;
}

@media (max-width: 768px) {
  .header-title {
    font-size: 16px;
  }
  
  .update-time {
    font-size: 12px;
  }
}
</style>