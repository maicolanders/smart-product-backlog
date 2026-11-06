import { ApiError } from "@/lib/api/client";
import type { StoryType } from "@/lib/api/classification";
import type { MoscowCategory, PrioritizationMethod } from "@/lib/api/prioritization";

export type ExportFormat = "csv" | "json";

export type ApiSmartBacklogStory = {
  id: string;
  // Posición en el backlog (1 = más prioritaria).
  priority: number | null;
  role: string | null;
  need: string | null;
  benefit: string | null;
  acceptance_criteria: string[];
  story_type: StoryType | null;
  status: string;
  story_points: number | null;
  needs_spike: boolean;
  moscow: MoscowCategory | null;
  score: number | null;
};

// Épicas ordenadas por su HU más prioritaria; sus HU, en orden de prioridad.
export type ApiSmartBacklogEpic = {
  id: string;
  title: string;
  description: string | null;
  story_points: number;
  stories: ApiSmartBacklogStory[];
};

export type ApiSmartBacklogSummary = {
  total_epics: number;
  total_stories: number;
  total_story_points: number;
  spikes: number;
  stories_by_type: Partial<Record<StoryType, number>>;
  story_points_by_type: Partial<Record<StoryType, number>>;
  stories_by_moscow: Partial<Record<MoscowCategory, number>>;
};

export type ApiSmartBacklog = {
  project_id: string;
  project_name: string;
  method: PrioritizationMethod;
  // true cuando la aprobación final (HITL 5) ya cerró el backlog.
  approved: boolean;
  summary: ApiSmartBacklogSummary;
  epics: ApiSmartBacklogEpic[];
};

type ErrorBody = { detail?: string | { msg?: string }[] };

function errorMessage(body: ErrorBody | null): string {
  if (!body?.detail) return "Ocurrió un error inesperado. Intenta de nuevo.";
  if (typeof body.detail === "string") return body.detail;
  return body.detail[0]?.msg ?? "Los datos ingresados no son válidos.";
}

async function handle<T>(response: Response): Promise<T> {
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(errorMessage(data), response.status);
  return data as T;
}

export async function getSmartBacklog(projectId: string): Promise<ApiSmartBacklog> {
  const response = await fetch(`/api/projects/${projectId}/smart-backlog`, {
    cache: "no-store",
  });
  return handle<ApiSmartBacklog>(response);
}

export async function validateStage5(
  projectId: string,
  decision: "approved" | "rejected",
  changes?: string
): Promise<{ stage_number: number; status: string }> {
  const response = await fetch(`/api/projects/${projectId}/pipeline/stage5/validate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ decision, changes }),
  });
  return handle<{ stage_number: number; status: string }>(response);
}

// Enlace de descarga del backlog final (solo disponible tras la aprobación).
export function smartBacklogExportHref(projectId: string, format: ExportFormat): string {
  return `/api/projects/${projectId}/smart-backlog/export?format=${format}`;
}
