"use client";

import { useEffect, useId, useState, type ReactNode } from "react";
import Link from "next/link";
import {
  Bot,
  Check,
  CheckCircle2,
  Layers,
  Loader2,
  Pencil,
  Sparkles,
  UserRound,
  X,
} from "lucide-react";

import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { PageHeader } from "@/components/ui/page-header";
import { Select } from "@/components/ui/select";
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
  agentProviderLabels,
  listAgentConfigs,
  type ApiAgentConfig,
} from "@/lib/api/agent-configs";
import { getPipelineStatus, updateUserStory } from "@/lib/api/backlog";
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

const storyTypes: { value: StoryType; icon: typeof Bot; hint: string }[] = [
  { value: "IA", icon: Bot, hint: "La resuelve un agente de IA" },
  { value: "Tradicional", icon: UserRound, hint: "La resuelve un miembro del equipo" },
];

function memberLabel(member: ApiProjectMember) {
  return `${member.first_name} ${member.last_name}`;
}

function agentLabel(agent: ApiAgentConfig) {
  const provider = agentProviderLabels[agent.provider] ?? agent.provider;
  return agent.model_name ? `${provider} · ${agent.model_name}` : provider;
}

function plural(count: number, singular: string, pluralForm = `${singular}s`) {
  return `${count} ${count === 1 ? singular : pluralForm}`;
}

function StoryCard({
  projectId,
  story,
  members,
  agents,
  readOnly,
  onChanged,
}: {
  projectId: string;
  story: ApiClassificationStory;
  members: ApiProjectMember[];
  agents: ApiAgentConfig[];
  readOnly: boolean;
  onChanged: (story: ApiClassificationStory) => void;
}) {
  const [isEditing, setIsEditing] = useState(false);
  const [storyType, setStoryType] = useState<StoryType>(story.story_type ?? "Tradicional");
  const [justification, setJustification] = useState(story.justification ?? "");
  const [assigneeId, setAssigneeId] = useState(story.assignee_id ?? "");
  const [agentId, setAgentId] = useState(story.agent_config_id ?? "");
  const [criteria, setCriteria] = useState(story.acceptance_criteria);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Una HU IA queda por defecto a cargo del primer agente configurado.
  const selectedAgentId = agentId || agents[0]?.id || "";
  const assignedAgent = agents.find((a) => a.id === story.agent_config_id);
  // El agente ya asignado puede ser de otro miembro del proyecto.
  const hasForeignAgent = Boolean(story.agent_config_id) && !assignedAgent;

  async function handleSave() {
    setError(null);
    setIsSaving(true);
    try {
      const updated = await updateStoryClassification(projectId, story.id, {
        story_type: storyType,
        justification: justification || null,
        assignee_id: storyType === "Tradicional" ? assigneeId || null : null,
        agent_config_id: storyType === "IA" ? selectedAgentId || null : null,
      });
      // Los criterios pertenecen a la historia, no a su clasificación.
      const { acceptance_criteria } = await updateUserStory(projectId, story.id, {
        role: story.role,
        need: story.need,
        benefit: story.benefit,
        acceptance_criteria: cleanCriteria(criteria),
      });
      setCriteria(acceptance_criteria);
      onChanged({
        ...story,
        ...updated,
        acceptance_criteria,
        epic_title: story.epic_title,
      });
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
      <li className="bg-secondary/40 px-5 py-4">
        <StoryStatement story={story} />

        <div className="mt-3 grid gap-3 sm:grid-cols-2">
          <div className="flex flex-col gap-1">
            <Label className="text-xs">Tipo de historia</Label>
            <div
              role="radiogroup"
              aria-label="Tipo de historia"
              className="grid grid-cols-2 gap-1 rounded-sm border border-input bg-card p-1"
            >
              {storyTypes.map(({ value, icon: Icon, hint }) => {
                const selected = storyType === value;
                return (
                  <button
                    key={value}
                    type="button"
                    role="radio"
                    aria-checked={selected}
                    title={hint}
                    onClick={() => setStoryType(value)}
                    className={cn(
                      "flex h-8 cursor-pointer items-center justify-center gap-1.5 rounded-[6px] text-[13px] font-medium outline-none transition-colors focus-visible:ring-2 focus-visible:ring-ring",
                      selected
                        ? value === "IA"
                          ? "bg-accent-ia-bg text-accent-ia-fg"
                          : "bg-accent-trad-bg text-accent-trad-fg"
                        : "text-muted-foreground hover:bg-secondary"
                    )}
                  >
                    <Icon className="size-3.5" />
                    {value}
                  </button>
                );
              })}
            </div>
          </div>

          {storyType === "IA" ? (
            <div className="flex flex-col gap-1">
              <Label className="text-xs">Agente responsable</Label>
              <Select
                value={selectedAgentId}
                onChange={(e) => setAgentId(e.target.value)}
                className="text-sm"
              >
                {!selectedAgentId && <option value="">Sin agente</option>}
                {hasForeignAgent && (
                  <option value={story.agent_config_id ?? ""}>Agente asignado</option>
                )}
                {agents.map((agent) => (
                  <option key={agent.id} value={agent.id}>
                    {agentLabel(agent)}
                  </option>
                ))}
              </Select>
              {agents.length === 0 && !hasForeignAgent && (
                <p className="text-xs text-muted-foreground">
                  No tienes agentes activos.{" "}
                  <Link
                    href="/configuracion"
                    className="font-medium text-foreground underline underline-offset-2"
                  >
                    Configura uno
                  </Link>
                </p>
              )}
            </div>
          ) : (
            <div className="flex flex-col gap-1">
              <Label className="text-xs">Responsable</Label>
              <Select
                value={assigneeId}
                onChange={(e) => setAssigneeId(e.target.value)}
                className="text-sm"
              >
                <option value="">Sin asignar</option>
                {members.map((member) => (
                  <option key={member.user_id} value={member.user_id}>
                    {memberLabel(member)}
                  </option>
                ))}
              </Select>
            </div>
          )}
        </div>

        <div className="mt-3 flex flex-col gap-1">
          <Label className="text-xs">Justificación</Label>
          <Textarea
            value={justification}
            onChange={(e) => setJustification(e.target.value)}
            className="min-h-16 text-sm"
            placeholder={`¿Por qué esta historia se hará de manera ${
              storyType === "IA" ? "IA" : "tradicional"
            }?`}
          />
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

  const isIa = story.story_type === "IA";
  const responsible = isIa
    ? assignedAgent
      ? agentLabel(assignedAgent)
      : story.agent_config_id
        ? "Agente de IA"
        : null
    : assignedMember
      ? memberLabel(assignedMember)
      : null;

  return (
    <li className="flex items-start justify-between gap-3 px-5 py-3.5 transition-colors hover:bg-secondary/25">
      <div className="min-w-0 flex-1">
        <div className="mb-1.5 flex flex-wrap items-center gap-1.5">
          {story.story_type ? (
            <Badge variant={isIa ? "ia" : "tradicional"}>
              {isIa ? <Bot /> : <UserRound />}
              {story.story_type}
            </Badge>
          ) : (
            <Badge variant="warning">Sin clasificar</Badge>
          )}
          {story.story_type &&
            (responsible ? (
              <Badge variant="outline" className="font-normal text-muted-foreground">
                {responsible}
              </Badge>
            ) : (
              <Badge variant="warning">{isIa ? "Sin agente" : "Sin responsable"}</Badge>
            ))}
        </div>
        <StoryStatement story={story} />
        {story.justification && (
          <p className="mt-2 border-l-2 border-border-strong pl-3 text-[13px] italic text-muted-foreground">
            {story.justification}
          </p>
        )}
        <AcceptanceCriteriaList criteria={story.acceptance_criteria} />
      </div>
      {!readOnly && (
        <Button
          variant="ghost"
          size="icon-sm"
          onClick={() => setIsEditing(true)}
          aria-label="Editar clasificación"
          className="shrink-0 text-muted-foreground hover:text-foreground"
        >
          <Pencil />
        </Button>
      )}
    </li>
  );
}

function EpicGroup({
  title,
  storyCount,
  children,
}: {
  title: string;
  storyCount: number;
  children: ReactNode;
}) {
  const [isOpen, setIsOpen] = useState(true);
  const storiesId = useId();

  return (
    <Card className="overflow-hidden">
      <div
        className={cn(
          "flex items-center gap-2 bg-secondary/35 py-3.5 pl-3 pr-5",
          isOpen && "border-b border-border"
        )}
      >
        <CollapseToggle
          isOpen={isOpen}
          onToggle={() => setIsOpen((open) => !open)}
          controls={storiesId}
        />
        <span className="flex size-9 shrink-0 items-center justify-center rounded-md bg-accent-text-bg">
          <Layers className="size-4 text-accent-text-fg" />
        </span>
        <h3 className="min-w-0 flex-1 font-display text-lg leading-snug text-foreground">
          {title}
        </h3>
        <Badge>{plural(storyCount, "historia")}</Badge>
      </div>
      {/* Se oculta en vez de desmontar para no perder una edición en curso. */}
      <ul id={storiesId} hidden={!isOpen} className="divide-y divide-border/70">
        {children}
      </ul>
    </Card>
  );
}

function ClassificationReview({ projectId }: { projectId: string }) {
  const [stories, setStories] = useState<ApiClassificationStory[]>([]);
  const [members, setMembers] = useState<ApiProjectMember[]>([]);
  const [agents, setAgents] = useState<ApiAgentConfig[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [isClassifying, setIsClassifying] = useState(false);
  const [classifyError, setClassifyError] = useState<string | null>(null);

  const [isValidating, setIsValidating] = useState(false);
  const [validateError, setValidateError] = useState<string | null>(null);
  const [approved, setApproved] = useState(false);

  useEffect(() => {
    Promise.all([
      getClassificationReview(projectId),
      getProjectMembers(projectId),
      getPipelineStatus(projectId),
      // Sin agentes la pantalla sigue siendo usable para HU tradicionales.
      listAgentConfigs().catch(() => []),
    ])
      .then(([review, memberList, pipeline, agentList]) => {
        setStories(review.stories);
        setMembers(memberList);
        setAgents(agentList.filter((agent) => agent.is_active));
        setApproved(
          pipeline.stages.some((s) => s.stage_number === 2 && s.status === "completed")
        );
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

  async function handleReject(notes: string) {
    setValidateError(null);
    setIsValidating(true);
    try {
      await validateStage2(projectId, "rejected", notes || undefined);
      const review = await getClassificationReview(projectId);
      setStories(review.stories);
      return true;
    } catch (err) {
      setValidateError(
        err instanceof ApiError ? err.message : "No pudimos registrar el rechazo."
      );
      return false;
    } finally {
      setIsValidating(false);
    }
  }

  const hasAnyClassified = stories.some((s) => s.story_type);
  const iaCount = stories.filter((s) => s.story_type === "IA").length;
  const traditionalCount = stories.filter((s) => s.story_type === "Tradicional").length;
  const unclassifiedCount = stories.filter((s) => !s.story_type).length;
  const unassignedCount = stories.filter(
    (s) => s.story_type && !(s.story_type === "IA" ? s.agent_config_id : s.assignee_id)
  ).length;
  const pendingCount = unclassifiedCount + unassignedCount;
  const storiesByEpic = stories.reduce<Record<string, ApiClassificationStory[]>>(
    (acc, story) => {
      (acc[story.epic_title] ??= []).push(story);
      return acc;
    },
    {}
  );

  return (
    <div className="mx-auto flex max-w-4xl flex-col gap-5 py-6">
      <PageHeader
        eyebrow="Etapa 2 · Clasificación"
        title="Clasifica las historias de usuario"
        description={
          <>
            Marca cada historia como <strong>IA</strong> o <strong>Tradicional</strong>,
            justifica la decisión y asigna un responsable: un agente para las HU de IA o un
            miembro del proyecto para las tradicionales.
          </>
        }
        actions={
          hasAnyClassified &&
          unclassifiedCount > 0 &&
          !approved && (
            <Button variant="outline" onClick={handleClassify} disabled={isClassifying}>
              {isClassifying ? <Loader2 className="animate-spin" /> : <Sparkles />}
              Clasificar {plural(unclassifiedCount, "pendiente")}
            </Button>
          )
        }
      >
        {hasAnyClassified && (
          <>
            <Badge variant="ia">
              <Bot />
              {iaCount} IA
            </Badge>
            <Badge variant="tradicional">
              <UserRound />
              {plural(traditionalCount, "Tradicional", "Tradicionales")}
            </Badge>
            {unclassifiedCount > 0 && (
              <Badge variant="warning">{unclassifiedCount} sin clasificar</Badge>
            )}
            {unassignedCount > 0 && (
              <Badge variant="warning">{unassignedCount} sin responsable</Badge>
            )}
          </>
        )}
      </PageHeader>

      {loadError && <Alert>{loadError}</Alert>}
      {hasAnyClassified && classifyError && <Alert>{classifyError}</Alert>}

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
        <Card className="flex flex-col items-center px-6 py-10 text-center">
          <span className="flex size-12 items-center justify-center rounded-full bg-accent-ia-bg">
            <Sparkles className="size-5 text-accent-ia-fg" />
          </span>
          <h2 className="mt-4 font-display text-xl text-foreground">
            {plural(stories.length, "historia")} por clasificar
          </h2>
          <p className="mt-1 max-w-md text-sm text-muted-foreground">
            El agente propondrá el tipo de cada historia y su justificación. Después podrás
            corregir cada una y asignar responsables.
          </p>
          {classifyError && <Alert className="mt-4 max-w-md text-left">{classifyError}</Alert>}
          <Button className="mt-5" size="lg" onClick={handleClassify} disabled={isClassifying}>
            {isClassifying ? <Loader2 className="animate-spin" /> : <Sparkles />}
            {isClassifying ? "Clasificando..." : "Clasificar con IA"}
          </Button>
        </Card>
      ) : (
        <>
          <div className="flex flex-col gap-4">
            {Object.entries(storiesByEpic).map(([epicTitle, epicStories]) => (
              <EpicGroup key={epicTitle} title={epicTitle} storyCount={epicStories.length}>
                {epicStories.map((story) => (
                  <StoryCard
                    key={story.id}
                    projectId={projectId}
                    story={story}
                    members={members}
                    agents={agents}
                    readOnly={approved}
                    onChanged={(updated) =>
                      setStories((prev) =>
                        prev.map((s) => (s.id === updated.id ? updated : s))
                      )
                    }
                  />
                ))}
              </EpicGroup>
            ))}
          </div>

          {approved ? (
            <Card className="flex flex-col items-start gap-3 border-success-fg/20 bg-success-bg/50 p-5 sm:flex-row sm:items-center">
              <span className="flex size-10 shrink-0 items-center justify-center rounded-full bg-success-bg">
                <CheckCircle2 className="size-5 text-success-fg" />
              </span>
              <div className="flex-1">
                <h2 className="text-sm font-semibold text-foreground">Etapa 2 aprobada</h2>
                <p className="mt-0.5 text-[13px] text-muted-foreground">
                  Las historias quedaron clasificadas y con responsable asignado. Las
                  siguientes etapas (estimación, priorización) estarán disponibles
                  próximamente.
                </p>
              </div>
              <Button asChild variant="outline">
                <Link href="/proyectos">Volver a mis proyectos</Link>
              </Button>
            </Card>
          ) : (
            <HitlValidationBar
              title="Validación HITL 2 · ¿Clasificaciones y responsables correctos?"
              description={
                pendingCount > 0 ? (
                  <>
                    Antes de aprobar falta{pendingCount === 1 ? "" : "n"}{" "}
                    {[
                      unclassifiedCount > 0 && plural(unclassifiedCount, "clasificación", "clasificaciones"),
                      unassignedCount > 0 && plural(unassignedCount, "responsable"),
                    ]
                      .filter(Boolean)
                      .join(" y ")}
                    .
                  </>
                ) : (
                  "Aprobar cierra esta etapa. Rechazar la devuelve a pendiente para seguir ajustando."
                )
              }
              approveLabel="Aprobar etapa 2"
              approveDisabled={pendingCount > 0}
              rejectPlaceholder="Ej. la historia de reportes debería ser IA porque usa análisis predictivo..."
              error={validateError}
              isValidating={isValidating}
              onApprove={handleApprove}
              onReject={handleReject}
            />
          )}
        </>
      )}
    </div>
  );
}

export { ClassificationReview };
