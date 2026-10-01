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
  CUSTOM_MODEL_OPTION,
  LOCAL_AGENT_PROVIDERS,
  agentProviderLabels,
  createAgentConfig,
  listAgentConfigs,
  providerModelOptions,
  type AgentProvider,
  type ApiAgentConfig,
} from "@/lib/api/agent-configs";

const providerOptions = Object.entries(agentProviderLabels) as [AgentProvider, string][];

function AgentesIaSection() {
  const [configs, setConfigs] = useState<ApiAgentConfig[]>([]);
  const [isLoadingConfigs, setIsLoadingConfigs] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [provider, setProvider] = useState<AgentProvider>("openai");
  const [modelChoice, setModelChoice] = useState<string>(providerModelOptions.openai[0]);
  const [customModel, setCustomModel] = useState("");
  const [apiKey, setApiKey] = useState("");
  const [baseUrl, setBaseUrl] = useState("");
  const [isCreating, setIsCreating] = useState(false);
  const [createError, setCreateError] = useState<string | null>(null);

  const providerId = useId();
  const modelId = useId();
  const customModelId = useId();
  const apiKeyId = useId();
  const baseUrlId = useId();

  const isLocalProvider = LOCAL_AGENT_PROVIDERS.has(provider);
  const modelOptions = providerModelOptions[provider];
  const isCustomModel = modelChoice === CUSTOM_MODEL_OPTION;
  const resolvedModelName = isCustomModel ? customModel.trim() : modelChoice;

  useEffect(() => {
    listAgentConfigs()
      .then(setConfigs)
      .catch(() => setLoadError("No pudimos cargar tus agentes configurados."))
      .finally(() => setIsLoadingConfigs(false));
  }, []);

  function handleSelectProvider(nextProvider: AgentProvider) {
    setProvider(nextProvider);
    const options = providerModelOptions[nextProvider];
    setModelChoice(options.length > 0 ? options[0] : CUSTOM_MODEL_OPTION);
    setCustomModel("");
  }

  async function handleCreate(event: React.FormEvent) {
    event.preventDefault();
    setCreateError(null);
    setIsCreating(true);
    try {
      await createAgentConfig({
        provider,
        model_name: resolvedModelName || undefined,
        api_key: isLocalProvider ? undefined : apiKey.trim() || undefined,
        base_url: isLocalProvider ? baseUrl.trim() || undefined : undefined,
      });
      setApiKey("");
      setBaseUrl("");
      setCustomModel("");
      const updated = await listAgentConfigs();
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
          Configura el proveedor de IA de tu cuenta: quedará disponible para analizar
          las fuentes de todos tus proyectos, no solo uno. La API key se guarda
          cifrada y nunca se vuelve a mostrar.
        </p>

        {loadError && (
          <div className="mt-5 flex items-start gap-2 rounded-md bg-destructive/10 px-3.5 py-3 text-sm text-destructive">
            <AlertCircle className="mt-0.5 size-4 shrink-0" />
            <span>{loadError}</span>
          </div>
        )}

        <div className="mt-6">
          {isLoadingConfigs ? (
            <p className="text-sm text-muted-foreground">Cargando configuraciones...</p>
          ) : configs.length === 0 ? (
            <p className="text-sm text-muted-foreground">
              Todavía no tienes ningún agente de IA configurado.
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
              onChange={(e) => handleSelectProvider(e.target.value as AgentProvider)}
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
            <Label htmlFor={modelId}>Modelo</Label>
            <select
              id={modelId}
              value={modelChoice}
              onChange={(e) => setModelChoice(e.target.value)}
              className="h-11 rounded-sm border border-input bg-card px-3.5 text-[15px] text-foreground outline-none transition-colors focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/20"
            >
              {modelOptions.map((model) => (
                <option key={model} value={model}>
                  {model}
                </option>
              ))}
              <option value={CUSTOM_MODEL_OPTION}>Otro (personalizado)</option>
            </select>
          </div>

          {isCustomModel && (
            <div className="flex flex-col gap-2 sm:col-span-2">
              <Label htmlFor={customModelId}>Nombre del modelo</Label>
              <Input
                id={customModelId}
                placeholder="Ej. gpt-5, mi-modelo-local-4b"
                value={customModel}
                onChange={(e) => setCustomModel(e.target.value)}
              />
            </div>
          )}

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
                (isLocalProvider ? !baseUrl.trim() : !apiKey.trim()) ||
                (isCustomModel && !customModel.trim())
              }
            >
              {isCreating ? <Loader2 className="animate-spin" /> : <Plus />}
              Guardar configuración
            </Button>
          </div>
        </form>
      </Card>
    </div>
  );
}

export { AgentesIaSection };
