import axios from 'axios'

// Create Axios instance
const apiClient = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Request interceptor - attach token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor - handle errors
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// ==================== Auth API ====================
export const authAPI = {
  login(data) {
    return apiClient.post('/auth/login', data)
  },
  register(data) {
    return apiClient.post('/auth/register', data)
  },
  getProfile() {
    return apiClient.get('/auth/profile')
  },
  updateProfile(data) {
    return apiClient.put('/auth/profile', data)
  },
  refreshToken() {
    return apiClient.post('/auth/refresh')
  }
}

// ==================== Emotion API ====================
export const emotionAPI = {
  // Analyze text for emotion
  analyzeText(data) {
    return apiClient.post('/emotion/analyze', data)
  },
  // Get emotion history records
  getHistory(params = {}) {
    return apiClient.get('/emotion/history', { params })
  },
  // Get emotion statistics
  getStatistics(params = {}) {
    return apiClient.get('/emotion/history/stats', { params })
  },
  // Get emotion trend
  getTrend(params = {}) {
    return apiClient.get('/emotion/history/trend', { params })
  },
  // Export emotion data
  exportData(params = {}) {
    return apiClient.get('/emotion/history/export', {
      params,
      responseType: 'blob'
    })
  },
  // Delete a history record
  deleteRecord(id) {
    return apiClient.delete(`/emotion/history/${id}`)
  },
  // Clear all history
  clearHistory() {
    return apiClient.delete('/emotion/history')
  },
  // Analyze image emotion
  analyzeImage(data) {
    return apiClient.post('/emotion/analyze-image', data)
  },
  // Get visual data (emoji + colors + kaomoji)
  getVisualData(emotion = null) {
    const params = emotion ? { emotion } : {}
    return apiClient.get('/emotion/visual/all', { params })
  },
  // Get color wall
  getColorWall(emotion = null) {
    const params = emotion ? { emotion } : {}
    return apiClient.get('/emotion/visual/color-wall', { params })
  },
  // Get web content (quote, music, activities)
  getWebContent(emotion) {
    return apiClient.post('/emotion/web/all', null, { params: { emotion } })
  },
  // Send camera frame for analysis
  sendCameraFrame(frameData) {
    return apiClient.post('/emotion/analyze-image', { image_data: frameData })
  }
}

// ==================== Config API ====================
export const configAPI = {
  // Get system configuration
  getConfig() {
    return apiClient.get('/config')
  },
  // Update system configuration
  updateConfig(data) {
    return apiClient.put('/config', data)
  },
  // Reset to defaults
  resetConfig() {
    return apiClient.post('/config/reset')
  },
  // Get available models
  getModels() {
    return apiClient.get('/config/models')
  },
  // Get modality info
  getModalities() {
    return apiClient.get('/config/modalities')
  }
}

// ==================== Upload API ====================
export const uploadAPI = {
  // Upload face image
  uploadFace(file) {
    const formData = new FormData()
    formData.append('file', file)
    return apiClient.post('/upload/face', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  // Upload voice recording
  uploadVoice(file) {
    const formData = new FormData()
    formData.append('file', file)
    return apiClient.post('/upload/voice', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  // Upload user avatar
  uploadAvatar(file) {
    const formData = new FormData()
    formData.append('file', file)
    return apiClient.post('/upload/avatar', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  }
}

// ==================== Community API ====================
export const communityAPI = {
  getPosts(params = {}) { return apiClient.get('/community/posts', { params }) },
  createPost(data) { return apiClient.post('/community/posts', data) },
  likePost(postId) { return apiClient.post('/community/posts/' + postId + '/like') },
  getComments(postId) { return apiClient.get('/community/posts/' + postId + '/comments') },
  createComment(postId, data) { return apiClient.post('/community/posts/' + postId + '/comments', data) },
  checkin(data) { return apiClient.post('/community/checkin', data) },
  getCheckinStats() { return apiClient.get('/community/checkin/stats') },
  getHotTopics() { return apiClient.get('/community/hot-topics') },
}

// ==================== News API ====================
export const newsAPI = {
  getNews(params = {}) { return apiClient.get('/emotion/news', { params }) },
  getTrending() { return apiClient.get('/emotion/news/trending') },
  getCategories() { return apiClient.get('/emotion/news/categories') },
}

export default apiClient
