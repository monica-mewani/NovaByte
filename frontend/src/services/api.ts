import axios from 'axios';
import type { ChatMessage, ChecklistItemType, KnowledgeArticle, OnboardingSession } from '../types';

import toast from 'react-hot-toast';

const API_BASE_URL = 'http://127.0.0.1:8000/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const config = error.config;
    // Set up retry logic (up to 3 times)
    if (!config || !config.retryCount) {
      if (config) config.retryCount = 0;
    }

    if (config && config.retryCount < 3 && (!error.response || error.response.status >= 500)) {
      config.retryCount += 1;
      const backoffDelay = Math.pow(2, config.retryCount) * 1000; // 2s, 4s, 8s
      console.log(`API Error. Retrying request... (${config.retryCount}/3) in ${backoffDelay}ms`);
      
      await new Promise(resolve => setTimeout(resolve, backoffDelay));
      return apiClient(config);
    }

    console.error('API Error:', error);
    const message = error.response?.data?.detail || error.message || 'An unexpected error occurred';
    toast.error(`Error: ${message}`);
    return Promise.reject(error);
  }
);

export const api = {
  // Auth
  register: async (userData: any) => {
    const response = await apiClient.post('/auth/register', userData);
    return response.data;
  },
  login: async (credentials: any) => {
    const formData = new URLSearchParams();
    formData.append('username', credentials.username);
    formData.append('password', credentials.password);
    const response = await apiClient.post('/auth/login', formData, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    });
    return response.data;
  },
  getMe: async () => {
    const response = await apiClient.get('/auth/me');
    return response.data;
  },
  logout: async () => {
    const response = await apiClient.post('/auth/logout');
    return response.data;
  },
  requestPasswordReset: async (email: string) => {
    const response = await apiClient.post('/auth/forgot-password/request', { email });
    return response.data as { message: string };
  },
  resetPassword: async (token: string, newPassword: string) => {
    const response = await apiClient.post('/auth/forgot-password/reset', {
      token,
      new_password: newPassword,
    });
    return response.data as { message: string };
  },

  // Session
  createSession: async (data: Partial<OnboardingSession>) => {
    const response = await apiClient.post('/sessions', data);
    return response.data;
  },
  getSessions: async () => {
    const response = await apiClient.get('/sessions');
    return response.data.sessions;
  },
  getSession: async (sessionId: string) => {
    const response = await apiClient.get(`/sessions/${sessionId}`);
    return response.data;
  },
  completeSession: async (sessionId: string) => {
    const response = await apiClient.post(`/sessions/${sessionId}/complete`);
    return response.data;
  },

  // Chat
  getChatHistory: async (sessionId: string) => {
    const response = await apiClient.get(`/sessions/${sessionId}/chat`);
    return response.data.messages as ChatMessage[];
  },
  sendMessage: async (sessionId: string, message: { content: string, id?: string }) => {
    const response = await apiClient.post(`/sessions/${sessionId}/chat`, message);
    return response.data as ChatMessage;
  },
  sendMessageStream: async (
    sessionId: string, 
    content: string, 
    onChunk: (chunk: string) => void,
    onToolCall: (toolName: string) => void,
    onToolResult: (count: number) => void
  ) => {
    const token = localStorage.getItem('auth_token');
    const headers: Record<string, string> = { "Content-Type": "application/json" };
    if (token) headers["Authorization"] = `Bearer ${token}`;

    const response = await fetch(`${API_BASE_URL}/sessions/${sessionId}/chat/stream`, {
      method: "POST",
      headers,
      body: JSON.stringify({ content }),
    });

    if (!response.body) throw new Error("No response body");

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop() || "";

      for (const line of lines) {
        const trimmed = line.trim();
        if (trimmed.startsWith('data: ')) {
          try {
            const data = JSON.parse(trimmed.slice(6));
            if (data.type === 'chunk') {
              onChunk(data.content);
            } else if (data.type === 'tool_call') {
              onToolCall(data.name);
            } else if (data.type === 'tool_result') {
              onToolResult(data.count);
            } else if (data.type === 'done') {
              // Final message payload if needed
            } else if (data.type === 'error') {
              throw new Error(data.content || data.error);
            }
          } catch (e) {
            console.error("Error parsing stream data", e, trimmed);
          }
        }
      }
    }

    // Flush any final buffered line if stream ended without trailing newline.
    const last = buffer.trim();
    if (last.startsWith('data: ')) {
      const data = JSON.parse(last.slice(6));
      if (data.type === 'chunk') onChunk(data.content);
      if (data.type === 'tool_call') onToolCall(data.name);
      if (data.type === 'tool_result') onToolResult(data.count);
      if (data.type === 'error') throw new Error(data.content || data.error);
    }
  },

  // Checklist
  getChecklist: async (sessionId: string) => {
    const response = await apiClient.get(`/sessions/${sessionId}/checklist`);
    return response.data.checklist as ChecklistItemType[];
  },
  updateChecklistItem: async (sessionId: string, itemId: string, status: string) => {
    const response = await apiClient.patch(`/sessions/${sessionId}/checklist/${itemId}`, { status });
    return response.data;
  },

  // Progress
  getProgress: async (sessionId: string) => {
    const response = await apiClient.get(`/sessions/${sessionId}/progress`);
    return response.data;
  },

  // Knowledge Base
  getKnowledgeArticles: async (params?: { q?: string; category?: string }) => {
    const response = await apiClient.get('/knowledge/articles', { params });
    return response.data.articles as KnowledgeArticle[];
  },
  getKnowledgeArticle: async (articleId: string) => {
    const response = await apiClient.get(`/knowledge/articles/${articleId}`);
    return response.data as KnowledgeArticle;
  },
  askKnowledge: async (query: string) => {
    const response = await apiClient.post('/knowledge/ask', { query });
    return response.data as { answer: string; citations: Array<{ source: string; score: number }> };
  },

  // Settings
  getSettings: async () => {
    const response = await apiClient.get('/settings');
    return response.data as {
      emailNotifications: boolean;
      checklistReminders: boolean;
      securityAlerts: boolean;
      weeklyDigest: boolean;
      autoStartLastSession: boolean;
      compactSidebar: boolean;
      timezone: string;
    };
  },
  updateSettings: async (settings: {
    emailNotifications: boolean;
    checklistReminders: boolean;
    securityAlerts: boolean;
    weeklyDigest: boolean;
    autoStartLastSession: boolean;
    compactSidebar: boolean;
    timezone: string;
  }) => {
    const response = await apiClient.put('/settings', settings);
    return response.data as {
      emailNotifications: boolean;
      checklistReminders: boolean;
      securityAlerts: boolean;
      weeklyDigest: boolean;
      autoStartLastSession: boolean;
      compactSidebar: boolean;
      timezone: string;
    };
  },

  // Profile
  getProfile: async () => {
    const response = await apiClient.get('/profile');
    return response.data as {
      name: string;
      email: string;
      role: string;
      skills: string[];
      programming_languages: string[];
      tech_stack: string[];
      years_of_experience: number;
      current_projects: string;
      past_experience: string;
      github_username: string;
      preferred_tools: string[];
      timezone: string;
    };
  },
  getProfileOptions: async () => {
    const response = await apiClient.get('/profile/options');
    return response.data as {
      roles: string[];
      languages: string[];
      skills: string[];
      tools: string[];
      timezones: string[];
    };
  },
  updateProfile: async (profile: {
    name: string;
    email: string;
    role: string;
    skills: string[];
    programming_languages: string[];
    tech_stack: string[];
    years_of_experience: number;
    current_projects: string;
    past_experience: string;
    github_username: string;
    preferred_tools: string[];
    timezone: string;
  }) => {
    const response = await apiClient.put('/profile', profile);
    return response.data;
  },

  // Dashboard meta data
  getTimeline: async () => {
    const response = await apiClient.get('/dashboard/timeline');
    return response.data as { events: Array<{ id: string; title: string; description: string; date: string; completed: boolean; kind: string }> };
  },
  getRoadmap: async () => {
    const response = await apiClient.get('/dashboard/roadmap');
    return response.data as { steps: Array<{ id: string; title: string; description: string; tasks: string[]; status: 'completed' | 'active' | 'locked'; duration: string }> };
  },
  getAnalytics: async () => {
    const response = await apiClient.get('/dashboard/analytics');
    return response.data as {
      averageOnboardingTime: number;
      completionRate: number;
      activeOnboardings: number;
      blockedTasks: number;
      weeklyCompletions: number[];
      departmentBreakdown: Record<string, number>;
      insights: Array<{ label: string; value: string; trend: string }>;
      phaseBreakdown: Array<{ phase: string; avg: string; pct: number }>;
    };
  },
  getIntegrations: async () => {
    const response = await apiClient.get('/dashboard/integrations');
    return response.data as {
      integrations: Array<{
        id: string;
        name: string;
        description: string;
        status: 'connected' | 'disconnected' | 'pending';
        lastSync?: string;
        color: string;
      }>;
    };
  },
  connectIntegration: async (integrationId: string) => {
    const response = await apiClient.post(`/dashboard/integrations/${integrationId}/connect`);
    return response.data;
  },
  syncIntegrations: async () => {
    const response = await apiClient.post('/dashboard/integrations/sync');
    return response.data;
  },
};
