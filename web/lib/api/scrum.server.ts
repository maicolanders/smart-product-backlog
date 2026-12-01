import "server-only";

import type {
  ApiDaily,
  ApiDefect,
  ApiRetro,
  ApiScrumMetrics,
  ApiScrumOverview,
  ApiSprintBoard,
} from "@/lib/api/scrum";
import { serverGet } from "@/lib/api/server-fetch";

export function getScrumOverview(projectId: string): Promise<ApiScrumOverview> {
  return serverGet<ApiScrumOverview>(`/projects/${projectId}/scrum`);
}

export function getSprintBoard(projectId: string, sprintId: string): Promise<ApiSprintBoard> {
  return serverGet<ApiSprintBoard>(`/projects/${projectId}/scrum/sprints/${sprintId}`);
}

export function getScrumMetrics(projectId: string): Promise<ApiScrumMetrics> {
  return serverGet<ApiScrumMetrics>(`/projects/${projectId}/scrum/metrics`);
}

export function getDaily(projectId: string, sprintId: string, date?: string): Promise<ApiDaily> {
  const query = date ? `?date=${encodeURIComponent(date)}` : "";
  return serverGet<ApiDaily>(`/projects/${projectId}/scrum/sprints/${sprintId}/daily${query}`);
}

export function getRetro(projectId: string, sprintId: string): Promise<ApiRetro> {
  return serverGet<ApiRetro>(`/projects/${projectId}/scrum/sprints/${sprintId}/retro`);
}

export function listDefects(projectId: string, sprintId: string): Promise<ApiDefect[]> {
  return serverGet<ApiDefect[]>(`/projects/${projectId}/scrum/sprints/${sprintId}/defects`);
}
