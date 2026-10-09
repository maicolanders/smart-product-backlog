import { ApiError } from "@/lib/api/client";

export type ApiUserStory = {
  id: string;
  epic_id: string;
  role: string | null;
  need: string | null;
  benefit: string | null;
  acceptance_criteria: string[];
  story_type: string | null;
  status: string;
  assignee_id: string | null;
};

export type ApiEpic = {
  id: string;
  project_id: string;
  title: string;
  description: string | null;
  stories: ApiUserStory[];
};

export type ApiBacklog = {
  epics: ApiEpic[];
};

export type ApiPipelineStage = {
  stage_number: number;
  status: string;
};

export type ApiPipelineStatus = {
  run_status: string;
  current_stage: number;
  stages: ApiPipelineStage[];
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

export async function analyzeProject(
  projectId: string,
  sourceIds: string[]
): Promise<ApiBacklog> {
  const response = await fetch(`/api/projects/${projectId}/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ source_ids: sourceIds }),
  });
  return handle<ApiBacklog>(response);
}

export async function getProjectBacklog(projectId: string): Promise<ApiBacklog> {
  const response = await fetch(`/api/projects/${projectId}/backlog`, { cache: "no-store" });
  return handle<ApiBacklog>(response);
}

export async function updateEpic(
  projectId: string,
  epicId: string,
  payload: { title: string; description?: string | null }
): Promise<ApiEpic> {
  const response = await fetch(`/api/projects/${projectId}/epics/${epicId}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return handle<ApiEpic>(response);
}

export async function deleteEpic(projectId: string, epicId: string): Promise<void> {
  const response = await fetch(`/api/projects/${projectId}/epics/${epicId}`, {
    method: "DELETE",
  });
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new ApiError(errorMessage(data), response.status);
  }
}

export async function updateUserStory(
  projectId: string,
  storyId: string,
  payload: {
    role?: string | null;
    need?: string | null;
    benefit?: string | null;
    acceptance_criteria?: string[];
  }
): Promise<ApiUserStory> {
  const response = await fetch(`/api/projects/${projectId}/stories/${storyId}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return handle<ApiUserStory>(response);
}

export async function deleteUserStory(projectId: string, storyId: string): Promise<void> {
  const response = await fetch(`/api/projects/${projectId}/stories/${storyId}`, {
    method: "DELETE",
  });
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new ApiError(errorMessage(data), response.status);
  }
}

export async function getPipelineStatus(projectId: string): Promise<ApiPipelineStatus> {
  const response = await fetch(`/api/projects/${projectId}/pipeline`, { cache: "no-store" });
  return handle<ApiPipelineStatus>(response);
}

export async function validateStage1(
  projectId: string,
  decision: "approved" | "rejected",
  changes?: string
): Promise<ApiPipelineStage> {
  const response = await fetch(`/api/projects/${projectId}/pipeline/stage1/validate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ decision, changes }),
  });
  return handle<ApiPipelineStage>(response);
}
