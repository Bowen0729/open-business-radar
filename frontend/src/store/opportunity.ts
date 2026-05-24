import { defineStore } from 'pinia'
import { api } from '../services/api'

export interface Opportunity {
  repo_name: string
  repo_url: string
  description: string
  language: string
  stars: number
  stars_today: number
  forks: number
  topics: string[]
  summary: string
  target_users: string
  monetization: string
  reason: string
  business_potential: string
  opportunity_score: number
}

export interface TrendingRepo {
  repo_name: string
  owner: string
  repo: string
  description: string
  language: string
  stars_today: number
  repo_url: string
  stars: number
  forks: number
}

export interface DailyInsight {
  date: string
  summary: string
}

export const useOpportunityStore = defineStore('opportunity', {
  state: () => ({
    opportunities: [] as Opportunity[],
    trending: [] as TrendingRepo[],
    dailyInsight: null as DailyInsight | null,
    loading: false,
    error: null as string | null
  }),

  actions: {
    async fetchOpportunities() {
      this.loading = true
      this.error = null
      try {
        this.opportunities = await api.getOpportunities()
      } catch (error) {
        this.error = 'Failed to fetch opportunities'
        console.error(error)
      } finally {
        this.loading = false
      }
    },

    async fetchTrending() {
      this.loading = true
      this.error = null
      try {
        this.trending = await api.getTrending()
      } catch (error) {
        this.error = 'Failed to fetch trending data'
        console.error(error)
      } finally {
        this.loading = false
      }
    },

    async fetchDailyInsight() {
      this.loading = true
      this.error = null
      try {
        this.dailyInsight = await api.getDailyInsight()
      } catch (error) {
        this.error = 'Failed to fetch daily insight'
        console.error(error)
      } finally {
        this.loading = false
      }
    }
  }
})
