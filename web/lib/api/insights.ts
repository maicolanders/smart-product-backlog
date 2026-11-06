import { ApiError } from "@/lib/api/client";
import type { StoryType } from "@/lib/api/classification";
import type { MoscowCategory } from "@/lib/api/prioritization";
import type {
  ApiSmartBacklog,
  ApiSmartBacklogStory,
} from "@/lib/api/smart-backlog";

// ---- Spec técnica ----

export type ApiEndpointSpec = { method: string; path: string; description: string };

export type ApiStorySpec = {
  story: ApiSmartBacklogStory;
  technical_notes: string | null;
  tasks: string[];
  tests: string[];
};

export type ApiEpicSpec = {
  epic_id: string;
  epic_title: string;
  epic_description: string | null;
  story_points: number;
  // false mientras la IA no haya generado la spec de esta épica.
  generated: boolean;
  generated_at: string | null;
  overview: string | null;
  components: string[];
  data_model: string[];
  api_endpoints: ApiEndpointSpec[];
  risks: string[];
  stories: ApiStorySpec[];
};

export type ApiTechnicalSpec = {
  project_id: string;
  project_name: string;
  project_description: string | null;
  epics: ApiEpicSpec[];
};

// ---- Reporte del proyecto ----

export type ApiStoryRef = {
  id: string;
  priority: number | null;
  epic_title: string;
  role: string | null;
  need: string | null;
  benefit: string | null;
  story_type: StoryType | null;
  story_points: number | null;
  moscow: MoscowCategory | null;
};

export type ApiSprint = { number: number; story_points: number; stories: ApiStoryRef[] };

export type ApiWorkAnalysis = {
  velocity: number;
  sprint_weeks: number;
  total_sprints: number;
  total_weeks: number;
  // Sprints necesarios para terminar todas las HU Must.
  must_sprints: number;
  adjusted_percent: number;
  confidence_counts: Record<string, number>;
  sprints: ApiSprint[];
  risks: {
    spikes: ApiStoryRef[];
    low_confidence: ApiStoryRef[];
    oversized: ApiStoryRef[];
    without_criteria: ApiStoryRef[];
  };
};

export type ApiProjectReport = {
  backlog: ApiSmartBacklog;
  work: ApiWorkAnalysis;
  validations: {
    total: number;
    approved: number;
    rejected: number;
    rejections_by_stage: { stage_number: number; rejections: number }[];
  };
};

// ---- Dashboard global ----

export type ApiDashboard = {
  total_projects: number;
  completed_projects: number;
  total_stories: number;
  total_story_points: number;
  ia_stories: number;
  approved_validations: number;
  rejected_validations: number;
  projects_by_stage: { stage_number: number; count: number }[];
  projects: {
    id: string;
    name: string;
    current_stage: number;
    stage_status: string;
    stories: number;
    story_points: number;
  }[];
  recent_validations: {
    id: string;
    project_id: string;
    project_name: string;
    stage_number: number;
    decision: "approved" | "rejected";
    changes: string | null;
    validated_by: string;
    validated_at: string;
  }[];
};

type ErrorBody = { detail?: string | { msg?: string }[] };

function errorMessage(body: ErrorBody | null): string {
  if (!body?.detail) return "Ocurrió un error inesperado. Intenta de nuevo.";
  if (typeof body.detail === "string") return body.detail;
  return body.detail[0]?.msg ?? "Los datos ingresados no son válidos.";
}

// Genera con IA la spec de todas las épicas, o solo de `epicId`.
export async function generateTechnicalSpec(
  projectId: string,
  epicId?: string
): Promise<ApiTechnicalSpec> {
  const query = epicId ? `?epic_id=${encodeURIComponent(epicId)}` : "";
  const response = await fetch(`/api/projects/${projectId}/spec${query}`, { method: "POST" });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(errorMessage(data), response.status);
  return data as ApiTechnicalSpec;
}

export function technicalSpecExportHref(projectId: string): string {
  return `/api/projects/${projectId}/spec/export`;
}

export function storyTitle(story: { role: string | null; need: string | null }): string {
  return `Como ${story.role || "—"}, quiero ${story.need || "—"}`;
}
