import axios from "axios";

const DASHBOARD_API_BASE_URL =
  import.meta.env.VITE_DASHBOARD_API_BASE_URL || "http://localhost:9000";

const dashboardClient = axios.create({
  baseURL: DASHBOARD_API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

export interface Service {
  name: string;
}

export interface Trace {
  traceID: string;
  spans: Span[];
  processes: Record<string, Process>;
}

export interface Span {
  traceID: string;
  spanID: string;
  operationName: string;
  startTime: number;
  duration: number;
  tags: Array<{ key: string; value: string | number }>;
  logs: Array<{
    timestamp: number;
    fields: Array<{ key: string; value: string }>;
  }>;
}

export interface Process {
  serviceName: string;
}

export interface MetricsSummary {
  request_rate: number;
  error_rate: number;
  p50_latency_ms: number;
  p95_latency_ms: number;
  p99_latency_ms: number;
}

export const dashboardApi = {
  getServices: async (): Promise<string[]> => {
    const response = await dashboardClient.get("/api/services");
    return response.data.data || [];
  },

  searchTraces: async (params: {
    service?: string;
    lookback?: string;
    limit?: number;
    tags?: string;
    minDuration?: string;
    maxDuration?: string;
  }): Promise<Trace[]> => {
    const response = await dashboardClient.get("/api/traces", { params });
    return response.data.data || [];
  },

  getTrace: async (traceId: string): Promise<Trace> => {
    const response = await dashboardClient.get(`/api/traces/${traceId}`);
    return response.data.data[0];
  },

  getMetricsSummary: async (params: {
    service?: string;
    lookback?: string;
  }): Promise<MetricsSummary> => {
    const response = await dashboardClient.get("/api/metrics/summary", {
      params,
    });
    return response.data;
  },
};
