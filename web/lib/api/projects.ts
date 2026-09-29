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

export type AgentProvider =
  | "openai"
  | "anthropic"
  | "gemini"
  | "deepseek"
  | "ollama"
  | "huggingface"
  | "otro";

export const LOCAL_AGENT_PROVIDERS = new Set<AgentProvider>(["ollama", "huggingface"]);

export const agentProviderLabels: Record<AgentProvider, string> = {
  openai: "OpenAI",
  anthropic: "Claude (Anthropic)",
  gemini: "Google Gemini",
  deepseek: "DeepSeek",
  ollama: "Ollama (local)",
  huggingface: "Hugging Face (local)",
  otro: "Otro",
};

export type ApiAgentConfig = {
  id: string;
  project_id: string;
  provider: AgentProvider;
  model_name: string | null;
  base_url: string | null;
  has_api_key: boolean;
  is_active: boolean;
  created_at: string;
};

export type CreateAgentConfigPayload = {
  provider: AgentProvider;
  model_name?: string;
  base_url?: string;
  api_key?: string;
};

export async function createAgentConfig(
  projectId: string,
  payload: CreateAgentConfigPayload
): Promise<ApiAgentConfig> {
  const response = await fetch(`/api/projects/${projectId}/agent-configs`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(errorMessage(data), response.status);
  return data as ApiAgentConfig;
}

export async function listAgentConfigs(projectId: string): Promise<ApiAgentConfig[]> {
  const response = await fetch(`/api/projects/${projectId}/agent-configs`, {
    cache: "no-store",
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(errorMessage(data), response.status);
  return data as ApiAgentConfig[];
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
