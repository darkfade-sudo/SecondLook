import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
})

api.interceptors.request.use((config) => {
  try {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Token ${token}`
    }
  } catch (e) {
    console.error(e)
  }
  return config
}, (error) => {
  return Promise.reject(error)
})

export default api
