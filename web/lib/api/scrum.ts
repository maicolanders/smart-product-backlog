import { ApiError } from "@/lib/api/client";
import { storyTitle } from "@/lib/api/insights";

export type BoardStatus = "todo" | "in_progress" | "review" | "done";
export type ReviewResult = "accepted" | "rejected";
export type SprintStatus = "planned" | "active" | "closed";
export type RetroCategory = "went_well" | "to_improve" | "action";
export type DefectSeverity = "baja" | "media" | "alta";
export type NotesType = "planning" | "review" | "retro";

export type ApiScrumStory = {
  id: string;
  priority: number | null;
  epic_title: string;
  role: string | null;
  need: string | null;
  story_type: string | null;
  story_points: number;
  assignee_id: string | null;
  assignee_name: string | null;
};

export type ApiMember = { user_id: string; name: string };

export type ApiSprintSummary = {
  id: string;
  number: number;
  goal: string | null;
  status: SprintStatus;
  start_date: string;
  end_date: string;
  committed_points: number;
  planned_points: number;
  completed_points: number;
  completed_stories: number;
  carry_over_stories: number;
  carry_over_points: number;
  accepted: number;
  rejected: number;
  defects: number;
  escaped_defects: number;
  avg_cycle_days: number | null;
  avg_mood: number | null;
};

export type ApiScrumOverview = {
  sprints: ApiSprintSummary[];
  available: { story: ApiScrumStory; carried_over: boolean }[];
  suggested_capacity: number;
};

export type ApiSprint = {
  id: string;
  number: number;
  goal: string | null;
  status: SprintStatus;
  start_date: string;
  end_date: string;
  committed_points: number;
};

export type ApiSprintItem = {
  id: string;
  story: ApiScrumStory | null;
  story_points: number;
  board_status: BoardStatus;
  review_result: ReviewResult | null;
  carried_over: boolean;
  started_at: string | null;
  done_at: string | null;
};

export type ApiSprintBoard = {
  sprint: ApiSprint;
  items: ApiSprintItem[];
  members: ApiMember[];
  notes: Partial<Record<NotesType, string | null>>;
};

export type ApiDailyEntry = {
  user_id: string;
  user_name: string;
  yesterday: string | null;
  today: string | null;
  blockers: string | null;
  mood: number;
};

export type ApiDaily = { date: string; entries: ApiDailyEntry[]; missing: ApiMember[] };

export type ApiRetroItem = {
  id: string;
  category: RetroCategory;
  text: string;
  owner_id: string | null;
  owner_name: string | null;
  done: boolean;
};

export type ApiRetro = {
  notes: string | null;
  items: ApiRetroItem[];
  dimensions: string[];
  my_scores: Record<string, number>;
  team_scores: Record<string, number>;
  respondents: number;
  members: ApiMember[];
};

export type ApiDefect = {
  id: string;
  story_id: string | null;
  title: string;
  severity: DefectSeverity;
  escaped: boolean;
  created_at: string | null;
  resolved_at: string | null;
};

export type ApiDayPoint = { day: string; value: number };

export type ApiScrumMetrics = {
  project_name: string;
  current_sprint_number: number | null;
  sprints: ApiSprintSummary[];
  active: {
    id: string;
    number: number;
    goal: string | null;
    start_date: string;
    end_date: string;
    total_points: number;
    done_points: number;
    progress_percent: number;
    elapsed_percent: number;
    overdue: boolean;
    status_counts: Record<BoardStatus, number>;
    burndown: ApiDayPoint[];
    wip_trend: ApiDayPoint[];
    aging: { story: ApiScrumStory | null; board_status: BoardStatus; days: number }[];
    blockers: { user_name: string; day: string; text: string }[];
  } | null;
  flow: {
    wip: number;
    avg_cycle_days: number | null;
    median_cycle_days: number | null;
    avg_throughput: number | null;
  };
  velocity: {
    average: number | null;
    say_do_percent: number | null;
    suggested_capacity: number;
  };
  quality: {
    acceptance_percent: number | null;
    accepted: number;
    rejected: number;
    defects: number;
    escaped_defects: number;
    open_defects: number;
    carry_over_percent: number | null;
  };
  team: {
    avg_mood: number | null;
    previous_mood: number | null;
    health: { dimension: string; current: number | null; previous: number | null }[];
  };
  members: {
    user_id: string;
    name: string;
    assigned_stories: number;
    assigned_points: number;
    wip: number;
    completed_stories: number;
    completed_points: number;
    avg_cycle_days: number | null;
    blockers: number;
    avg_mood: number | null;
    dailies: number;
  }[];
};

// ---- Etiquetas compartidas ----

export const BOARD_COLUMNS: { status: BoardStatus; label: string }[] = [
  { status: "todo", label: "Por hacer" },
  { status: "in_progress", label: "En progreso" },
  { status: "review", label: "En revisión" },
  { status: "done", label: "Hecho" },
];

export const SPRINT_STATUS_LABEL: Record<SprintStatus, string> = {
  planned: "Planificado",
  active: "En curso",
  closed: "Cerrado",
};

export const HEALTH_LABELS: Record<string, string> = {
  colaboracion: "Colaboración",
  carga_trabajo: "Carga de trabajo",
  claridad_objetivos: "Claridad de objetivos",
  motivacion: "Motivación",
  calidad_tecnica: "Calidad técnica",
};

export const MOODS = [
  { value: 1, emoji: "😞", label: "Muy mal" },
  { value: 2, emoji: "🙁", label: "Mal" },
  { value: 3, emoji: "😐", label: "Normal" },
  { value: 4, emoji: "🙂", label: "Bien" },
  { value: 5, emoji: "😄", label: "Muy bien" },
];

export function scrumStoryTitle(story: ApiScrumStory | null): string {
  return story ? storyTitle(story) : "HU eliminada del backlog";
}

// Descarga de las métricas del equipo (el PDF sale de la vista imprimible).
export function scrumMetricsExportHref(projectId: string): string {
  return `/api/projects/${projectId}/scrum/metrics/export?format=csv`;
}

export function formatDay(iso: string): string {
  return new Date(`${iso}T00:00:00`).toLocaleDateString("es", { day: "numeric", month: "short" });
}

// ---- Peticiones (vía proxy /api/projects/:id/scrum) ----

type ErrorBody = { detail?: string | { msg?: string }[] };

async function request<T>(projectId: string, path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`/api/projects/${projectId}/scrum${path}`, {
    ...init,
    headers: init?.body ? { "Content-Type": "application/json" } : undefined,
    cache: "no-store",
  });
  if (response.status === 204) return undefined as T;
  const data = (await response.json().catch(() => null)) as (T & ErrorBody) | null;
  if (!response.ok) {
    const detail = data?.detail;
    const message =
      typeof detail === "string"
        ? detail
        : (detail?.[0]?.msg ?? "Ocurrió un error inesperado. Intenta de nuevo.");
    throw new ApiError(message, response.status);
  }
  return data as T;
}

const json = (method: string, body: unknown): RequestInit => ({
  method,
  body: JSON.stringify(body),
});

export type CreateSprintPayload = {
  goal: string;
  start_date: string;
  end_date: string;
  story_ids: string[];
  notes: string;
};

export const scrumApi = {
  createSprint: (projectId: string, payload: CreateSprintPayload) =>
    request<ApiSprint>(projectId, "/sprints", json("POST", payload)),
  deleteSprint: (projectId: string, sprintId: string) =>
    request<void>(projectId, `/sprints/${sprintId}`, { method: "DELETE" }),
  startSprint: (projectId: string, sprintId: string) =>
    request<ApiSprint>(projectId, `/sprints/${sprintId}/start`, { method: "POST" }),
  closeSprint: (projectId: string, sprintId: string) =>
    request<ApiSprint>(projectId, `/sprints/${sprintId}/close`, { method: "POST" }),
  updateItem: (
    projectId: string,
    sprintId: string,
    itemId: string,
    payload: { board_status?: BoardStatus; review_result?: ReviewResult; clear_review?: boolean }
  ) => request<void>(projectId, `/sprints/${sprintId}/items/${itemId}`, json("PATCH", payload)),
  saveNotes: (projectId: string, sprintId: string, type: NotesType, notes: string) =>
    request<void>(projectId, `/sprints/${sprintId}/notes`, json("PUT", { type, notes })),
  getDaily: (projectId: string, sprintId: string, date: string) =>
    request<ApiDaily>(projectId, `/sprints/${sprintId}/daily?date=${date}`),
  saveDaily: (
    projectId: string,
    sprintId: string,
    payload: { date: string; yesterday: string; today: string; blockers: string; mood: number }
  ) => request<void>(projectId, `/sprints/${sprintId}/daily`, json("PUT", payload)),
  getRetro: (projectId: string, sprintId: string) =>
    request<ApiRetro>(projectId, `/sprints/${sprintId}/retro`),
  addRetroItem: (
    projectId: string,
    sprintId: string,
    payload: { category: RetroCategory; text: string; owner_id: string | null }
  ) => request<void>(projectId, `/sprints/${sprintId}/retro/items`, json("POST", payload)),
  updateRetroItem: (projectId: string, sprintId: string, itemId: string, done: boolean) =>
    request<void>(projectId, `/sprints/${sprintId}/retro/items/${itemId}`, json("PATCH", { done })),
  deleteRetroItem: (projectId: string, sprintId: string, itemId: string) =>
    request<void>(projectId, `/sprints/${sprintId}/retro/items/${itemId}`, { method: "DELETE" }),
  saveHealth: (projectId: string, sprintId: string, scores: Record<string, number>) =>
    request<void>(projectId, `/sprints/${sprintId}/retro/health`, json("PUT", { scores })),
  listDefects: (projectId: string, sprintId: string) =>
    request<ApiDefect[]>(projectId, `/sprints/${sprintId}/defects`),
  createDefect: (
    projectId: string,
    sprintId: string,
    payload: { title: string; severity: DefectSeverity; escaped: boolean; story_id: string | null }
  ) => request<ApiDefect>(projectId, `/sprints/${sprintId}/defects`, json("POST", payload)),
  updateDefect: (
    projectId: string,
    defectId: string,
    payload: { resolved?: boolean; escaped?: boolean }
  ) => request<ApiDefect>(projectId, `/defects/${defectId}`, json("PATCH", payload)),
};
