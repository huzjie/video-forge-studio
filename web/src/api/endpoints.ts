import api from "./client";
import type {
  EngineHealth,
  Evaluation,
  Job,
  ModelInfo,
  Page,
  Project,
  Scene,
  Script,
  Video,
} from "@/types";

// ---- Auth ----
export const login = (username: string, password: string) =>
  api.post("/auth/login", new URLSearchParams({ username, password })).then((r) => r.data);

export const register = (data: {
  email: string;
  username: string;
  password: string;
  full_name?: string;
}) => api.post("/auth/register", data).then((r) => r.data);

// ---- Projects ----
export const listProjects = (page = 1, pageSize = 20) =>
  api.get<Page<Project>>("/projects", { params: { page, page_size: pageSize } }).then((r) => r.data);

export const getProject = (id: number) => api.get<Project>(`/projects/${id}`).then((r) => r.data);

export const createProject = (data: { name: string; description?: string }) =>
  api.post<Project>("/projects", data).then((r) => r.data);

// ---- Jobs ----
export const createJob = (data: {
  project_id?: number | null;
  engine: string;
  prompt: string;
  negative_prompt?: string;
  parameters?: Record<string, unknown>;
}) => api.post<Job>("/jobs", data).then((r) => r.data);

export const listJobs = (params?: Record<string, unknown>) =>
  api.get<Page<Job>>("/jobs", { params }).then((r) => r.data);

export const getJob = (id: string) => api.get<Job>(`/jobs/${id}`).then((r) => r.data);

export const cancelJob = (id: string) => api.post(`/jobs/${id}/cancel`).then((r) => r.data);

// ---- Videos ----
export const listVideos = (params?: Record<string, unknown>) =>
  api.get<Page<Video>>("/videos", { params }).then((r) => r.data);

export const getVideo = (id: number) => api.get<Video>(`/videos/${id}`).then((r) => r.data);

// ---- Models ----
export const listModels = () => api.get<ModelInfo[]>("/models").then((r) => r.data);
export const engineHealth = () => api.get<EngineHealth[]>("/models/health").then((r) => r.data);

// ---- Evaluations ----
export const evaluateVideo = (videoId: number) =>
  api.post<Evaluation>(`/evaluations/video/${videoId}`).then((r) => r.data);

export const listEvaluations = (videoId: number) =>
  api.get<Evaluation[]>(`/evaluations/video/${videoId}`).then((r) => r.data);

// ---- Scripts ----
export const generateScript = (data: {
  project_id: number;
  topic: string;
  genre?: string;
  duration_seconds?: number;
  language?: string;
}) =>
  api
    .post<{ id: number; title: string; content: string; scenes: Scene[] }>("/scripts/generate", data)
    .then((r) => r.data);

export const listProjectScripts = (projectId: number) =>
  api.get<Script[]>(`/scripts/project/${projectId}`).then((r) => r.data);
