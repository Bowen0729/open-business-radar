import axios from 'axios'

const baseURL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const apiClient = axios.create({
  baseURL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

apiClient.interceptors.response.use(
  response => response.data,
  error => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

class ApiService {
  async getOpportunities() {
    try {
      const response = await apiClient.get('/opportunities')
      return response
    } catch (error) {
      console.error('Error fetching opportunities:', error)
      throw error
    }
  }

  async getTrending() {
    try {
      const response = await apiClient.get('/trending')
      return response
    } catch (error) {
      console.error('Error fetching trending:', error)
      throw error
    }
  }

  async getDailyInsight() {
    try {
      const response = await apiClient.get('/daily-insight')
      return response
    } catch (error) {
      console.error('Error fetching daily insight:', error)
      throw error
    }
  }

  async getOpportunityDetail(repo: string) {
    try {
      const response = await apiClient.get(`/opportunity/${repo}`)
      return response
    } catch (error) {
      console.error('Error fetching opportunity detail:', error)
      throw error
    }
  }

  async runPipeline() {
    try {
      const response = await apiClient.post('/run-pipeline')
      return response
    } catch (error) {
      console.error('Error running pipeline:', error)
      throw error
    }
  }

  async getPipelineStatus() {
    try {
      const response = await apiClient.get('/pipeline-status')
      return response
    } catch (error) {
      console.error('Error fetching pipeline status:', error)
      throw error
    }
  }

  async resetPipeline() {
    try {
      const response = await apiClient.post('/pipeline-reset')
      return response
    } catch (error) {
      console.error('Error resetting pipeline:', error)
      throw error
    }
  }

  async getIntelligence() {
    try {
      const response = await apiClient.get('/intelligence')
      return response
    } catch (error) {
      console.error('Error fetching intelligence:', error)
      throw error
    }
  }

  async generateAIIntelligence() {
    try {
      const response = await apiClient.post('/intelligence/ai', {}, {
        timeout: 120000
      })
      return response
    } catch (error) {
      console.error('Error generating AI intelligence:', error)
      throw error
    }
  }

  async generateIndustrialIntelligence() {
    try {
      const response = await apiClient.post('/intelligence/industrial', {}, {
        timeout: 180000
      })
      return response
    } catch (error) {
      console.error('Error generating industrial intelligence:', error)
      throw error
    }
  }

  async generateAIProgrammingIntelligence() {
    try {
      const response = await apiClient.post('/intelligence/ai-programming', {}, {
        timeout: 180000
      })
      return response
    } catch (error) {
      console.error('Error generating AI programming intelligence:', error)
      throw error
    }
  }

  async generateAllIntelligence() {
    try {
      const response = await apiClient.post('/intelligence/all', {}, {
        timeout: 180000
      })
      return response
    } catch (error) {
      console.error('Error generating all intelligence:', error)
      throw error
    }
  }

  async runMultiAgentAnalysis() {
    try {
      const response = await apiClient.post('/run-multi-agent', {}, {
        timeout: 300000
      })
      return response
    } catch (error) {
      console.error('Error running multi-agent analysis:', error)
      throw error
    }
  }

  async getMultiAgentResult() {
    try {
      const response = await apiClient.get('/multi-agent-result')
      return response
    } catch (error) {
      console.error('Error fetching multi-agent result:', error)
      throw error
    }
  }

  async getMultiAgentStatus() {
    try {
      const response = await apiClient.get('/multi-agent-status')
      return response
    } catch (error) {
      console.error('Error fetching multi-agent status:', error)
      throw error
    }
  }

  async getSchedulerTasks() {
    try {
      const response = await apiClient.get('/scheduler/tasks')
      return response
    } catch (error) {
      console.error('Error fetching scheduler tasks:', error)
      throw error
    }
  }

  async createSchedulerTask(params: {
    taskId: string
    hour: number
    minute: number
    taskType: string
  }) {
    try {
      const { taskId, hour, minute, taskType } = params
      const response = await apiClient.post('/scheduler/tasks', null, {
        params: { task_id: taskId, hour, minute, task_type: taskType }
      })
      return response
    } catch (error) {
      console.error('Error creating scheduler task:', error)
      throw error
    }
  }

  async deleteSchedulerTask(taskId: string) {
    try {
      const response = await apiClient.delete(`/scheduler/tasks/${taskId}`)
      return response
    } catch (error) {
      console.error('Error deleting scheduler task:', error)
      throw error
    }
  }

  async testWechatNotification() {
    try {
      const response = await apiClient.post('/scheduler/test-notification', null, {
        params: { channel: 'wechat' }
      })
      return response
    } catch (error) {
      console.error('Error testing WeChat notification:', error)
      throw error
    }
  }

  async testEmailNotification() {
    try {
      const response = await apiClient.post('/scheduler/test-notification', null, {
        params: { channel: 'email' }
      })
      return response
    } catch (error) {
      console.error('Error testing email notification:', error)
      throw error
    }
  }

  // 月度情报相关API
  async getMonthlyIntelligence(month: string) {
    try {
      const response = await apiClient.get('/intelligence/monthly', {
        params: { month }
      })
      return response
    } catch (error) {
      console.error('Error fetching monthly intelligence:', error)
      throw error
    }
  }

  async generateMonthlyIntelligence(month: string) {
    try {
      const response = await apiClient.post('/intelligence/monthly', null, {
        params: { month }
      })
      return response
    } catch (error) {
      console.error('Error generating monthly intelligence:', error)
      throw error
    }
  }
}

export const api = new ApiService()