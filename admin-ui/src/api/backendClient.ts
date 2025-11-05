import axios from "axios";

const BACKEND_API_BASE_URL =
  import.meta.env.VITE_BACKEND_API_BASE_URL || "http://localhost:8000";

const backendClient = axios.create({
  baseURL: BACKEND_API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

export const backendApi = {
  searchModel: async (q: string) => {
    const response = await backendClient.get("/api/v1/search/model", {
      params: { q },
    });
    return response.data;
  },

  syncModel: async (modelId: number) => {
    const response = await backendClient.post(`/api/v1/sync/model/${modelId}`);
    return response.data;
  },

  getModels: async (page: number = 1, pageSize: number = 20) => {
    const offset = (page - 1) * pageSize;
    const response = await backendClient.get("/api/v1/db/models", {
      params: { limit: pageSize, offset },
    });
    const data = response.data;
    // Convert backend format (limit/offset) to frontend format (page/page_size)
    return {
      items: data.items,
      total: data.total,
      page,
      page_size: data.limit,
      total_pages: Math.ceil(data.total / data.limit),
    };
  },

  getNodes: async (page: number = 1, pageSize: number = 20) => {
    const offset = (page - 1) * pageSize;
    const response = await backendClient.get("/api/v1/db/nodes", {
      params: { limit: pageSize, offset },
    });
    const data = response.data;
    return {
      items: data.items,
      total: data.total,
      page,
      page_size: data.limit,
      total_pages: Math.ceil(data.total / data.limit),
    };
  },

  getDiagrams: async (page: number = 1, pageSize: number = 20) => {
    const offset = (page - 1) * pageSize;
    const response = await backendClient.get("/api/v1/db/diagrams", {
      params: { limit: pageSize, offset },
    });
    const data = response.data;
    return {
      items: data.items,
      total: data.total,
      page,
      page_size: data.limit,
      total_pages: Math.ceil(data.total / data.limit),
    };
  },

  getParts: async (page: number = 1, pageSize: number = 20) => {
    const offset = (page - 1) * pageSize;
    const response = await backendClient.get("/api/v1/db/parts", {
      params: { limit: pageSize, offset },
    });
    const data = response.data;
    return {
      items: data.items,
      total: data.total,
      page,
      page_size: data.limit,
      total_pages: Math.ceil(data.total / data.limit),
    };
  },

  getSyncStatus: async (modelId: number) => {
    const response = await backendClient.get(`/api/v1/sync/model/${modelId}/status`);
    return response.data;
  },
};
