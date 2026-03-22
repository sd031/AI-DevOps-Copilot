import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export interface ChatMessage {
  role: 'user' | 'assistant' | 'system'
  content: string
  timestamp?: string
}

export interface ChatRequest {
  message: string
  conversation_id?: string
  context?: ChatMessage[]
  use_rag?: boolean
  stream?: boolean
}

export interface ChatResponse {
  response: string
  conversation_id: string
  sources?: Array<{ content: string }>
  metadata?: Record<string, any>
}

export interface LogAnalysisRequest {
  source: 'kubernetes' | 'cloudwatch' | 'loki'
  namespace?: string
  pod_name?: string
  log_group?: string
  query?: string
  tail_lines?: number
  since_seconds?: number
}

export interface LogAnalysisResponse {
  analysis: string
  logs: string
  issues_found: string[]
  recommendations: string[]
  metadata: Record<string, any>
}

export interface CodeGenerationRequest {
  type: 'terraform' | 'kubernetes' | 'github_actions' | 'helm' | 'dockerfile'
  description: string
  parameters?: Record<string, any>
  context?: string
}

export interface CodeGenerationResponse {
  code: string
  filename: string
  explanation: string
  additional_files?: Array<{ filename: string; content: string }>
}

export interface RCARequest {
  incident_description: string
  logs?: string
  metrics?: Record<string, any>
  events?: Array<Record<string, any>>
  namespace?: string
  pod_name?: string
}

export interface RCAResponse {
  root_cause: string
  analysis: string
  contributing_factors: string[]
  recommendations: string[]
  action_items: string[]
  confidence_score: number
}

export const chatApi = {
  sendMessage: (data: ChatRequest) =>
    api.post<ChatResponse>('/api/v1/chat/', data),
  
  streamMessage: (data: ChatRequest) =>
    api.post('/api/v1/chat/stream', data, {
      responseType: 'stream',
    }),
}

export const logsApi = {
  analyze: (data: LogAnalysisRequest) =>
    api.post<LogAnalysisResponse>('/api/v1/logs/analyze', data),
  
  getPodLogs: (namespace: string, podName: string, tailLines = 100) =>
    api.get(`/api/v1/logs/pods/${namespace}/${podName}`, {
      params: { tail_lines: tailLines },
    }),
}

export const generateApi = {
  generate: (data: CodeGenerationRequest) =>
    api.post<CodeGenerationResponse>('/api/v1/generate/', data),
  
  generateTerraform: (description: string, context?: string) =>
    api.post<CodeGenerationResponse>('/api/v1/generate/terraform', {
      description,
      context,
    }),
  
  generateKubernetes: (description: string, context?: string) =>
    api.post<CodeGenerationResponse>('/api/v1/generate/kubernetes', {
      description,
      context,
    }),
  
  generateGithubActions: (description: string, context?: string) =>
    api.post<CodeGenerationResponse>('/api/v1/generate/github-actions', {
      description,
      context,
    }),
}

export const analyzeApi = {
  rca: (data: RCARequest) =>
    api.post<RCAResponse>('/api/v1/analyze/rca', data),
  
  podStatus: (namespace: string, podName: string) =>
    api.post('/api/v1/analyze/pod-status', { namespace, pod_name: podName }),
  
  listPods: (namespace: string, labelSelector?: string) =>
    api.get(`/api/v1/analyze/pods/${namespace}`, {
      params: { label_selector: labelSelector },
    }),
  
  getEvents: (namespace: string) =>
    api.get(`/api/v1/analyze/events/${namespace}`),
}

export const healthApi = {
  check: () => api.get('/api/v1/health'),
}
