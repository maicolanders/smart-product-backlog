"use client";

import { useEffect, useId, useState } from "react";
import { Bot, Key, Loader2, Plus, Power, ShieldCheck, Trash2 } from "lucide-react";

import { Select } from "@/components/ui/select";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";
import { ApiError } from "@/lib/api/client";
import {
  CUSTOM_MODEL_OPTION,
  LOCAL_AGENT_PROVIDERS,
  agentProviderLabels,
  createAgentConfig,
  deleteAgentConfig,
  listAgentConfigs,
  setAgentConfigActive,
  providerModelOptions,
  type AgentProvider,
  type ApiAgentConfig,
} from "@/lib/api/agent-configs";

const providerOptions = Object.entries(agentProviderLabels) as [AgentProvider, string][];

function errorText(err: unknown, fallback: string) {
  return err instanceof ApiError ? err.message : fallback;
}

// Fila de un agente configurado con sus acciones: inactivar/activar (la key
// se conserva) y eliminar (pide confirmación en la misma fila).
function AgentConfigRow({
  config,
  onChanged,
  onDeleted,
}: {
  config: ApiAgentConfig;
  onChanged: (config: ApiAgentConfig) => void;
  onDeleted: (configId: string) => void;
}) {
  const [busy, setBusy] = useState<"toggle" | "delete" | null>(null);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleToggle() {
    setError(null);
    setBusy("toggle");
    try {
      onChanged(await setAgentConfigActive(config.id, !config.is_active));
    } catch (err) {
      setError(errorText(err, "No pudimos actualizar el agente."));
    } finally {
      setBusy(null);
    }
  }

  async function handleDelete() {
    setError(null);
    setBusy("delete");
    try {
      await deleteAgentConfig(config.id);
      onDeleted(config.id);
    } catch (err) {
      setError(errorText(err, "No pudimos eliminar el agente."));
      setConfirmDelete(false);
      setBusy(null);
    }
  }

  return (
    <li className="rounded-md border border-border bg-background/60 px-3.5 py-2.5">
      <div className="flex flex-col gap-2.5 sm:flex-row sm:items-center sm:gap-3">
        <span className={cn("min-w-0 flex-1", !config.is_active && "opacity-60")}>
          <span className="block text-sm font-medium text-foreground">
            {agentProviderLabels[config.provider]}
            {config.model_name && (
              <span className="ml-2 text-xs text-muted-foreground">{config.model_name}</span>
            )}
          </span>
          {config.base_url && (
            <span className="mt-0.5 block truncate text-xs text-muted-foreground">
              {config.base_url}
            </span>
          )}
        </span>
        <span className="flex flex-wrap items-center gap-1.5">
          {config.has_api_key && (
            <Badge variant="outline">
              <Key className="size-3" />
              Key guardada
            </Badge>
          )}
          {config.is_active ? (
            <Badge variant="success">
              <ShieldCheck className="size-3" />
              Activo
            </Badge>
          ) : (
            <Badge>Inactivo</Badge>
          )}
        </span>
        <span className="flex gap-1.5">
          {confirmDelete ? (
            <>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setConfirmDelete(false)}
                disabled={busy !== null}
              >
                Cancelar
              </Button>
              <Button variant="destructive" size="sm" onClick={handleDelete} disabled={busy !== null}>
                {busy === "delete" ? <Loader2 className="animate-spin" /> : <Trash2 />}
                Confirmar
              </Button>
            </>
          ) : (
            <>
              <Button variant="outline" size="sm" onClick={handleToggle} disabled={busy !== null}>
                {busy === "toggle" ? <Loader2 className="animate-spin" /> : <Power />}
                {config.is_active ? "Inactivar" : "Activar"}
              </Button>
              <Button
                variant="ghost"
                size="sm"
                aria-label={`Eliminar ${agentProviderLabels[config.provider]}`}
                onClick={() => setConfirmDelete(true)}
                disabled={busy !== null}
              >
                <Trash2 />
                Eliminar
              </Button>
            </>
          )}
        </span>
      </div>
      {confirmDelete && (
        <p className="mt-2 text-xs text-muted-foreground">
          Se eliminará la configuración y su API key cifrada. Esta acción no se puede deshacer.
        </p>
      )}
      {error && <Alert className="mt-2">{error}</Alert>}
    </li>
  );
}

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
          cifrada y nunca se vuelve a mostrar. Si una key vence o cambia, inactiva o
          elimina ese agente y guarda uno nuevo: solo los agentes activos se usan.
        </p>

        {loadError && (
          <Alert className="mt-5">{loadError}</Alert>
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
                <AgentConfigRow
                  key={config.id}
                  config={config}
                  onChanged={(updated) =>
                    setConfigs((current) =>
                      current.map((c) => (c.id === updated.id ? updated : c))
                    )
                  }
                  onDeleted={(configId) =>
                    setConfigs((current) => current.filter((c) => c.id !== configId))
                  }
                />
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
            <Select
              id={providerId}
              value={provider}
              onChange={(e) => handleSelectProvider(e.target.value as AgentProvider)}
            >
              {providerOptions.map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </Select>
          </div>

          <div className="flex flex-col gap-2">
            <Label htmlFor={modelId}>Modelo</Label>
            <Select
              id={modelId}
              value={modelChoice}
              onChange={(e) => setModelChoice(e.target.value)}
            >
              {modelOptions.map((model) => (
                <option key={model} value={model}>
                  {model}
                </option>
              ))}
              <option value={CUSTOM_MODEL_OPTION}>Otro (personalizado)</option>
            </Select>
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
            <Alert className="sm:col-span-2">{createError}</Alert>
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
