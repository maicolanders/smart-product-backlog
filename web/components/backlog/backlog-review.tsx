"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import {
  AlertCircle,
  ArrowRight,
  Check,
  CheckCircle2,
  Loader2,
  Pencil,
  Trash2,
  X,
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Badge } from "@/components/ui/badge";
import { ApiError } from "@/lib/api/client";
import {
  deleteEpic,
  deleteUserStory,
  getProjectBacklog,
  updateEpic,
  updateUserStory,
  validateStage1,
  type ApiEpic,
  type ApiUserStory,
} from "@/lib/api/backlog";

function StoryRow({
  projectId,
  story,
  onChanged,
  onDeleted,
}: {
  projectId: string;
  story: ApiUserStory;
  onChanged: (story: ApiUserStory) => void;
  onDeleted: (storyId: string) => void;
}) {
  const [isEditing, setIsEditing] = useState(false);
  const [role, setRole] = useState(story.role ?? "");
  const [need, setNeed] = useState(story.need ?? "");
  const [benefit, setBenefit] = useState(story.benefit ?? "");
  const [isSaving, setIsSaving] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSave() {
    setError(null);
    setIsSaving(true);
    try {
      const updated = await updateUserStory(projectId, story.id, { role, need, benefit });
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
      <li className="rounded-md border border-primary/40 bg-secondary/30 p-3.5">
        <div className="grid gap-2.5 sm:grid-cols-3">
          <div className="flex flex-col gap-1">
            <Label className="text-xs">Rol</Label>
            <Input value={role} onChange={(e) => setRole(e.target.value)} />
          </div>
          <div className="flex flex-col gap-1">
            <Label className="text-xs">Necesidad</Label>
            <Input value={need} onChange={(e) => setNeed(e.target.value)} />
          </div>
          <div className="flex flex-col gap-1">
            <Label className="text-xs">Beneficio</Label>
            <Input value={benefit} onChange={(e) => setBenefit(e.target.value)} />
          </div>
        </div>
        {error && <p className="mt-2 text-xs text-destructive">{error}</p>}
        <div className="mt-2.5 flex justify-end gap-2">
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
    <li className="flex items-start justify-between gap-3 rounded-md border border-border bg-background/60 px-3.5 py-2.5">
      <p className="min-w-0 flex-1 text-sm text-foreground">
        Como <span className="font-medium">{story.role || "—"}</span>, quiero{" "}
        <span className="font-medium">{story.need || "—"}</span>, para{" "}
        <span className="font-medium">{story.benefit || "—"}</span>
      </p>
      <div className="flex shrink-0 items-center gap-1">
        <button
          type="button"
          onClick={() => setIsEditing(true)}
          aria-label="Editar historia"
          className="rounded-full p-1.5 text-muted-foreground hover:bg-secondary hover:text-foreground"
        >
          <Pencil className="size-3.5" />
        </button>
        <button
          type="button"
          onClick={handleDelete}
          disabled={isDeleting}
          aria-label="Eliminar historia"
          className="rounded-full p-1.5 text-muted-foreground hover:bg-destructive/10 hover:text-destructive disabled:opacity-50"
        >
          {isDeleting ? <Loader2 className="size-3.5 animate-spin" /> : <Trash2 className="size-3.5" />}
        </button>
      </div>
    </li>
  );
}

function EpicCard({
  projectId,
  epic,
  onDeleted,
}: {
  projectId: string;
  epic: ApiEpic;
  onDeleted: (epicId: string) => void;
}) {
  const [title, setTitle] = useState(epic.title);
  const [description, setDescription] = useState(epic.description ?? "");
  const [stories, setStories] = useState(epic.stories);
  const [isEditingHeader, setIsEditingHeader] = useState(false);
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
    <Card className="p-6">
      <div className="flex items-start justify-between gap-4">
        {isEditingHeader ? (
          <div className="flex-1 flex flex-col gap-2">
            <Input value={title} onChange={(e) => setTitle(e.target.value)} />
            <Textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="min-h-16"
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
            <div>
              <h3 className="font-display text-lg text-foreground">{title}</h3>
              {description && (
                <p className="mt-1 text-sm text-muted-foreground">{description}</p>
              )}
            </div>
            <div className="flex shrink-0 items-center gap-1">
              <button
                type="button"
                onClick={() => setIsEditingHeader(true)}
                aria-label="Editar épica"
                className="rounded-full p-1.5 text-muted-foreground hover:bg-secondary hover:text-foreground"
              >
                <Pencil className="size-4" />
              </button>
              <button
                type="button"
                onClick={handleDeleteEpic}
                disabled={isDeleting}
                aria-label="Eliminar épica"
                className="rounded-full p-1.5 text-muted-foreground hover:bg-destructive/10 hover:text-destructive disabled:opacity-50"
              >
                {isDeleting ? (
                  <Loader2 className="size-4 animate-spin" />
                ) : (
                  <Trash2 className="size-4" />
                )}
              </button>
            </div>
          </>
        )}
      </div>

      {error && <p className="mt-2 text-xs text-destructive">{error}</p>}

      {stories.length > 0 ? (
        <ul className="mt-4 flex flex-col gap-2">
          {stories.map((story) => (
            <StoryRow
              key={story.id}
              projectId={projectId}
              story={story}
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
        <p className="mt-4 text-sm text-muted-foreground">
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
  const [showRejectNotes, setShowRejectNotes] = useState(false);
  const [rejectNotes, setRejectNotes] = useState("");

  useEffect(() => {
    getProjectBacklog(projectId)
      .then((data) => setEpics(data.epics))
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
    } catch (err) {
      setValidateError(
        err instanceof ApiError ? err.message : "No pudimos registrar la aprobación."
      );
    } finally {
      setIsValidating(false);
    }
  }

  async function handleReject() {
    setValidateError(null);
    setIsValidating(true);
    try {
      await validateStage1(projectId, "rejected", rejectNotes || undefined);
      router.push(`/nuevo-proyecto?proyecto=${projectId}`);
    } catch (err) {
      setValidateError(
        err instanceof ApiError ? err.message : "No pudimos registrar el rechazo."
      );
      setIsValidating(false);
    }
  }

  if (approved) {
    return (
      <div className="mx-auto flex max-w-2xl flex-col items-center gap-4 py-24 text-center">
        <span className="flex size-14 items-center justify-center rounded-full bg-accent-docs-bg">
          <CheckCircle2 className="size-6 text-accent-docs-fg" />
        </span>
        <h1 className="font-display text-2xl text-foreground">
          Etapa 1 aprobada
        </h1>
        <p className="max-w-md text-muted-foreground">
          El borrador de épicas e historias de usuario quedó validado. Ahora puedes
          clasificar cada historia como IA o Tradicional en la etapa 2.
        </p>
        <div className="mt-2 flex flex-col items-center gap-2 sm:flex-row">
          <Button asChild size="lg">
            <a href={`/proyectos/${projectId}/clasificacion`}>
              Continuar a Clasificación
              <ArrowRight />
            </a>
          </Button>
          <Button asChild variant="outline" size="lg">
            <a href="/proyectos">Volver a mis proyectos</a>
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-6 py-10">
      <div>
        <span className="text-[11px] font-semibold uppercase tracking-[0.18em] text-muted-foreground">
          Etapa 1 · Generación de HU
        </span>
        <h1 className="mt-3 font-display text-3xl text-foreground sm:text-4xl">
          Revisa el borrador generado
        </h1>
        <p className="mt-3 max-w-xl text-muted-foreground">
          La IA agrupó el material de tus fuentes en épicas e historias de usuario.
          Edita o elimina lo que no aplique antes de aprobar esta etapa.
        </p>
        {!isLoading && !loadError && (
          <div className="mt-3 flex items-center gap-2">
            <Badge variant="outline">{epics.length} épicas</Badge>
            <Badge variant="outline">{totalStories} historias</Badge>
          </div>
        )}
      </div>

      {loadError && (
        <div className="flex items-start gap-2 rounded-md bg-destructive/10 px-3.5 py-3 text-sm text-destructive">
          <AlertCircle className="mt-0.5 size-4 shrink-0" />
          <span>{loadError}</span>
        </div>
      )}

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
              onDeleted={(epicId) =>
                setEpics((prev) => prev.filter((e) => e.id !== epicId))
              }
            />
          ))}
        </div>
      )}

      {!isLoading && epics.length > 0 && (
        <Card className="p-6 sm:p-8">
          <h2 className="font-display text-lg text-foreground">
            ¿El borrador refleja bien el material cargado?
          </h2>
          <p className="mt-1 text-sm text-muted-foreground">
            Aprobar cierra esta etapa. Rechazar la devuelve a pendiente para volver a
            analizar o seguir ajustando manualmente.
          </p>

          {showRejectNotes && (
            <div className="mt-4 flex flex-col gap-2">
              <Label htmlFor="reject-notes">¿Qué le falta o sobra? (opcional)</Label>
              <Textarea
                id="reject-notes"
                value={rejectNotes}
                onChange={(e) => setRejectNotes(e.target.value)}
                placeholder="Ej. faltan historias sobre facturación, la épica de reportes está incompleta..."
              />
            </div>
          )}

          {validateError && (
            <div className="mt-4 flex items-start gap-2 rounded-md bg-destructive/10 px-3.5 py-3 text-sm text-destructive">
              <AlertCircle className="mt-0.5 size-4 shrink-0" />
              <span>{validateError}</span>
            </div>
          )}

          <div className="mt-5 flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
            {showRejectNotes ? (
              <Button variant="outline" onClick={handleReject} disabled={isValidating}>
                {isValidating ? <Loader2 className="animate-spin" /> : <X />}
                Confirmar rechazo
              </Button>
            ) : (
              <Button
                variant="outline"
                onClick={() => setShowRejectNotes(true)}
                disabled={isValidating}
              >
                <X /> Rechazar
              </Button>
            )}
            <Button onClick={handleApprove} disabled={isValidating}>
              {isValidating ? <Loader2 className="animate-spin" /> : <Check />}
              Aprobar etapa 1
            </Button>
          </div>
        </Card>
      )}
    </div>
  );
}

export { BacklogReview };
