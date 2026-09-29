"use client";

import { useEffect, useId, useState } from "react";
import { AlertCircle, Bot, Key, Loader2, Plus, ShieldCheck } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { ApiError } from "@/lib/api/client";
import {
  LOCAL_AGENT_PROVIDERS,
  agentProviderLabels,
  createAgentConfig,
  listAgentConfigs,
  listMyProjects,
  type AgentProvider,
  type ApiAgentConfig,
  type ApiProject,
} from "@/lib/api/projects";

const providerOptions = Object.entries(agentProviderLabels) as [AgentProvider, string][];

function AgentesIaSection() {
  const [projects, setProjects] = useState<ApiProject[]>([]);
  const [isLoadingProjects, setIsLoadingProjects] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [selectedProjectId, setSelectedProjectId] = useState<string>("");

  const [configs, setConfigs] = useState<ApiAgentConfig[]>([]);
  const [isLoadingConfigs, setIsLoadingConfigs] = useState(true);

  const [provider, setProvider] = useState<AgentProvider>("openai");
  const [modelName, setModelName] = useState("");
  const [apiKey, setApiKey] = useState("");
  const [baseUrl, setBaseUrl] = useState("");
  const [isCreating, setIsCreating] = useState(false);
  const [createError, setCreateError] = useState<string | null>(null);

  const providerId = useId();
  const modelId = useId();
  const apiKeyId = useId();
  const baseUrlId = useId();

  const isLocalProvider = LOCAL_AGENT_PROVIDERS.has(provider);

  useEffect(() => {
    listMyProjects({ pageSize: 100 })
      .then(({ items }) => {
        setProjects(items);
        if (items.length > 0) setSelectedProjectId(items[0].id);
      })
      .catch(() => setLoadError("No pudimos cargar tus proyectos."))
      .finally(() => setIsLoadingProjects(false));
  }, []);

  useEffect(() => {
    if (!selectedProjectId) return;
    listAgentConfigs(selectedProjectId)
      .then(setConfigs)
      .catch(() => setLoadError("No pudimos cargar los agentes configurados."))
      .finally(() => setIsLoadingConfigs(false));
  }, [selectedProjectId]);

  function handleSelectProject(nextProjectId: string) {
    setSelectedProjectId(nextProjectId);
    setConfigs([]);
    setIsLoadingConfigs(!!nextProjectId);
  }

  async function handleCreate(event: React.FormEvent) {
    event.preventDefault();
    if (!selectedProjectId) return;
    setCreateError(null);
    setIsCreating(true);
    try {
      await createAgentConfig(selectedProjectId, {
        provider,
        model_name: modelName.trim() || undefined,
        api_key: isLocalProvider ? undefined : apiKey.trim() || undefined,
        base_url: isLocalProvider ? baseUrl.trim() || undefined : undefined,
      });
      setModelName("");
      setApiKey("");
      setBaseUrl("");
      const updated = await listAgentConfigs(selectedProjectId);
      setConfigs(updated);
    } catch (err) {
      setCreateError(
        err instanceof ApiError ? err.message : "No pudimos guardar la configuración."
      );
    } finally {
      setIsCreating(false);
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <Card className="p-6 sm:p-8">
        <div className="flex items-center gap-3">
          <span className="flex size-9 items-center justify-center rounded-md bg-accent-audio-bg">
            <Bot className="size-4 text-accent-audio-fg" />
          </span>
          <h2 className="font-display text-xl text-foreground">Agentes de IA</h2>
        </div>
        <p className="mt-1.5 text-sm text-muted-foreground">
          Configura el proveedor de IA que se usará para analizar las fuentes de este
          proyecto. La API key se guarda cifrada y nunca se vuelve a mostrar.
        </p>

        {loadError && (
          <div className="mt-5 flex items-start gap-2 rounded-md bg-destructive/10 px-3.5 py-3 text-sm text-destructive">
            <AlertCircle className="mt-0.5 size-4 shrink-0" />
            <span>{loadError}</span>
          </div>
        )}

        {isLoadingProjects ? (
          <p className="mt-5 text-sm text-muted-foreground">Cargando proyectos...</p>
        ) : projects.length === 0 ? (
          <p className="mt-5 text-sm text-muted-foreground">
            Crea un proyecto primero para poder configurar un agente de IA.
          </p>
        ) : (
          <>
            <div className="mt-6 flex flex-col gap-2 sm:max-w-sm">
              <Label htmlFor="project-select">Proyecto</Label>
              <select
                id="project-select"
                value={selectedProjectId}
                onChange={(e) => handleSelectProject(e.target.value)}
                className="h-11 rounded-sm border border-input bg-card px-3.5 text-[15px] text-foreground outline-none transition-colors focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/20"
              >
                {projects.map((project) => (
                  <option key={project.id} value={project.id}>
                    {project.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="mt-6">
              {isLoadingConfigs ? (
                <p className="text-sm text-muted-foreground">Cargando configuraciones...</p>
              ) : configs.length === 0 ? (
                <p className="text-sm text-muted-foreground">
                  Este proyecto todavía no tiene ningún agente de IA configurado.
                </p>
              ) : (
                <ul className="flex flex-col gap-2">
                  {configs.map((config) => (
                    <li
                      key={config.id}
                      className="flex items-center justify-between gap-3 rounded-md border border-border bg-background/60 px-3.5 py-2.5"
                    >
                      <span className="min-w-0 flex-1">
                        <span className="block text-sm font-medium text-foreground">
                          {agentProviderLabels[config.provider]}
                          {config.model_name && (
                            <span className="ml-2 text-xs text-muted-foreground">
                              {config.model_name}
                            </span>
                          )}
                        </span>
                        {config.base_url && (
                          <span className="mt-0.5 block truncate text-xs text-muted-foreground">
                            {config.base_url}
                          </span>
                        )}
                      </span>
                      {config.has_api_key && (
                        <Badge variant="outline">
                          <Key className="size-3" />
                          Key guardada
                        </Badge>
                      )}
                      {config.is_active && (
                        <Badge>
                          <ShieldCheck className="size-3" />
                          Activo
                        </Badge>
                      )}
                    </li>
                  ))}
                </ul>
              )}
            </div>

            <form
              onSubmit={handleCreate}
              className="mt-6 grid gap-5 border-t border-border pt-6 sm:grid-cols-2"
            >
              <div className="flex flex-col gap-2">
                <Label htmlFor={providerId}>Proveedor</Label>
                <select
                  id={providerId}
                  value={provider}
                  onChange={(e) => setProvider(e.target.value as AgentProvider)}
                  className="h-11 rounded-sm border border-input bg-card px-3.5 text-[15px] text-foreground outline-none transition-colors focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/20"
                >
                  {providerOptions.map(([value, label]) => (
                    <option key={value} value={value}>
                      {label}
                    </option>
                  ))}
                </select>
              </div>
              <div className="flex flex-col gap-2">
                <Label htmlFor={modelId}>Modelo (opcional)</Label>
                <Input
                  id={modelId}
                  placeholder="Ej. gpt-4o, claude-sonnet-5, llama3"
                  value={modelName}
                  onChange={(e) => setModelName(e.target.value)}
                />
              </div>

              {isLocalProvider ? (
                <div className="flex flex-col gap-2 sm:col-span-2">
                  <Label htmlFor={baseUrlId}>URL del servidor local</Label>
                  <Input
                    id={baseUrlId}
                    placeholder="Ej. http://localhost:11434"
                    value={baseUrl}
                    onChange={(e) => setBaseUrl(e.target.value)}
                  />
                </div>
              ) : (
                <div className="flex flex-col gap-2 sm:col-span-2">
                  <Label htmlFor={apiKeyId}>API key</Label>
                  <Input
                    id={apiKeyId}
                    type="password"
                    placeholder="sk-..."
                    value={apiKey}
                    onChange={(e) => setApiKey(e.target.value)}
                  />
                </div>
              )}

              {createError && (
                <div className="flex items-start gap-2 rounded-md bg-destructive/10 px-3.5 py-3 text-sm text-destructive sm:col-span-2">
                  <AlertCircle className="mt-0.5 size-4 shrink-0" />
                  <span>{createError}</span>
                </div>
              )}

              <div className="sm:col-span-2">
                <Button
                  type="submit"
                  disabled={
                    isCreating ||
                    (isLocalProvider ? !baseUrl.trim() : !apiKey.trim())
                  }
                >
                  {isCreating ? <Loader2 className="animate-spin" /> : <Plus />}
                  Guardar configuración
                </Button>
              </div>
            </form>
          </>
        )}
      </Card>
    </div>
  );
}

export { AgentesIaSection };
