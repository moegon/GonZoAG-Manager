import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export interface Model {
  id: number
  name: string
  [key: string]: any
}

export interface NavigationNode {
  id: number
  title: string
  children?: NavigationNode[]
  [key: string]: any
}

export interface Diagram {
  id: number
  name: string
  image?: string
  parts?: Part[]
  [key: string]: any
}

export interface Part {
  partNumber: string
  name: string
  price?: number
  [key: string]: any
}

export const api = {
  searchModel: async (q: string): Promise<Model[]> => {
    const response = await apiClient.get('/api/v1/search/model', { params: { q } })
    return response.data
  },

  getNavigationChildren: async (body: any): Promise<NavigationNode[]> => {
    const response = await apiClient.post('/api/v1/navigation/p/getChildren', body)
    return response.data
  },

  getSidebysidePage: async (body: any): Promise<Diagram> => {
    const response = await apiClient.post('/api/v1/sidebyside/sidebysidePage', body)
    return response.data
  },

  getImage: async (body: any): Promise<{ image: string }> => {
    const response = await apiClient.post('/api/v1/image/getImage', body)
    return response.data
  },

  syncModel: async (modelId: number): Promise<{ status: string }> => {
    const response = await apiClient.post(`/api/v1/sync/model/${modelId}`)
    return response.data
  },
}

