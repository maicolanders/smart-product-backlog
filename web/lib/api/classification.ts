import { ApiError } from "@/lib/api/client";

export type StoryType = "IA" | "Tradicional";

export type ApiClassificationStory = {
  id: string;
  epic_id: string;
  epic_title: string;
  role: string | null;
  need: string | null;
  benefit: string | null;
  acceptance_criteria: string[];
  story_type: StoryType | null;
  justification: string | null;
  assignee_id: string | null;
  agent_config_id: string | null;
  status: string;
};

export type ApiClassificationReview = {
  stories: ApiClassificationStory[];
};

export type ApiProjectMember = {
  user_id: string;
  first_name: string;
  last_name: string;
  email: string;
  role_in_project: string;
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

export async function classifyProject(projectId: string): Promise<ApiClassificationReview> {
  const response = await fetch(`/api/projects/${projectId}/classify`, { method: "POST" });
  return handle<ApiClassificationReview>(response);
}

export async function getClassificationReview(
  projectId: string
): Promise<ApiClassificationReview> {
  const response = await fetch(`/api/projects/${projectId}/classification`, {
    cache: "no-store",
  });
  return handle<ApiClassificationReview>(response);
}

export async function updateStoryClassification(
  projectId: string,
  storyId: string,
  payload: {
    story_type: StoryType;
    justification?: string | null;
    assignee_id?: string | null;
    agent_config_id?: string | null;
  }
): Promise<ApiClassificationStory> {
  const response = await fetch(
    `/api/projects/${projectId}/stories/${storyId}/classification`,
    {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }
  );
  return handle<ApiClassificationStory>(response);
}

export async function getProjectMembers(projectId: string): Promise<ApiProjectMember[]> {
  const response = await fetch(`/api/projects/${projectId}/members`, { cache: "no-store" });
  return handle<ApiProjectMember[]>(response);
}

export async function validateStage2(
  projectId: string,
  decision: "approved" | "rejected",
  changes?: string
): Promise<{ stage_number: number; status: string }> {
  const response = await fetch(`/api/projects/${projectId}/pipeline/stage2/validate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ decision, changes }),
  });
  return handle<{ stage_number: number; status: string }>(response);
}
