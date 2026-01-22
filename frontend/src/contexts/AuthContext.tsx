import React, { createContext, useContext, useState, useEffect } from 'react'
import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8002'

interface User {
  id: number
  email: string
  full_name: string
}

interface AuthContextType {
  user: User | null
  token: string | null
  login: (email: string, password: string) => Promise<void>
  register: (email: string, password: string, fullName: string) => Promise<void>
  logout: () => void
  loading: boolean
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null)
  const [token, setToken] = useState<string | null>(localStorage.getItem('token'))
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`
      fetchUser()
    } else {
      setLoading(false)
    }
  }, [token])

  const fetchUser = async () => {
    try {
      console.log('Fetching user from:', `${API_URL}/me`)
      console.log('Authorization header:', axios.defaults.headers.common['Authorization'])
      
      const response = await axios.get(`${API_URL}/me`, {
        headers: {
          'Authorization': `Bearer ${token || localStorage.getItem('token')}`
        }
      })
      
      console.log('User fetched successfully:', response.data)
      setUser(response.data)
    } catch (error: any) {
      console.error('Error fetching user:', {
        message: error.message,
        status: error.response?.status,
        statusText: error.response?.statusText,
        data: error.response?.data,
        headers: error.config?.headers
      })
      logout()
    } finally {
      setLoading(false)
    }
  }

  const login = async (email: string, password: string) => {
    // Backend expects JSON with email and password fields
    const requestData = {
      email: email.trim(),
      password: password
    }
    
    try {
      console.log('=== Login Request ===')
      console.log('URL:', `${API_URL}/token`)
      console.log('Data:', { email: requestData.email, password: '***' })
      
      const response = await axios({
        method: 'POST',
        url: `${API_URL}/token`,
        data: requestData,
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json'
        },
        // Ensure axios sends as JSON
        transformRequest: [(data) => JSON.stringify(data)],
      })

      console.log('Login response status:', response.status)
      console.log('Login response data:', response.data)
      
      const newToken = response.data?.access_token
      if (!newToken) {
        throw new Error('No access token received from server')
      }
      
      setToken(newToken)
      localStorage.setItem('token', newToken)
      axios.defaults.headers.common['Authorization'] = `Bearer ${newToken}`
      
      await fetchUser()
    } catch (error: any) {
      console.error('=== Login Error ===')
      console.error('Error message:', error.message)
      console.error('Status:', error.response?.status)
      console.error('Status text:', error.response?.statusText)
      console.error('Response data:', JSON.stringify(error.response?.data, null, 2))
      console.error('Request config:', {
        url: error.config?.url,
        method: error.config?.method,
        headers: error.config?.headers,
        data: error.config?.data
      })
      
      if (error.response?.status === 422) {
        const detail = error.response.data?.detail
        let errorMessage = 'Invalid login credentials format'
        
        if (Array.isArray(detail)) {
          errorMessage = detail.map((err: any) => {
            const field = err.loc?.join('.') || 'field'
            return `${field}: ${err.msg}`
          }).join(', ')
        } else if (typeof detail === 'string') {
          errorMessage = detail
        } else if (detail) {
          errorMessage = JSON.stringify(detail, null, 2)
        }
        
        throw new Error(errorMessage)
      } else if (error.response?.status === 401) {
        throw new Error(error.response.data?.detail || 'Incorrect email or password')
      } else if (error.request && !error.response) {
        throw new Error(`Cannot connect to server at ${API_URL}. Please make sure the backend is running.`)
      }
      
      throw error
    }
  }

  const register = async (email: string, password: string, fullName: string) => {
    const url = `${API_URL}/register`
    console.log('=== Registration Request ===')
    console.log('URL:', url)
    console.log('API_URL:', API_URL)
    console.log('Data:', { email, full_name: fullName, password: '***' })
    
    // First, check if backend is reachable
    try {
      const healthCheck = await axios.get(`${API_URL}/health`, { timeout: 3000 })
      console.log('Backend health check:', healthCheck.data)
    } catch (healthError: any) {
      console.warn('Health check failed:', healthError.message)
      throw new Error(`Cannot reach backend server at ${API_URL}. Please make sure the backend is running on port 8002.`)
    }
    
    try {
      const response = await axios.post(
        url,
        {
          email,
          password,
          full_name: fullName
        },
        {
          headers: {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
          },
          timeout: 10000
        }
      )
      
      console.log('Registration successful:', response.data)
      await login(email, password)
    } catch (error: any) {
      console.error('=== Registration Error ===')
      console.error('Error message:', error.message)
      console.error('Status:', error.response?.status)
      console.error('Status text:', error.response?.statusText)
      console.error('Response data:', error.response?.data)
      console.error('Request URL:', error.config?.url)
      console.error('Request method:', error.config?.method)
      
      if (error.response) {
        // Server responded with error status
        const status = error.response.status
        const detail = error.response.data?.detail || error.response.data?.message
        
        if (status === 404) {
          throw new Error(`Registration endpoint not found. Please verify the backend is running and accessible at ${API_URL}`)
        } else if (status === 400) {
          throw new Error(detail || 'Invalid registration data. Please check your input.')
        } else if (status === 422) {
          const validationErrors = error.response.data?.detail
          if (Array.isArray(validationErrors)) {
            const errors = validationErrors.map((err: any) => {
              const field = err.loc?.join('.') || 'field'
              return `${field}: ${err.msg}`
            }).join(', ')
            throw new Error(`Validation error: ${errors}`)
          }
          throw new Error(detail || 'Validation error. Please check your input.')
        } else {
          throw new Error(detail || `Server error (${status}). Please try again later.`)
        }
      } else if (error.request) {
        // Request made but no response received
        throw new Error(`Cannot connect to server at ${API_URL}. Please make sure the backend is running on port 8002.`)
      } else if (error.code === 'ECONNABORTED') {
        throw new Error('Request timeout. The server is taking too long to respond.')
      } else {
        // Error setting up the request
        throw new Error(error.message || 'Failed to send registration request.')
      }
    }
  }

  const logout = () => {
    setToken(null)
    setUser(null)
    localStorage.removeItem('token')
    delete axios.defaults.headers.common['Authorization']
  }

  return (
    <AuthContext.Provider value={{ user, token, login, register, logout, loading }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}

