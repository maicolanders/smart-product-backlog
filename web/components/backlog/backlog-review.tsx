"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  ArrowRight,
  Check,
  CheckCircle2,
  Layers,
  Loader2,
  Pencil,
  Trash2,
  X,
} from "lucide-react";

import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { PageHeader } from "@/components/ui/page-header";
import { Textarea } from "@/components/ui/textarea";
import {
  AcceptanceCriteriaEditor,
  AcceptanceCriteriaList,
  cleanCriteria,
} from "@/components/backlog/acceptance-criteria";
import { CollapseToggle } from "@/components/backlog/collapse-toggle";
import { StoryStatement } from "@/components/backlog/story-statement";
import { HitlValidationBar } from "@/components/pipeline/hitl-validation-bar";
import { cn } from "@/lib/utils";
import { ApiError } from "@/lib/api/client";
import {
  deleteEpic,
  deleteUserStory,
  getPipelineStatus,
  getProjectBacklog,
  updateEpic,
  updateUserStory,
  validateStage1,
  type ApiEpic,
  type ApiUserStory,
} from "@/lib/api/backlog";

const dangerIconClass = "text-muted-foreground hover:bg-danger-bg hover:text-danger-fg";

function StoryRow({
  projectId,
  story,
  readOnly,
  onChanged,
  onDeleted,
}: {
  projectId: string;
  story: ApiUserStory;
  readOnly: boolean;
  onChanged: (story: ApiUserStory) => void;
  onDeleted: (storyId: string) => void;
}) {
  const [isEditing, setIsEditing] = useState(false);
  const [role, setRole] = useState(story.role ?? "");
  const [need, setNeed] = useState(story.need ?? "");
  const [benefit, setBenefit] = useState(story.benefit ?? "");
  const [criteria, setCriteria] = useState(story.acceptance_criteria);
  const [isSaving, setIsSaving] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSave() {
    setError(null);
    setIsSaving(true);
    try {
      const updated = await updateUserStory(projectId, story.id, {
        role,
        need,
        benefit,
        acceptance_criteria: cleanCriteria(criteria),
      });
      setCriteria(updated.acceptance_criteria);
      onChanged(updated);
      setIsEditing(false);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "No pudimos guardar los cambios.");
    } finally {
      setIsSaving(false);
    }
  }

  async function handleDelete() {
    setIsDeleting(true);
    try {
      await deleteUserStory(projectId, story.id);
      onDeleted(story.id);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "No pudimos eliminar la historia.");
      setIsDeleting(false);
    }
  }

  if (isEditing) {
    return (
      <li className="bg-secondary/40 px-5 py-4">
        <div className="grid gap-3 sm:grid-cols-2">
          <div className="flex flex-col gap-1 sm:col-span-2">
            <Label className="text-xs">Como (rol)</Label>
            <Input value={role} onChange={(e) => setRole(e.target.value)} />
          </div>
          <div className="flex flex-col gap-1">
            <Label className="text-xs">Quiero (necesidad)</Label>
            <Textarea
              value={need}
              onChange={(e) => setNeed(e.target.value)}
              className="min-h-20 text-sm"
            />
          </div>
          <div className="flex flex-col gap-1">
            <Label className="text-xs">Para (beneficio)</Label>
            <Textarea
              value={benefit}
              onChange={(e) => setBenefit(e.target.value)}
              className="min-h-20 text-sm"
            />
          </div>
        </div>
        <div className="mt-3">
          <AcceptanceCriteriaEditor value={criteria} onChange={setCriteria} />
        </div>
        {error && <Alert className="mt-3">{error}</Alert>}
        <div className="mt-3 flex justify-end gap-2">
          <Button variant="ghost" size="sm" onClick={() => setIsEditing(false)}>
            <X /> Cancelar
          </Button>
          <Button size="sm" onClick={handleSave} disabled={isSaving}>
            {isSaving ? <Loader2 className="animate-spin" /> : <Check />}
            Guardar
          </Button>
        </div>
      </li>
    );
  }

  return (
    <li className="group flex items-start justify-between gap-3 px-5 py-3.5 transition-colors hover:bg-secondary/25">
      <div className="min-w-0 flex-1">
        <StoryStatement story={story} />
        <AcceptanceCriteriaList criteria={story.acceptance_criteria} />
        {error && <p className="mt-2 text-xs text-destructive">{error}</p>}
      </div>
      <div className={readOnly ? "hidden" : "flex shrink-0 items-center gap-0.5"}>
        <Button
          variant="ghost"
          size="icon-sm"
          onClick={() => setIsEditing(true)}
          aria-label="Editar historia"
          className="text-muted-foreground hover:text-foreground"
        >
          <Pencil />
        </Button>
        <Button
          variant="ghost"
          size="icon-sm"
          onClick={handleDelete}
          disabled={isDeleting}
          aria-label="Eliminar historia"
          className={dangerIconClass}
        >
          {isDeleting ? <Loader2 className="animate-spin" /> : <Trash2 />}
        </Button>
      </div>
    </li>
  );
}

function EpicCard({
  projectId,
  epic,
  readOnly,
  onDeleted,
}: {
  projectId: string;
  epic: ApiEpic;
  readOnly: boolean;
  onDeleted: (epicId: string) => void;
}) {
  const [title, setTitle] = useState(epic.title);
  const [description, setDescription] = useState(epic.description ?? "");
  const [stories, setStories] = useState(epic.stories);
  const [isEditingHeader, setIsEditingHeader] = useState(false);
  const [isOpen, setIsOpen] = useState(true);
  const storiesId = `epic-stories-${epic.id}`;
  const [isSaving, setIsSaving] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSaveHeader() {
    setError(null);
    setIsSaving(true);
    try {
      const updated = await updateEpic(projectId, epic.id, {
        title,
        description: description || null,
      });
      setTitle(updated.title);
      setDescription(updated.description ?? "");
      setIsEditingHeader(false);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "No pudimos guardar los cambios.");
    } finally {
      setIsSaving(false);
    }
  }

  async function handleDeleteEpic() {
    setIsDeleting(true);
    try {
      await deleteEpic(projectId, epic.id);
      onDeleted(epic.id);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "No pudimos eliminar la épica.");
      setIsDeleting(false);
    }
  }

  return (
    <Card className="overflow-hidden">
      <div
        className={cn(
          "flex items-start justify-between gap-4 bg-secondary/35 py-4 pl-3 pr-5",
          isOpen && "border-b border-border"
        )}
      >
        {isEditingHeader ? (
          <div className="flex flex-1 flex-col gap-2">
            <Input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              aria-label="Título de la épica"
            />
            <Textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="min-h-16 text-sm"
              placeholder="Descripción (opcional)"
            />
            <div className="flex justify-end gap-2">
              <Button variant="ghost" size="sm" onClick={() => setIsEditingHeader(false)}>
                <X /> Cancelar
              </Button>
              <Button size="sm" onClick={handleSaveHeader} disabled={isSaving}>
                {isSaving ? <Loader2 className="animate-spin" /> : <Check />}
                Guardar
              </Button>
            </div>
          </div>
        ) : (
          <>
            <div className="flex min-w-0 items-start gap-2">
              <CollapseToggle
                isOpen={isOpen}
                onToggle={() => setIsOpen((open) => !open)}
                controls={storiesId}
              />
              <span className="mt-0.5 flex size-9 shrink-0 items-center justify-center rounded-md bg-accent-text-bg">
                <Layers className="size-4 text-accent-text-fg" />
              </span>
              <div className="min-w-0">
                <div className="flex flex-wrap items-center gap-2">
                  <h3 className="font-display text-lg leading-snug text-foreground">{title}</h3>
                  <Badge>
                    {stories.length} historia{stories.length === 1 ? "" : "s"}
                  </Badge>
                </div>
                {description && (
                  <p className="mt-0.5 text-sm text-muted-foreground">{description}</p>
                )}
              </div>
            </div>
            <div className={readOnly ? "hidden" : "flex shrink-0 items-center gap-0.5"}>
              <Button
                variant="ghost"
                size="icon-sm"
                onClick={() => setIsEditingHeader(true)}
                aria-label="Editar épica"
                className="text-muted-foreground hover:text-foreground"
              >
                <Pencil />
              </Button>
              <Button
                variant="ghost"
                size="icon-sm"
                onClick={handleDeleteEpic}
                disabled={isDeleting}
                aria-label="Eliminar épica"
                className={dangerIconClass}
              >
                {isDeleting ? <Loader2 className="animate-spin" /> : <Trash2 />}
              </Button>
            </div>
          </>
        )}
      </div>

      {error && <Alert className="mx-5 mt-3">{error}</Alert>}

      {/* Se oculta en vez de desmontar para no perder una edición en curso. */}
      {stories.length > 0 ? (
        <ul id={storiesId} hidden={!isOpen} className="divide-y divide-border/70">
          {stories.map((story) => (
            <StoryRow
              key={story.id}
              projectId={projectId}
              story={story}
              readOnly={readOnly}
              onChanged={(updated) =>
                setStories((prev) => prev.map((s) => (s.id === updated.id ? updated : s)))
              }
              onDeleted={(storyId) =>
                setStories((prev) => prev.filter((s) => s.id !== storyId))
              }
            />
          ))}
        </ul>
      ) : (
        <p id={storiesId} hidden={!isOpen} className="px-5 py-4 text-sm text-muted-foreground">
          Esta épica ya no tiene historias.
        </p>
      )}
    </Card>
  );
}

function BacklogReview({ projectId }: { projectId: string }) {
  const router = useRouter();
  const [epics, setEpics] = useState<ApiEpic[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [isValidating, setIsValidating] = useState(false);
  const [validateError, setValidateError] = useState<string | null>(null);
  const [approved, setApproved] = useState(false);

  useEffect(() => {
    Promise.all([getProjectBacklog(projectId), getPipelineStatus(projectId)])
      .then(([data, pipeline]) => {
        setEpics(data.epics);
        // Una etapa ya aprobada se muestra en solo lectura.
        setApproved(
          pipeline.stages.some((s) => s.stage_number === 1 && s.status === "completed")
        );
      })
      .catch((err) =>
        setLoadError(err instanceof ApiError ? err.message : "No pudimos cargar el backlog.")
      )
      .finally(() => setIsLoading(false));
  }, [projectId]);

  const totalStories = epics.reduce((sum, epic) => sum + epic.stories.length, 0);

  async function handleApprove() {
    setValidateError(null);
    setIsValidating(true);
    try {
      await validateStage1(projectId, "approved");
      setApproved(true);
      // Refresca el layout para desbloquear la etapa 2 en la navegación.
      router.refresh();
    } catch (err) {
      setValidateError(
        err instanceof ApiError ? err.message : "No pudimos registrar la aprobación."
      );
    } finally {
      setIsValidating(false);
    }
  }

  async function handleReject(notes: string) {
    setValidateError(null);
    setIsValidating(true);
    try {
      await validateStage1(projectId, "rejected", notes || undefined);
      router.push(`/nuevo-proyecto?proyecto=${projectId}`);
      return true;
    } catch (err) {
      setValidateError(
        err instanceof ApiError ? err.message : "No pudimos registrar el rechazo."
      );
      setIsValidating(false);
      return false;
    }
  }

  return (
    <div className="mx-auto flex max-w-4xl flex-col gap-5 py-6">
      <PageHeader
        eyebrow="Etapa 1 · Generación de HU"
        title="Revisa el borrador generado"
        description="La IA agrupó el material de tus fuentes en épicas e historias de usuario. Edita o elimina lo que no aplique antes de aprobar esta etapa."
      >
        {!isLoading && !loadError && (
          <>
            <Badge variant="info">
              {epics.length} épica{epics.length === 1 ? "" : "s"}
            </Badge>
            <Badge>
              {totalStories} historia{totalStories === 1 ? "" : "s"}
            </Badge>
          </>
        )}
      </PageHeader>

      {loadError && <Alert>{loadError}</Alert>}

      {isLoading ? (
        <div className="flex items-center gap-2 py-10 text-sm text-muted-foreground">
          <Loader2 className="size-4 animate-spin" />
          Cargando borrador...
        </div>
      ) : epics.length === 0 ? (
        <Card className="p-8 text-center text-sm text-muted-foreground">
          No hay épicas generadas todavía para este proyecto.
        </Card>
      ) : (
        <div className="flex flex-col gap-4">
          {epics.map((epic) => (
            <EpicCard
              key={epic.id}
              projectId={projectId}
              epic={epic}
              readOnly={approved}
              onDeleted={(epicId) =>
                setEpics((prev) => prev.filter((e) => e.id !== epicId))
              }
            />
          ))}
        </div>
      )}

      {!isLoading && approved && (
        <Card className="flex flex-col items-start gap-3 border-success-fg/20 bg-success-bg/50 p-5 sm:flex-row sm:items-center">
          <span className="flex size-10 shrink-0 items-center justify-center rounded-full bg-success-bg">
            <CheckCircle2 className="size-5 text-success-fg" />
          </span>
          <div className="flex-1">
            <h2 className="text-sm font-semibold text-foreground">Etapa 1 aprobada</h2>
            <p className="mt-0.5 text-[13px] text-muted-foreground">
              El borrador de épicas e historias quedó validado. Continúa clasificando cada
              historia como IA o Tradicional.
            </p>
          </div>
          <Button asChild>
            <Link href={`/proyectos/${projectId}/clasificacion`}>
              Continuar a Clasificación
              <ArrowRight />
            </Link>
          </Button>
        </Card>
      )}

      {!isLoading && !approved && epics.length > 0 && (
        <HitlValidationBar
          title="Validación HITL 1 · ¿El borrador refleja bien el material cargado?"
          description="Aprobar cierra esta etapa. Rechazar la devuelve a pendiente para volver a analizar."
          approveLabel="Aprobar etapa 1"
          rejectPlaceholder="Ej. faltan historias sobre facturación, la épica de reportes está incompleta..."
          error={validateError}
          isValidating={isValidating}
          onApprove={handleApprove}
          onReject={handleReject}
        />
      )}
    </div>
  );
}

export { BacklogReview };
