import { createRouter, createWebHistory } from 'vue-router'
import Home from '../pages/Home.vue'
import Trending from '../pages/Trending.vue'
import Analysis from '../pages/Analysis.vue'
import Dashboard from '../pages/Dashboard.vue'
import Detail from '../pages/Detail.vue'
import Intelligence from '../pages/Intelligence.vue'
import MultiAgentResult from '../pages/MultiAgentResult.vue'
import TrendAnalysis from '../pages/TrendAnalysis.vue'

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: Dashboard
  },
  {
    path: '/analysis',
    name: 'Analysis',
    component: Analysis
  },
  {
    path: '/trending',
    name: 'Trending',
    component: Trending
  },
  {
    path: '/trend-analysis',
    name: 'TrendAnalysis',
    component: TrendAnalysis
  },
  {
    path: '/home',
    name: 'Home',
    component: Home
  },
  {
    path: '/opportunity/:repo',
    name: 'Detail',
    component: Detail,
    props: true
  },
  {
    path: '/intelligence',
    name: 'Intelligence',
    component: Intelligence
  },
  {
    path: '/multi-agent-result',
    name: 'MultiAgentResult',
    component: MultiAgentResult
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
