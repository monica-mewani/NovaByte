export interface EmployeeProfile {
  name: string;
  email: string;
  employee_id?: string;
  role: string;
  experience_level: string;
  tech_stack: string[];
  team?: string;
  manager?: string;
  mentor?: string;
  start_date?: string;
  skills?: string[];
  programming_languages?: string[];
  years_of_experience?: number;
  current_projects?: string[];
  past_experience?: string;
  github_username?: string;
  preferred_tools?: string[];
  timezone?: string;
}

export interface ChecklistItemType {
  id: string;
  task: string;
  category: string;
  owner: string;
  deadline: string;
  status: 'Not Started' | 'In Progress' | 'Completed' | 'Blocked';
  completed_at?: string;
  session_id?: string;
  description?: string;
  due_date?: string;
}

export interface OnboardingSession {
  session_id: string;
  employee_email: string;
  persona_match: string;
  status: string;
  started_at: string;
  completed_at?: string;
  current_phase: string;
  employee_name?: string;
  progress?: number;
}

export interface ChatMessage {
  id: string;
  session_id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp?: string;
  metadata?: Record<string, unknown>;
}

export interface ProgressData {
  total: number;
  completed: number;
  percentage: number;
  by_category?: Record<string, { total: number; completed: number }>;
}

export interface ActivityEvent {
  id: string;
  title: string;
  description: string;
  timestamp: string;
  type: 'milestone' | 'task' | 'system' | 'chat';
  icon?: string;
}

export interface IntegrationItem {
  id: string;
  name: string;
  description: string;
  icon: string;
  status: 'connected' | 'disconnected' | 'pending';
  lastSync?: string;
}

export interface KnowledgeArticle {
  id: string;
  title: string;
  content: string;
  category: string;
  tags: string[];
  updated_at: string;
}

export interface AnalyticsData {
  averageOnboardingTime: number;
  completionRate: number;
  activeOnboardings: number;
  blockedTasks: number;
  weeklyCompletions: number[];
  departmentBreakdown: Record<string, number>;
}
