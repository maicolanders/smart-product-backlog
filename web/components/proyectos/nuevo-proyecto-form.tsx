"use client";

import { useEffect, useId, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";
import {
  Mic,
  FileText,
  Image as ImageIcon,
  AlignLeft,
  UploadCloud,
  ArrowRight,
  Sparkles,
  X,
  Loader2,
  Info,
  LayoutTemplate,
} from "lucide-react";

import { cn } from "@/lib/utils";
import { Select } from "@/components/ui/select";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { PageHeader } from "@/components/ui/page-header";
import { StepBadge } from "@/components/ui/step-badge";
import { AudioRecorder } from "@/components/proyectos/audio-recorder";
import { SourceHistoryList } from "@/components/proyectos/source-history-list";
import {
  createProject,
  listProjectSources,
  uploadSource,
  type ApiSource,
  type SourceType,
} from "@/lib/api/projects";
import { listMyTeams, type ApiTeam } from "@/lib/api/teams";
import { listAgentConfigs } from "@/lib/api/agent-configs";
import { analyzeProject } from "@/lib/api/backlog";
import { ApiError } from "@/lib/api/client";
import type { ApiProjectTemplate } from "@/lib/api/templates.server";

const sourceTypes: {
  id: SourceType;
  label: string;
  description: string;
  formats: string;
  icon: typeof Mic;
  bg: string;
  fg: string;
  accept?: string;
}[] = [
  {
    id: "audio",
    label: "Audio",
    description: "Graba en vivo o sube una grabación",
    formats: "MP3 · WAV · M4A · WEBM",
    icon: Mic,
    bg: "bg-accent-audio-bg",
    fg: "text-accent-audio-fg",
    accept: "audio/*",
  },
  {
    id: "documentos",
    label: "Documentos",
    description: "Requisitos, propuestas, manuales, etc.",
    formats: "PDF · DOCX · XLSX · TXT",
    icon: FileText,
    bg: "bg-accent-docs-bg",
    fg: "text-accent-docs-fg",
    accept: ".pdf,.doc,.docx,.xls,.xlsx,.txt",
  },
  {
    id: "imagenes",
    label: "Imágenes",
    description: "Diagramas, capturas, bocetos",
    formats: "JPG · PNG · GIF",
    icon: ImageIcon,
    bg: "bg-accent-images-bg",
    fg: "text-accent-images-fg",
    accept: "image/*",
  },
  {
    id: "texto",
    label: "Texto adicional",
    description: "Ideas, notas, aclaraciones",
    formats: "Escribe directamente",
    icon: AlignLeft,
    bg: "bg-accent-text-bg",
    fg: "text-accent-text-fg",
  },
];

const DESCRIPTION_MAX = 500;

type PendingFile = {
  localId: string;
  file: File;
  type: SourceType;
};

function makeLocalId() {
  return typeof crypto !== "undefined" && "randomUUID" in crypto
    ? crypto.randomUUID()
    : `${Date.now()}-${Math.random()}`;
}

function NewProjectForm({ template }: { template: ApiProjectTemplate | null }) {
  const router = useRouter();
  const searchParams = useSearchParams();
  const projectIdFromUrl = searchParams.get("proyecto");

  const descriptionId = useId();
  const [projectId, setProjectId] = useState<string | null>(projectIdFromUrl);
  const [projectName, setProjectName] = useState("");
  const [projectType, setProjectType] = useState(template?.project_type ?? "");
  const [description, setDescription] = useState(template?.description ?? "");
  const [teamId, setTeamId] = useState("");
  const [teams, setTeams] = useState<ApiTeam[]>([]);
  const [hasAgentConfig, setHasAgentConfig] = useState<boolean | null>(null);

  const [selectedCategory, setSelectedCategory] = useState<SourceType>("documentos");
  const [noteText, setNoteText] = useState("");
  const [pendingFiles, setPendingFiles] = useState<PendingFile[]>([]);
  const [uploadedThisSession, setUploadedThisSession] = useState<ApiSource[]>([]);
  const [historySources, setHistorySources] = useState<ApiSource[]>([]);
  const [selectedHistoryIds, setSelectedHistoryIds] = useState<Set<string>>(new Set());

  const [isCreatingProject, setIsCreatingProject] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!projectIdFromUrl) return;
    listProjectSources(projectIdFromUrl)
      .then(setHistorySources)
      .catch(() => setError("No pudimos cargar el historial de este proyecto."));
  }, [projectIdFromUrl]);

  useEffect(() => {
    if (projectId) return;
    listMyTeams()
      .then(setTeams)
      .catch(() => {
        // La selección de equipo es opcional; si falla la carga simplemente
        // no se muestra la lista, sin bloquear la creación del proyecto.
      });
  }, [projectId]);

  useEffect(() => {
    listAgentConfigs()
      .then((configs) => setHasAgentConfig(configs.some((config) => config.is_active)))
      .catch(() => setHasAgentConfig(null));
  }, []);

  async function ensureProject(): Promise<string> {
    if (projectId) return projectId;

    setIsCreatingProject(true);
    try {
      const project = await createProject({
        name: projectName,
        description: description || undefined,
        project_type: projectType || undefined,
        team_id: teamId || undefined,
        template_key: template?.key,
      });
      setProjectId(project.id);
      router.replace(`/nuevo-proyecto?proyecto=${project.id}`);
      return project.id;
    } finally {
      setIsCreatingProject(false);
    }
  }

  function addPendingFiles(files: FileList | File[], type: SourceType) {
    const next = Array.from(files).map((file) => ({
      localId: makeLocalId(),
      file,
      type,
    }));
    setPendingFiles((prev) => [...prev, ...next]);
  }

  function addNote() {
    if (!noteText.trim()) return;
    const file = new File([noteText], `nota-${Date.now()}.txt`, { type: "text/plain" });
    addPendingFiles([file], "texto");
    setNoteText("");
  }

  function removePending(localId: string) {
    setPendingFiles((prev) => prev.filter((f) => f.localId !== localId));
  }

  function toggleHistorySelection(id: string) {
    setSelectedHistoryIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  async function handleUploadAll() {
    if (pendingFiles.length === 0) return;
    setError(null);
    setIsUploading(true);

    try {
      const targetProjectId = await ensureProject();
      const results = await Promise.allSettled(
        pendingFiles.map((pending) =>
          uploadSource(targetProjectId, pending.file, pending.type)
        )
      );

      const succeededLocalIds: string[] = [];
      const newSources: ApiSource[] = [];
      results.forEach((result, index) => {
        if (result.status === "fulfilled") {
          newSources.push(result.value);
          succeededLocalIds.push(pendingFiles[index].localId);
        }
      });

      if (newSources.length > 0) {
        setUploadedThisSession((prev) => [...newSources, ...prev]);
      }
      setPendingFiles((prev) =>
        prev.filter((f) => !succeededLocalIds.includes(f.localId))
      );

      const failedCount = results.length - newSources.length;
      if (failedCount > 0) {
        setError(
          `${failedCount} archivo${failedCount === 1 ? "" : "s"} no se pudo cargar. Intenta de nuevo.`
        );
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "No pudimos crear el proyecto.");
    } finally {
      setIsUploading(false);
    }
  }

  async function handleAnalyze() {
    if (!projectId) return;
    setError(null);
    setIsAnalyzing(true);
    try {
      const sourceIds = [
        ...uploadedThisSession.map((s) => s.id),
        ...selectedHistoryIds,
      ];
      await analyzeProject(projectId, sourceIds);
      router.push(`/proyectos/${projectId}/backlog`);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "No pudimos analizar las fuentes.");
      setIsAnalyzing(false);
    }
  }

  const hasPending = pendingFiles.length > 0;
  const readyForAnalysis = uploadedThisSession.length > 0 || selectedHistoryIds.size > 0;
  const activeCategory = sourceTypes.find((s) => s.id === selectedCategory)!;

  // El historial se vuelve a pedir cuando la URL gana ?proyecto= (justo
  // después de subir), así que puede traer de vuelta lo que ya se ve en
  // "uploadedThisSession" — se excluye para no listarlo dos veces.
  const uploadedThisSessionIds = new Set(uploadedThisSession.map((s) => s.id));
  const historySourcesToShow = historySources.filter(
    (source) => !uploadedThisSessionIds.has(source.id)
  );

  return (
    <div className="mx-auto flex max-w-4xl flex-col gap-5 py-6">
      <PageHeader
        eyebrow="Nuevo proyecto"
        title="Comencemos a conocer tu proyecto"
        description="Comparte tus ideas, entrevistas, documentos y notas. Nuestra IA analizará la información para ayudarte a identificar y estructurar los requisitos de tu sistema."
      />

      {template && !projectId && (
        <div className="flex items-start gap-2.5 rounded-lg border border-border bg-secondary/50 px-4 py-3 text-sm text-foreground">
          <LayoutTemplate className="mt-0.5 size-4 shrink-0 text-primary" />
          <p>
            Usando la plantilla <strong>{template.name}</strong>: priorización con{" "}
            <strong>{template.prioritization_method_label}</strong>. Fuentes sugeridas:{" "}
            {template.suggested_sources.join(", ")}.{" "}
            <Link href="/nuevo-proyecto" className="font-medium underline underline-offset-2">
              Quitar plantilla
            </Link>
          </p>
        </div>
      )}

      {hasAgentConfig === false && (
        <div className="flex items-start gap-2.5 rounded-lg border border-accent-audio-fg/20 bg-accent-audio-bg px-4 py-3 text-sm text-accent-audio-fg">
          <Info className="mt-0.5 size-4 shrink-0" />
          <p>
            No tienes un agente de IA activo. Puedes seguir creando el proyecto y
            cargando fuentes, pero el análisis automático no estará disponible hasta que
            configures uno en{" "}
            <Link href="/configuracion" className="font-medium underline underline-offset-2">
              Configuración → Agentes de IA
            </Link>
            .
          </p>
        </div>
      )}

      <Card className="p-6 sm:p-8">
        <div className="flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <StepBadge number={1} />
            <h2 className="font-display text-xl text-foreground">
              Información general
            </h2>
          </div>
          <span className="hidden text-xs text-muted-foreground sm:block">
            {projectId ? "Proyecto creado" : "Todos los campos son opcionales"}
          </span>
        </div>

        <div className="mt-6 grid gap-5 sm:grid-cols-2">
          <div className="flex flex-col gap-2">
            <Label htmlFor="project-name">Nombre del proyecto</Label>
            <Input
              id="project-name"
              placeholder="Ej. Plataforma de gestión..."
              value={projectName}
              disabled={!!projectId}
              onChange={(e) => setProjectName(e.target.value)}
            />
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="project-type">Tipo de proyecto</Label>
            <Select
              id="project-type"
              value={projectType}
              disabled={!!projectId}
              onChange={(e) => setProjectType(e.target.value)}
            >
              <option value="">Selecciona una opción</option>
              <option value="web">Aplicación web</option>
              <option value="mobile">Aplicación móvil</option>
              <option value="interno">Sistema interno</option>
              <option value="otro">Otro</option>
            </Select>
          </div>
          {teams.length > 0 && (
            <div className="flex flex-col gap-2">
              <Label htmlFor="project-team">Equipo (opcional)</Label>
              <Select
                id="project-team"
                value={teamId}
                disabled={!!projectId}
                onChange={(e) => setTeamId(e.target.value)}
              >
                <option value="">Sin equipo</option>
                {teams.map((team) => (
                  <option key={team.id} value={team.id}>
                    {team.name}
                  </option>
                ))}
              </Select>
            </div>
          )}
        </div>

        <div className="mt-5 flex flex-col gap-2">
          <Label htmlFor={descriptionId}>Descripción breve</Label>
          <Textarea
            id={descriptionId}
            placeholder="Cuéntanos de qué se trata, cuál es el objetivo y cualquier contexto relevante..."
            maxLength={DESCRIPTION_MAX}
            value={description}
            disabled={!!projectId}
            onChange={(event) => setDescription(event.target.value)}
          />
          <span className="self-end text-xs text-muted-foreground">
            {description.length}/{DESCRIPTION_MAX}
          </span>
        </div>
      </Card>

      <Card className="p-6 sm:p-8">
        <div className="flex items-center gap-3">
          <StepBadge number={2} />
          <h2 className="font-display text-xl text-foreground">
            Agrega tus fuentes de información
          </h2>
        </div>
        <p className="mt-1.5 text-sm text-muted-foreground">
          Graba audio en vivo, sube archivos o retoma fuentes de sesiones anteriores.
          Cuanta más información, mejores resultados.
        </p>

        <div className="mt-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {sourceTypes.map((source) => {
            const selected = selectedCategory === source.id;
            return (
              <button
                key={source.id}
                type="button"
                onClick={() => setSelectedCategory(source.id)}
                className={cn(
                  "flex flex-col items-start gap-3 rounded-lg border p-4 text-left transition-colors",
                  selected
                    ? "border-primary border-dashed bg-secondary/40"
                    : "border-border hover:border-primary/40"
                )}
              >
                <span
                  className={cn(
                    "flex size-9 items-center justify-center rounded-md",
                    source.bg
                  )}
                >
                  <source.icon className={cn("size-4", source.fg)} />
                </span>
                <span>
                  <span className="block text-sm font-medium text-foreground">
                    {source.label}
                  </span>
                  <span className="mt-0.5 block text-xs text-muted-foreground">
                    {source.description}
                  </span>
                </span>
                <span className="text-[11px] text-muted-foreground/80">
                  {source.formats}
                </span>
              </button>
            );
          })}
        </div>

        <div className="mt-5 rounded-lg border border-border p-4">
          {selectedCategory === "audio" && (
            <div className="flex flex-col gap-4">
              <AudioRecorder
                onRecordingReady={(file) => addPendingFiles([file], "audio")}
              />
              <div className="flex items-center gap-2 text-xs text-muted-foreground">
                <span className="h-px flex-1 bg-border" />
                o sube un archivo de audio
                <span className="h-px flex-1 bg-border" />
              </div>
              <input
                type="file"
                accept="audio/*"
                multiple
                onChange={(e) => e.target.files && addPendingFiles(e.target.files, "audio")}
                className="text-sm text-muted-foreground file:mr-3 file:rounded-full file:border-0 file:bg-secondary file:px-3.5 file:py-1.5 file:text-sm file:font-medium file:text-foreground"
              />
            </div>
          )}

          {selectedCategory === "texto" && (
            <div className="flex flex-col gap-3">
              <Textarea
                placeholder="Escribe una idea, nota o aclaración..."
                value={noteText}
                onChange={(e) => setNoteText(e.target.value)}
                className="min-h-24"
              />
              <Button
                type="button"
                size="sm"
                variant="outline"
                className="self-end"
                disabled={!noteText.trim()}
                onClick={addNote}
              >
                Agregar nota
              </Button>
            </div>
          )}

          {(selectedCategory === "documentos" || selectedCategory === "imagenes") && (
            <label className="flex cursor-pointer flex-col items-center gap-3 rounded-md border border-dashed border-border px-6 py-8 text-center transition-colors hover:border-primary/40">
              <input
                type="file"
                accept={activeCategory.accept}
                multiple
                className="sr-only"
                onChange={(e) =>
                  e.target.files && addPendingFiles(e.target.files, selectedCategory)
                }
              />
              <UploadCloud className="size-6 text-muted-foreground" />
              <span className="text-sm text-foreground">
                Arrastra y suelta tus archivos aquí
              </span>
              <span className="text-xs text-muted-foreground">o haz clic para seleccionarlos</span>
            </label>
          )}
        </div>

        {pendingFiles.length > 0 && (
          <ul className="mt-5 flex flex-col gap-2">
            {pendingFiles.map((pending) => (
              <li
                key={pending.localId}
                className="flex items-center justify-between gap-3 rounded-md border border-border bg-background/60 px-3.5 py-2.5"
              >
                <span className="min-w-0 flex-1 truncate text-sm text-foreground">
                  {pending.file.name}
                </span>
                <span className="shrink-0 rounded-full bg-secondary px-2.5 py-1 text-[11px] font-medium text-muted-foreground">
                  Pendiente
                </span>
                <button
                  type="button"
                  onClick={() => removePending(pending.localId)}
                  disabled={isUploading}
                  aria-label={`Quitar ${pending.file.name}`}
                  className="shrink-0 text-muted-foreground hover:text-destructive disabled:opacity-50"
                >
                  <X className="size-4" />
                </button>
              </li>
            ))}
          </ul>
        )}

        {uploadedThisSession.length > 0 && (
          <ul className="mt-3 flex flex-col gap-2">
            {uploadedThisSession.map((source) => (
              <li
                key={source.id}
                className="flex items-center justify-between gap-3 rounded-md border border-border bg-background/60 px-3.5 py-2.5"
              >
                <span className="min-w-0 flex-1 truncate text-sm text-foreground">
                  {source.file_name}
                </span>
                <span className="shrink-0 rounded-full bg-accent-docs-bg px-2.5 py-1 text-[11px] font-medium text-accent-docs-fg">
                  Cargado
                </span>
              </li>
            ))}
          </ul>
        )}

        {historySourcesToShow.length > 0 && (
          <div className="mt-6">
            <SourceHistoryList
              sources={historySourcesToShow}
              selectedIds={selectedHistoryIds}
              onToggle={toggleHistorySelection}
            />
          </div>
        )}

        {error && (
          <Alert className="mt-5">{error}</Alert>
        )}
      </Card>

      <div className="flex flex-col items-end gap-2 pt-2">
        {hasPending ? (
          <Button size="lg" onClick={handleUploadAll} disabled={isUploading || isCreatingProject}>
            {isUploading || isCreatingProject ? (
              <Loader2 className="animate-spin" />
            ) : (
              <UploadCloud />
            )}
            {isUploading ? "Cargando..." : "Cargar archivos"}
          </Button>
        ) : (
          <Button
            size="lg"
            onClick={handleAnalyze}
            disabled={!readyForAnalysis || hasAgentConfig !== true || isAnalyzing}
            title={hasAgentConfig !== true ? "Configura un agente de IA para analizar" : undefined}
          >
            {isAnalyzing ? <Loader2 className="animate-spin" /> : <Sparkles />}
            {isAnalyzing ? "Analizando..." : "Analizar con IA"}
            {!isAnalyzing && <ArrowRight />}
          </Button>
        )}
        <p className="text-xs text-muted-foreground">
          {hasPending
            ? "Se cargarán a este proyecto; luego podrás agregar más o analizar con IA."
            : !readyForAnalysis
              ? "Graba, carga o selecciona del historial al menos una fuente para continuar."
              : hasAgentConfig !== true
                ? "Configura un agente de IA en Configuración para habilitar el análisis."
                : "La IA agrupará tus fuentes en épicas e historias de usuario para revisar y aprobar."}
        </p>
      </div>
    </div>
  );
}

export { NewProjectForm };
