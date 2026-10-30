import { ApiError } from "@/lib/api/client";
import type { StoryType } from "@/lib/api/classification";

export type Confidence = "baja" | "media" | "alta";

export type ApiEstimationFactor = {
  key: string;
  // null: el agente no tuvo información suficiente para valorarlo.
  value: number | null;
  justification: string | null;
};

export type ApiEstimationQuestion = {
  question: string;
  answer: string | null;
};

export type ApiEstimation = {
  factors: ApiEstimationFactor[];
  questions: ApiEstimationQuestion[];
  confidence: Confidence | null;
  effort: number | null;
  story_points: number | null;
  needs_spike: boolean;
  adjusted_by_user: boolean;
};

export type ApiEstimationStory = {
  id: string;
  epic_id: string;
  epic_title: string;
  role: string | null;
  need: string | null;
  benefit: string | null;
  acceptance_criteria: string[];
  story_type: StoryType | null;
  status: string;
  estimation: ApiEstimation | null;
};

export type ApiFactorRubric = {
  key: string;
  label: string;
  // Anclas de la escala: 1 = low, 3 = mid, 5 = high (2 y 4 son intermedios).
  low: string;
  mid: string;
  high: string;
};

export type ApiStoryPointBand = {
  max_effort: number;
  story_points: number;
};

// Rúbrica y calibración vigentes en el backend, para explicar cada cálculo.
export type ApiEstimationReference = {
  rubrics: Record<StoryType, ApiFactorRubric[]>;
  uncertainty_factor: string;
  uncertainty_step: number;
  spike_factors: string[];
  max_value: number;
  bands: ApiStoryPointBand[];
};

export type ApiEstimationReview = {
  stories: ApiEstimationStory[];
  reference: ApiEstimationReference;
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

export async function estimateProject(projectId: string): Promise<ApiEstimationReview> {
  const response = await fetch(`/api/projects/${projectId}/estimate`, { method: "POST" });
  return handle<ApiEstimationReview>(response);
}

export async function getEstimationReview(projectId: string): Promise<ApiEstimationReview> {
  const response = await fetch(`/api/projects/${projectId}/estimation`, {
    cache: "no-store",
  });
  return handle<ApiEstimationReview>(response);
}

export async function updateStoryEstimation(
  projectId: string,
  storyId: string,
  payload: { factors: Record<string, number | null>; answers?: (string | null)[] }
): Promise<ApiEstimation> {
  const response = await fetch(`/api/projects/${projectId}/stories/${storyId}/estimation`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return handle<ApiEstimation>(response);
}

export async function reestimateStory(
  projectId: string,
  storyId: string,
  answers: (string | null)[]
): Promise<ApiEstimation> {
  const response = await fetch(`/api/projects/${projectId}/stories/${storyId}/reestimate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ answers }),
  });
  return handle<ApiEstimation>(response);
}

export async function validateStage3(
  projectId: string,
  decision: "approved" | "rejected",
  changes?: string
): Promise<{ stage_number: number; status: string }> {
  const response = await fetch(`/api/projects/${projectId}/pipeline/stage3/validate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ decision, changes }),
  });
  return handle<{ stage_number: number; status: string }>(response);
}
