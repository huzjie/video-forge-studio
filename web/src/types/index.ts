// Shared TypeScript types for VideoForge Studio

export interface User {
  id: number;
  email: string;
  username: string;
  full_name?: string | null;
  is_active: boolean;
  is_admin: boolean;
  created_at: string;
}

export interface Project {
  id: number;
  name: string;
  description?: string | null;
  owner_id: number;
  status: string;
  settings?: Record<string, unknown> | null;
  created_at: string;
  updated_at: string;
  video_count?: number;
  job_count?: number;
}

export interface GenerationParams {
  width?: number;
  height?: number;
  duration_seconds?: number;
  fps?: number;
  seed?: number | null;
  guidance_scale?: number;
  steps?: number;
  extra?: Record<string, unknown>;
}

export interface Job {
  id: string;
  project_id?: number | null;
  user_id: number;
  engine: string;
  model?: string | null;
  prompt: string;
  negative_prompt?: string | null;
  status: string;
  progress: number;
  error_message?: string | null;
  video_id?: number | null;
  created_at: string;
  started_at?: string | null;
  finished_at?: string | null;
}

export interface Video {
  id: number;
  project_id?: number | null;
  job_id?: string | null;
  user_id: number;
  title: string;
  engine: string;
  model?: string | null;
  file_path?: string | null;
  url?: string | null;
  duration_seconds?: number | null;
  width?: number | null;
  height?: number | null;
  size_bytes?: number | null;
  status: string;
  metadata?: Record<string, unknown> | null;
  created_at: string;
}

export interface Evaluation {
  id: number;
  video_id: number;
  job_id?: string | null;
  method: string;
  overall_score?: number | null;
  metrics?: Record<string, unknown> | null;
  report?: string | null;
  passed?: boolean | null;
  created_at: string;
}

export interface ModelInfo {
  engine: string;
  name: string;
  description: string;
  capabilities: Record<string, unknown>;
  enabled: boolean;
  configured: boolean;
}

export interface EngineHealth {
  engine: string;
  configured: boolean;
  reachable?: boolean | null;
  latency_ms?: number | null;
  error?: string | null;
}

export interface Script {
  id: number;
  project_id: number;
  title: string;
  genre?: string | null;
  content: string;
  language: string;
  metadata?: Record<string, unknown> | null;
  created_at: string;
}

export interface Scene {
  index: number;
  duration_seconds: number;
  narration: string;
  visual: string;
  visual_prompt: string;
}

export interface Page<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}
