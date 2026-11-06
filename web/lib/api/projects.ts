import { ApiError } from "@/lib/api/client";

export type SourceType = "audio" | "documentos" | "imagenes" | "texto";

export type ApiProject = {
  id: string;
  name: string;
  description: string | null;
  project_type: string | null;
  created_at: string;
};

export type ApiProjectListItem = ApiProject & {
  member_count: number;
  source_count: number;
  my_role: string;
  // Etapa en curso del pipeline (6 = backlog final aprobado) y su estado.
  current_stage: number;
  stage_status: string;
};

export type ApiProjectListResponse = {
  items: ApiProjectListItem[];
  total: number;
  page: number;
  page_size: number;
};

export const projectTypeLabels: Record<string, string> = {
  web: "Aplicación web",
  mobile: "Aplicación móvil",
  interno: "Sistema interno",
  otro: "Otro",
};

export const projectRoleLabels: Record<string, string> = {
  owner: "Owner",
  member: "Miembro",
  developer: "Developer",
  scrum_master: "Scrum Master",
  product_owner: "Product Owner",
  stakeholder: "Stakeholder",
  other: "Otro",
};

export type ApiSource = {
  id: string;
  project_id: string;
  type: SourceType;
  file_name: string | null;
  status: "uploaded" | "processed";
  created_at: string;
};

type ErrorBody = { detail?: string | { msg?: string }[] };

function errorMessage(body: ErrorBody | null): string {
  if (!body?.detail) return "Ocurrió un error inesperado. Intenta de nuevo.";
  if (typeof body.detail === "string") return body.detail;
  return body.detail[0]?.msg ?? "Los datos ingresados no son válidos.";
}

export type CreateProjectPayload = {
  name?: string;
  description?: string;
  project_type?: string;
  team_id?: string;
  // Plantilla de proyecto: fija el tipo y el método de priorización.
  template_key?: string;
};

export async function createProject(payload: CreateProjectPayload): Promise<ApiProject> {
  const response = await fetch("/api/projects", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(errorMessage(data), response.status);
  return data as ApiProject;
}

export type ListMyProjectsParams = {
  search?: string;
  page?: number;
  pageSize?: number;
};

export async function listMyProjects(
  params: ListMyProjectsParams = {}
): Promise<ApiProjectListResponse> {
  const query = new URLSearchParams();
  if (params.search) query.set("search", params.search);
  query.set("page", String(params.page ?? 1));
  query.set("page_size", String(params.pageSize ?? 10));

  const response = await fetch(`/api/projects?${query.toString()}`, { cache: "no-store" });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(errorMessage(data), response.status);
  return data as ApiProjectListResponse;
}

export async function uploadSource(
  projectId: string,
  file: File,
  type: SourceType
): Promise<ApiSource> {
  const form = new FormData();
  form.append("type", type);
  form.append("file", file);

  const response = await fetch(`/api/projects/${projectId}/sources`, {
    method: "POST",
    body: form,
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(errorMessage(data), response.status);
  return data as ApiSource;
}

export async function listProjectSources(projectId: string): Promise<ApiSource[]> {
  const response = await fetch(`/api/projects/${projectId}/sources`, {
    cache: "no-store",
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(errorMessage(data), response.status);
  return data as ApiSource[];
}
