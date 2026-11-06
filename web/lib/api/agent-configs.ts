import { ApiError } from "@/lib/api/client";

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

// Modelos conocidos por proveedor, para ofrecerlos como lista. Un proveedor
// puede tener modelos fuera de esta lista (nuevos lanzamientos, builds
// locales personalizados en Ollama/HuggingFace, etc.), así que cada lista
// siempre incluye la opción "Otro" que habilita un campo de texto libre.
export const CUSTOM_MODEL_OPTION = "__custom__";

export const providerModelOptions: Record<AgentProvider, string[]> = {
  openai: ["gpt-4o", "gpt-4o-mini", "gpt-4.1", "gpt-4.1-mini", "o3-mini", "o1"],
  anthropic: [
    "claude-opus-5-5",
    "claude-sonnet-5-5",
    "claude-haiku-4-5-20251001",
    "claude-fable-5-1",
  ],
  gemini: ["gemini-2.5-pro", "gemini-2.5-flash", "gemini-2.0-flash"],
  deepseek: ["deepseek-chat", "deepseek-reasoner"],
  ollama: ["llama3.1", "llama3", "mistral", "qwen2.5", "phi3"],
  huggingface: [
    "meta-llama/Llama-3.1-8B-Instruct",
    "mistralai/Mistral-7B-Instruct-v0.3",
    "Qwen/Qwen2.5-7B-Instruct",
  ],
  otro: [],
};

export type ApiAgentConfig = {
  id: string;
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

type ErrorBody = { detail?: string | { msg?: string }[] };

function errorMessage(body: ErrorBody | null): string {
  if (!body?.detail) return "Ocurrió un error inesperado. Intenta de nuevo.";
  if (typeof body.detail === "string") return body.detail;
  return body.detail[0]?.msg ?? "Los datos ingresados no son válidos.";
}

export async function createAgentConfig(
  payload: CreateAgentConfigPayload
): Promise<ApiAgentConfig> {
  const response = await fetch("/api/agent-configs", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(errorMessage(data), response.status);
  return data as ApiAgentConfig;
}

export async function listAgentConfigs(): Promise<ApiAgentConfig[]> {
  const response = await fetch("/api/agent-configs", { cache: "no-store" });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(errorMessage(data), response.status);
  return data as ApiAgentConfig[];
}

// Un agente inactivo conserva su API key pero no se usa en las llamadas a la IA.
export async function setAgentConfigActive(
  configId: string,
  isActive: boolean
): Promise<ApiAgentConfig> {
  const response = await fetch(`/api/agent-configs/${configId}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ is_active: isActive }),
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(errorMessage(data), response.status);
  return data as ApiAgentConfig;
}

export async function deleteAgentConfig(configId: string): Promise<void> {
  const response = await fetch(`/api/agent-configs/${configId}`, { method: "DELETE" });
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new ApiError(errorMessage(data), response.status);
  }
}
