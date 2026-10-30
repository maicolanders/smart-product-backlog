import { ApiError } from "@/lib/api/client";
import type { StoryType } from "@/lib/api/classification";
import type {
  ApiEstimationFactor,
  ApiEstimationQuestion,
  ApiFactorRubric,
  Confidence,
} from "@/lib/api/estimation";

export type PrioritizationMethod = "WSJF" | "valor_esfuerzo" | "MoSCoW";
export type MoscowCategory = "Must" | "Should" | "Could" | "Won't";

export type ApiPrioritization = {
  method: PrioritizationMethod;
  factors: ApiEstimationFactor[];
  moscow: MoscowCategory | null;
  moscow_justification: string | null;
  questions: ApiEstimationQuestion[];
  confidence: Confidence | null;
  // null si falta algún dato que pide el método vigente.
  score: number | null;
  // Posición en el backlog (1 = más prioritaria).
  priority: number | null;
  adjusted_by_user: boolean;
};

export type ApiPrioritizationStory = {
  id: string;
  epic_id: string;
  epic_title: string;
  role: string | null;
  need: string | null;
  benefit: string | null;
  acceptance_criteria: string[];
  story_type: StoryType | null;
  status: string;
  story_points: number | null;
  needs_spike: boolean;
  // Tamaño usado como esfuerzo: los SP, o la banda de su puntaje si es spike.
  job_size: number | null;
  prioritization: ApiPrioritization | null;
};

export type ApiPrioritizationMethod = {
  key: PrioritizationMethod;
  label: string;
  formula: string;
  description: string;
};

export type ApiMoscowCategory = {
  key: MoscowCategory;
  label: string;
  description: string;
};

// Métodos, rúbrica de valor y categorías vigentes en el backend.
export type ApiPrioritizationReference = {
  methods: ApiPrioritizationMethod[];
  value_rubric: ApiFactorRubric[];
  business_value_factor: string;
  moscow_categories: ApiMoscowCategory[];
};

// Las HU vienen ya ordenadas por prioridad.
export type ApiPrioritizationReview = {
  method: PrioritizationMethod;
  stories: ApiPrioritizationStory[];
  reference: ApiPrioritizationReference;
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

function sendJson(url: string, method: string, body: unknown): Promise<Response> {
  return fetch(url, {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

export async function prioritizeProject(projectId: string): Promise<ApiPrioritizationReview> {
  const response = await fetch(`/api/projects/${projectId}/prioritize`, { method: "POST" });
  return handle<ApiPrioritizationReview>(response);
}

export async function getPrioritizationReview(projectId: string): Promise<ApiPrioritizationReview> {
  const response = await fetch(`/api/projects/${projectId}/prioritization`, {
    cache: "no-store",
  });
  return handle<ApiPrioritizationReview>(response);
}

export async function setPrioritizationMethod(
  projectId: string,
  method: PrioritizationMethod
): Promise<ApiPrioritizationReview> {
  const response = await sendJson(`/api/projects/${projectId}/prioritization/method`, "PUT", {
    method,
  });
  return handle<ApiPrioritizationReview>(response);
}

export async function updateStoryPrioritization(
  projectId: string,
  storyId: string,
  payload: {
    factors: Record<string, number | null>;
    moscow: MoscowCategory | null;
    answers?: (string | null)[];
  }
): Promise<ApiPrioritizationReview> {
  const response = await sendJson(
    `/api/projects/${projectId}/stories/${storyId}/prioritization`,
    "PATCH",
    payload
  );
  return handle<ApiPrioritizationReview>(response);
}

export async function reprioritizeStory(
  projectId: string,
  storyId: string,
  answers: (string | null)[]
): Promise<ApiPrioritizationReview> {
  const response = await sendJson(
    `/api/projects/${projectId}/stories/${storyId}/reprioritize`,
    "POST",
    { answers }
  );
  return handle<ApiPrioritizationReview>(response);
}

export async function moveStoryPriority(
  projectId: string,
  storyId: string,
  direction: "up" | "down"
): Promise<ApiPrioritizationReview> {
  const response = await sendJson(
    `/api/projects/${projectId}/stories/${storyId}/priority/move`,
    "POST",
    { direction }
  );
  return handle<ApiPrioritizationReview>(response);
}

export async function validateStage4(
  projectId: string,
  decision: "approved" | "rejected",
  changes?: string
): Promise<{ stage_number: number; status: string }> {
  const response = await sendJson(`/api/projects/${projectId}/pipeline/stage4/validate`, "POST", {
    decision,
    changes,
  });
  return handle<{ stage_number: number; status: string }>(response);
}
