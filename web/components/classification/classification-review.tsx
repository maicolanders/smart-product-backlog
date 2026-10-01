"use client";

import { useEffect, useState } from "react";
import {
  AlertCircle,
  Bot,
  Check,
  CheckCircle2,
  Loader2,
  Pencil,
  Sparkles,
  UserCircle2,
  X,
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Badge } from "@/components/ui/badge";
import { ApiError } from "@/lib/api/client";
import {
  classifyProject,
  getClassificationReview,
  getProjectMembers,
  updateStoryClassification,
  validateStage2,
  type ApiClassificationStory,
  type ApiProjectMember,
  type StoryType,
} from "@/lib/api/classification";

function memberLabel(member: ApiProjectMember) {
  return `${member.first_name} ${member.last_name}`;
}

function StoryCard({
  projectId,
  story,
  members,
  onChanged,
}: {
  projectId: string;
  story: ApiClassificationStory;
  members: ApiProjectMember[];
  onChanged: (story: ApiClassificationStory) => void;
}) {
  const [isEditing, setIsEditing] = useState(false);
  const [storyType, setStoryType] = useState<StoryType>(story.story_type ?? "Tradicional");
  const [justification, setJustification] = useState(story.justification ?? "");
  const [assigneeId, setAssigneeId] = useState(story.assignee_id ?? "");
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSave() {
    setError(null);
    setIsSaving(true);
    try {
      const updated = await updateStoryClassification(projectId, story.id, {
        story_type: storyType,
        justification: justification || null,
        assignee_id: assigneeId || null,
      });
      onChanged({ ...story, ...updated, epic_title: story.epic_title });
      setIsEditing(false);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "No pudimos guardar los cambios.");
    } finally {
      setIsSaving(false);
    }
  }

  const assignedMember = members.find((m) => m.user_id === story.assignee_id);

  if (isEditing) {
    return (
      <li className="rounded-md border border-primary/40 bg-secondary/30 p-3.5">
        <p className="text-sm text-foreground">
          Como <span className="font-medium">{story.role || "—"}</span>, quiero{" "}
          <span className="font-medium">{story.need || "—"}</span>, para{" "}
          <span className="font-medium">{story.benefit || "—"}</span>
        </p>
        <div className="mt-3 grid gap-2.5 sm:grid-cols-2">
          <div className="flex flex-col gap-1">
            <Label className="text-xs">Tipo</Label>
            <select
              value={storyType}
              onChange={(e) => setStoryType(e.target.value as StoryType)}
              className="h-10 rounded-sm border border-input bg-card px-3 text-sm text-foreground outline-none focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/20"
            >
              <option value="IA">IA</option>
              <option value="Tradicional">Tradicional</option>
            </select>
          </div>
          <div className="flex flex-col gap-1">
            <Label className="text-xs">Responsable</Label>
            <select
              value={assigneeId}
              onChange={(e) => setAssigneeId(e.target.value)}
              className="h-10 rounded-sm border border-input bg-card px-3 text-sm text-foreground outline-none focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/20"
            >
              <option value="">Sin asignar</option>
              {members.map((member) => (
                <option key={member.user_id} value={member.user_id}>
                  {memberLabel(member)}
                </option>
              ))}
            </select>
          </div>
        </div>
        <div className="mt-2.5 flex flex-col gap-1">
          <Label className="text-xs">Justificación</Label>
          <Textarea
            value={justification}
            onChange={(e) => setJustification(e.target.value)}
            className="min-h-16"
            placeholder="¿Por qué esta historia es IA o Tradicional?"
          />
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
    <li className="flex items-start justify-between gap-3 rounded-md border border-border bg-background/60 px-3.5 py-3">
      <div className="min-w-0 flex-1">
        <p className="text-sm text-foreground">
          Como <span className="font-medium">{story.role || "—"}</span>, quiero{" "}
          <span className="font-medium">{story.need || "—"}</span>, para{" "}
          <span className="font-medium">{story.benefit || "—"}</span>
        </p>
        <div className="mt-2 flex flex-wrap items-center gap-2">
          {story.story_type ? (
            <Badge variant={story.story_type === "IA" ? "default" : "outline"}>
              {story.story_type}
            </Badge>
          ) : (
            <Badge variant="outline">Sin clasificar</Badge>
          )}
          <span className="inline-flex items-center gap-1 text-xs text-muted-foreground">
            <UserCircle2 className="size-3.5" />
            {assignedMember ? memberLabel(assignedMember) : "Sin responsable"}
          </span>
        </div>
        {story.justification && (
          <p className="mt-1.5 text-xs text-muted-foreground">{story.justification}</p>
        )}
      </div>
      <button
        type="button"
        onClick={() => setIsEditing(true)}
        aria-label="Editar clasificación"
        className="shrink-0 rounded-full p-1.5 text-muted-foreground hover:bg-secondary hover:text-foreground"
      >
        <Pencil className="size-3.5" />
      </button>
    </li>
  );
}

function ClassificationReview({ projectId }: { projectId: string }) {
  const [stories, setStories] = useState<ApiClassificationStory[]>([]);
  const [members, setMembers] = useState<ApiProjectMember[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [isClassifying, setIsClassifying] = useState(false);
  const [classifyError, setClassifyError] = useState<string | null>(null);

  const [isValidating, setIsValidating] = useState(false);
  const [validateError, setValidateError] = useState<string | null>(null);
  const [approved, setApproved] = useState(false);
  const [showRejectNotes, setShowRejectNotes] = useState(false);
  const [rejectNotes, setRejectNotes] = useState("");

  useEffect(() => {
    Promise.all([getClassificationReview(projectId), getProjectMembers(projectId)])
      .then(([review, memberList]) => {
        setStories(review.stories);
        setMembers(memberList);
      })
      .catch((err) =>
        setLoadError(err instanceof ApiError ? err.message : "No pudimos cargar las historias.")
      )
      .finally(() => setIsLoading(false));
  }, [projectId]);

  async function handleClassify() {
    setClassifyError(null);
    setIsClassifying(true);
    try {
      const review = await classifyProject(projectId);
      setStories(review.stories);
    } catch (err) {
      setClassifyError(
        err instanceof ApiError ? err.message : "No pudimos clasificar las historias."
      );
    } finally {
      setIsClassifying(false);
    }
  }

  async function handleApprove() {
    setValidateError(null);
    setIsValidating(true);
    try {
      await validateStage2(projectId, "approved");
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
      await validateStage2(projectId, "rejected", rejectNotes || undefined);
      const review = await getClassificationReview(projectId);
      setStories(review.stories);
      setShowRejectNotes(false);
      setRejectNotes("");
    } catch (err) {
      setValidateError(
        err instanceof ApiError ? err.message : "No pudimos registrar el rechazo."
      );
    } finally {
      setIsValidating(false);
    }
  }

  const hasAnyClassified = stories.some((s) => s.story_type);
  const unclassifiedCount = stories.filter((s) => !s.story_type).length;
  const unassignedCount = stories.filter((s) => !s.assignee_id).length;
  const storiesByEpic = stories.reduce<Record<string, ApiClassificationStory[]>>(
    (acc, story) => {
      (acc[story.epic_title] ??= []).push(story);
      return acc;
    },
    {}
  );

  if (approved) {
    return (
      <div className="mx-auto flex max-w-2xl flex-col items-center gap-4 py-24 text-center">
        <span className="flex size-14 items-center justify-center rounded-full bg-accent-docs-bg">
          <CheckCircle2 className="size-6 text-accent-docs-fg" />
        </span>
        <h1 className="font-display text-2xl text-foreground">Etapa 2 aprobada</h1>
        <p className="max-w-md text-muted-foreground">
          Las historias quedaron clasificadas y con responsable asignado. Las siguientes
          etapas (estimación, priorización) estarán disponibles próximamente.
        </p>
        <Button asChild size="lg" className="mt-2">
          <a href="/proyectos">Volver a mis proyectos</a>
        </Button>
      </div>
    );
  }

  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-6 py-10">
      <div>
        <span className="text-[11px] font-semibold uppercase tracking-[0.18em] text-muted-foreground">
          Etapa 2 · Clasificación
        </span>
        <h1 className="mt-3 font-display text-3xl text-foreground sm:text-4xl">
          Clasifica las historias de usuario
        </h1>
        <p className="mt-3 max-w-xl text-muted-foreground">
          Marca cada historia como <strong>IA</strong> (requiere técnicas de inteligencia
          artificial) o <strong>Tradicional</strong>, y asigna un responsable antes de
          aprobar esta etapa.
        </p>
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
          Cargando historias...
        </div>
      ) : stories.length === 0 ? (
        <Card className="p-8 text-center text-sm text-muted-foreground">
          No hay historias para clasificar todavía. Completa y aprueba primero la etapa 1
          (Generación de HU).
        </Card>
      ) : !hasAnyClassified ? (
        <Card className="p-8 text-center">
          <span className="mx-auto flex size-12 items-center justify-center rounded-full bg-accent-audio-bg">
            <Bot className="size-5 text-accent-audio-fg" />
          </span>
          <p className="mt-4 text-sm text-muted-foreground">
            Todavía no se han clasificado las {stories.length} historia
            {stories.length === 1 ? "" : "s"} de este proyecto.
          </p>
          {classifyError && (
            <div className="mx-auto mt-4 flex max-w-md items-start gap-2 rounded-md bg-destructive/10 px-3.5 py-3 text-left text-sm text-destructive">
              <AlertCircle className="mt-0.5 size-4 shrink-0" />
              <span>{classifyError}</span>
            </div>
          )}
          <Button className="mt-5" onClick={handleClassify} disabled={isClassifying}>
            {isClassifying ? <Loader2 className="animate-spin" /> : <Sparkles />}
            {isClassifying ? "Clasificando..." : "Clasificar con IA"}
          </Button>
        </Card>
      ) : (
        <>
          {unclassifiedCount > 0 && (
            <Button
              variant="outline"
              onClick={handleClassify}
              disabled={isClassifying}
              className="self-start"
            >
              {isClassifying ? <Loader2 className="animate-spin" /> : <Sparkles />}
              Clasificar {unclassifiedCount} historia{unclassifiedCount === 1 ? "" : "s"}{" "}
              pendiente{unclassifiedCount === 1 ? "" : "s"}
            </Button>
          )}

          <div className="flex flex-col gap-4">
            {Object.entries(storiesByEpic).map(([epicTitle, epicStories]) => (
              <Card key={epicTitle} className="p-6">
                <h3 className="font-display text-lg text-foreground">{epicTitle}</h3>
                <ul className="mt-3 flex flex-col gap-2">
                  {epicStories.map((story) => (
                    <StoryCard
                      key={story.id}
                      projectId={projectId}
                      story={story}
                      members={members}
                      onChanged={(updated) =>
                        setStories((prev) =>
                          prev.map((s) => (s.id === updated.id ? updated : s))
                        )
                      }
                    />
                  ))}
                </ul>
              </Card>
            ))}
          </div>

          <Card className="p-6 sm:p-8">
            <h2 className="font-display text-lg text-foreground">
              ¿Las clasificaciones y responsables son correctos?
            </h2>
            <p className="mt-1 text-sm text-muted-foreground">
              {unclassifiedCount > 0 || unassignedCount > 0 ? (
                <>
                  Faltan {unclassifiedCount > 0 && `${unclassifiedCount} clasificación(es)`}
                  {unclassifiedCount > 0 && unassignedCount > 0 && " y "}
                  {unassignedCount > 0 && `${unassignedCount} responsable(s)`} antes de poder
                  aprobar.
                </>
              ) : (
                "Aprobar cierra esta etapa. Rechazar la devuelve a pendiente para seguir ajustando."
              )}
            </p>

            {showRejectNotes && (
              <div className="mt-4 flex flex-col gap-2">
                <Label htmlFor="reject-notes-stage2">¿Qué le falta o sobra? (opcional)</Label>
                <Textarea
                  id="reject-notes-stage2"
                  value={rejectNotes}
                  onChange={(e) => setRejectNotes(e.target.value)}
                  placeholder="Ej. la historia de reportes debería ser IA porque usa análisis predictivo..."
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
              <Button
                onClick={handleApprove}
                disabled={isValidating || unclassifiedCount > 0 || unassignedCount > 0}
              >
                {isValidating ? <Loader2 className="animate-spin" /> : <Check />}
                Aprobar etapa 2
              </Button>
            </div>
          </Card>
        </>
      )}
    </div>
  );
}

export { ClassificationReview };
