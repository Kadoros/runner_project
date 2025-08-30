import axios from 'axios'

// axios 인스턴스 생성
const api = axios.create({
  baseURL: 'http://localhost:8000', // 백엔드 서버의 URL로 변경
  headers: {
    'Content-Type': 'application/json',
  },
})

// 요청 인터셉터로 토큰 자동 첨부
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

export default api