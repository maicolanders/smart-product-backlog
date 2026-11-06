"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowDown,
  ArrowUp,
  Bot,
  Check,
  CheckCircle2,
  FlaskConical,
  Hand,
  Loader2,
  Pencil,
  RefreshCw,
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
import { StoryStatement } from "@/components/backlog/story-statement";
import {
  FactorList,
  FactorPicker,
  PendingQuestions,
  QuestionAnswers,
} from "@/components/pipeline/factor-fields";
import { HitlValidationBar } from "@/components/pipeline/hitl-validation-bar";
import { PriorityBreakdownDialog } from "@/components/prioritization/priority-breakdown-dialog";
import { formatNumber } from "@/lib/factor-rubric";
import { moscowBadgeVariant } from "@/lib/moscow";
import { cn, plural } from "@/lib/utils";
import { ApiError } from "@/lib/api/client";
import { getPipelineStatus } from "@/lib/api/backlog";
import {
  getPrioritizationReview,
  moveStoryPriority,
  prioritizeProject,
  reprioritizeStory,
  setPrioritizationMethod,
  updateStoryPrioritization,
  validateStage4,
  type ApiPrioritizationReference,
  type ApiPrioritizationReview,
  type ApiPrioritizationStory,
  type MoscowCategory,
  type PrioritizationMethod,
} from "@/lib/api/prioritization";

function errorText(err: unknown, fallback: string) {
  return err instanceof ApiError ? err.message : fallback;
}

function MethodSelector({
  reference,
  method,
  disabled,
  isSaving,
  onChange,
}: {
  reference: ApiPrioritizationReference;
  method: PrioritizationMethod;
  disabled: boolean;
  isSaving: boolean;
  onChange: (method: PrioritizationMethod) => void;
}) {
  const current = reference.methods.find((m) => m.key === method);
  return (
    <Card className="p-4 sm:p-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-center gap-2">
          <h2 className="text-sm font-semibold text-foreground">Método de priorización</h2>
          {isSaving && <Loader2 className="size-3.5 animate-spin text-muted-foreground" />}
        </div>
        <div
          role="radiogroup"
          aria-label="Método de priorización"
          className="grid grid-cols-3 gap-1 rounded-sm border border-input bg-card p-1 sm:w-96"
        >
          {reference.methods.map((option) => {
            const selected = option.key === method;
            return (
              <button
                key={option.key}
                type="button"
                role="radio"
                aria-checked={selected}
                disabled={disabled}
                onClick={() => !selected && onChange(option.key)}
                className={cn(
                  "flex h-8 cursor-pointer items-center justify-center rounded-[6px] px-2 text-[13px] font-medium outline-none transition-colors focus-visible:ring-2 focus-visible:ring-ring disabled:cursor-not-allowed",
                  selected
                    ? "bg-primary text-primary-foreground"
                    : "text-muted-foreground hover:bg-secondary disabled:hover:bg-transparent"
                )}
              >
                {option.label}
              </button>
            );
          })}
        </div>
      </div>
      {current && (
        <div className="mt-3 text-[13px]">
          <p className="text-muted-foreground">{current.description}</p>
          <p className="mt-1 font-mono text-xs text-foreground">{current.formula}</p>
        </div>
      )}
      {!disabled && (
        <p className="mt-2 text-xs text-muted-foreground">
          Cambiar el método o los datos de una HU recalcula el orden y descarta los movimientos
          manuales.
        </p>
      )}
    </Card>
  );
}

function PriorityBadges({
  story,
  reference,
  method,
}: {
  story: ApiPrioritizationStory;
  reference: ApiPrioritizationReference;
  method: PrioritizationMethod;
}) {
  const prioritization = story.prioritization;
  const isIa = story.story_type === "IA";
  const methodLabel = reference.methods.find((m) => m.key === method)?.label ?? method;
  return (
    <div className="mb-1.5 flex flex-wrap items-center gap-1.5">
      <Badge variant={isIa ? "ia" : "tradicional"}>
        {isIa ? <Bot /> : <UserRound />}
        {story.story_type ?? "Tradicional"}
      </Badge>
      {story.needs_spike ? (
        <Badge variant="danger" title={`Spike: se prioriza como ${story.job_size} SP`}>
          <FlaskConical />
          Spike
        </Badge>
      ) : (
        story.story_points !== null && <Badge variant="info">{story.story_points} SP</Badge>
      )}
      {!prioritization ? (
        <Badge variant="warning">Sin priorizar</Badge>
      ) : (
        <>
          {prioritization.moscow && (
            <Badge variant={moscowBadgeVariant[prioritization.moscow]}>
              {prioritization.moscow}
            </Badge>
          )}
          {prioritization.score !== null ? (
            <Badge variant="outline" className="font-normal text-muted-foreground">
              {method === "MoSCoW" ? "Valor/SP" : methodLabel} {formatNumber(prioritization.score)}
            </Badge>
          ) : (
            <Badge variant="warning">Datos incompletos</Badge>
          )}
          {prioritization.adjusted_by_user && (
            <Badge>
              <Hand />
              Ajustada por el equipo
            </Badge>
          )}
        </>
      )}
      <Badge variant="outline" className="font-normal text-muted-foreground">
        {story.epic_title}
      </Badge>
    </div>
  );
}

function MoscowPicker({
  reference,
  value,
  onChange,
}: {
  reference: ApiPrioritizationReference;
  value: MoscowCategory | null;
  onChange: (value: MoscowCategory | null) => void;
}) {
  const selected = reference.moscow_categories.find((c) => c.key === value);
  return (
    <div className="flex flex-col gap-1">
      <Label className="text-xs">Categoría MoSCoW</Label>
      <div
        role="radiogroup"
        aria-label="Categoría MoSCoW"
        className="grid grid-cols-5 gap-1 rounded-sm border border-input bg-card p-1"
      >
        {[null, ...reference.moscow_categories].map((category) => {
          const isSelected = (category?.key ?? null) === value;
          return (
            <button
              key={category?.key ?? "none"}
              type="button"
              role="radio"
              aria-checked={isSelected}
              title={category?.description ?? "Sin categoría"}
              onClick={() => onChange(category?.key ?? null)}
              className={cn(
                "flex h-8 cursor-pointer items-center justify-center rounded-[6px] text-[13px] font-medium outline-none transition-colors focus-visible:ring-2 focus-visible:ring-ring",
                isSelected
                  ? "bg-primary text-primary-foreground"
                  : "text-muted-foreground hover:bg-secondary"
              )}
            >
              {category?.key ?? "?"}
            </button>
          );
        })}
      </div>
      {selected && <p className="text-xs font-medium text-foreground">{selected.description}</p>}
    </div>
  );
}

function StoryRow({
  projectId,
  story,
  index,
  total,
  reference,
  method,
  readOnly,
  isMoving,
  onMove,
  onReview,
}: {
  projectId: string;
  story: ApiPrioritizationStory;
  index: number;
  total: number;
  reference: ApiPrioritizationReference;
  method: PrioritizationMethod;
  readOnly: boolean;
  isMoving: boolean;
  onMove: (direction: "up" | "down") => void;
  onReview: (review: ApiPrioritizationReview) => void;
}) {
  const prioritization = story.prioritization;
  const [isEditing, setIsEditing] = useState(false);
  const [values, setValues] = useState<Record<string, number | null>>({});
  const [moscow, setMoscow] = useState<MoscowCategory | null>(null);
  const [answers, setAnswers] = useState<string[]>([]);
  const [busyAction, setBusyAction] = useState<"save" | "reprioritize" | null>(null);
  const [error, setError] = useState<string | null>(null);

  const questions = prioritization?.questions ?? [];
  const hasNewAnswers = answers.some((answer, i) => answer.trim() && !questions[i]?.answer);
  const canMove = !readOnly && prioritization?.priority != null;

  function startEditing() {
    if (!prioritization) return;
    setValues(Object.fromEntries(prioritization.factors.map((f) => [f.key, f.value])));
    setMoscow(prioritization.moscow);
    setAnswers(questions.map((q) => q.answer ?? ""));
    setError(null);
    setIsEditing(true);
  }

  async function run(action: "save" | "reprioritize") {
    setError(null);
    setBusyAction(action);
    try {
      const cleanAnswers = answers.map((answer) => answer.trim() || null);
      const review =
        action === "save"
          ? await updateStoryPrioritization(projectId, story.id, {
              factors: values,
              moscow,
              answers: cleanAnswers,
            })
          : await reprioritizeStory(projectId, story.id, cleanAnswers);
      setIsEditing(false);
      onReview(review);
    } catch (err) {
      setError(errorText(err, "No pudimos guardar los cambios."));
    } finally {
      setBusyAction(null);
    }
  }

  const position = (
    <div className="flex shrink-0 flex-col items-center gap-0.5">
      {canMove && (
        <Button
          variant="ghost"
          size="icon-sm"
          aria-label="Subir prioridad"
          disabled={index === 0 || isMoving}
          onClick={() => onMove("up")}
          className="text-muted-foreground hover:text-foreground"
        >
          <ArrowUp />
        </Button>
      )}
      <span
        className={cn(
          "flex size-8 items-center justify-center rounded-full text-sm font-semibold tabular-nums",
          prioritization?.score != null
            ? "bg-primary text-primary-foreground"
            : "bg-secondary text-muted-foreground"
        )}
      >
        {prioritization?.priority ?? "–"}
      </span>
      {canMove && (
        <Button
          variant="ghost"
          size="icon-sm"
          aria-label="Bajar prioridad"
          disabled={index === total - 1 || isMoving}
          onClick={() => onMove("down")}
          className="text-muted-foreground hover:text-foreground"
        >
          <ArrowDown />
        </Button>
      )}
    </div>
  );

  if (isEditing && prioritization) {
    return (
      <li className="flex gap-3 bg-secondary/40 px-4 py-4 sm:px-5">
        {position}
        <div className="min-w-0 flex-1">
          <PriorityBadges story={story} reference={reference} method={method} />
          <StoryStatement story={story} />

          <div className="mt-3 grid gap-3 sm:grid-cols-2">
            {prioritization.factors.map((factor) => (
              <FactorPicker
                key={factor.key}
                factor={factor}
                rubric={reference.value_rubric.find((r) => r.key === factor.key)}
                value={values[factor.key] ?? null}
                onChange={(value) => setValues((prev) => ({ ...prev, [factor.key]: value }))}
              />
            ))}
            <MoscowPicker reference={reference} value={moscow} onChange={setMoscow} />
          </div>

          <QuestionAnswers
            idPrefix={story.id}
            questions={questions}
            answers={answers}
            onChange={setAnswers}
          />

          {error && <Alert className="mt-3">{error}</Alert>}
          <div className="mt-3 flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
            <Button variant="ghost" size="sm" onClick={() => setIsEditing(false)}>
              <X /> Cancelar
            </Button>
            {questions.length > 0 && (
              <Button
                variant="outline"
                size="sm"
                onClick={() => run("reprioritize")}
                disabled={busyAction !== null || !hasNewAnswers}
                title="El agente vuelve a valorar esta HU usando tus respuestas"
              >
                {busyAction === "reprioritize" ? (
                  <Loader2 className="animate-spin" />
                ) : (
                  <RefreshCw />
                )}
                Re-priorizar con respuestas
              </Button>
            )}
            <Button size="sm" onClick={() => run("save")} disabled={busyAction !== null}>
              {busyAction === "save" ? <Loader2 className="animate-spin" /> : <Check />}
              Guardar ajustes
            </Button>
          </div>
        </div>
      </li>
    );
  }

  return (
    <li className="flex items-start gap-3 px-4 py-3.5 transition-colors hover:bg-secondary/25 sm:px-5">
      {position}
      <div className="min-w-0 flex-1">
        <PriorityBadges story={story} reference={reference} method={method} />
        <StoryStatement story={story} />
        {prioritization && (
          <>
            <FactorList factors={prioritization.factors} rubric={reference.value_rubric} />
            <PendingQuestions questions={questions} />
            <PriorityBreakdownDialog
              story={story}
              reference={reference}
              method={method}
              total={total}
            />
          </>
        )}
      </div>
      {!readOnly && prioritization && (
        <Button
          variant="ghost"
          size="icon-sm"
          onClick={startEditing}
          aria-label="Ajustar priorización"
          className="shrink-0 text-muted-foreground hover:text-foreground"
        >
          <Pencil />
        </Button>
      )}
    </li>
  );
}

function PrioritizationReview({ projectId }: { projectId: string }) {
  const [review, setReview] = useState<ApiPrioritizationReview | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [isPrioritizing, setIsPrioritizing] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);
  const [isChangingMethod, setIsChangingMethod] = useState(false);
  const [movingId, setMovingId] = useState<string | null>(null);

  const [isValidating, setIsValidating] = useState(false);
  const [validateError, setValidateError] = useState<string | null>(null);
  const [approved, setApproved] = useState(false);

  useEffect(() => {
    Promise.all([getPrioritizationReview(projectId), getPipelineStatus(projectId)])
      .then(([data, pipeline]) => {
        setReview(data);
        setApproved(pipeline.stages.some((s) => s.stage_number === 4 && s.status === "completed"));
      })
      .catch((err) => setLoadError(errorText(err, "No pudimos cargar las historias.")))
      .finally(() => setIsLoading(false));
  }, [projectId]);

  async function runAction(action: () => Promise<ApiPrioritizationReview>, fallback: string) {
    setActionError(null);
    try {
      setReview(await action());
    } catch (err) {
      setActionError(errorText(err, fallback));
    }
  }

  async function handlePrioritize() {
    setIsPrioritizing(true);
    await runAction(() => prioritizeProject(projectId), "No pudimos priorizar las historias.");
    setIsPrioritizing(false);
  }

  async function handleMethod(method: PrioritizationMethod) {
    setIsChangingMethod(true);
    await runAction(
      () => setPrioritizationMethod(projectId, method),
      "No pudimos cambiar el método."
    );
    setIsChangingMethod(false);
  }

  async function handleMove(storyId: string, direction: "up" | "down") {
    setMovingId(storyId);
    await runAction(
      () => moveStoryPriority(projectId, storyId, direction),
      "No pudimos mover la historia."
    );
    setMovingId(null);
  }

  async function handleApprove() {
    setValidateError(null);
    setIsValidating(true);
    try {
      await validateStage4(projectId, "approved");
      setApproved(true);
    } catch (err) {
      setValidateError(errorText(err, "No pudimos registrar la aprobación."));
    } finally {
      setIsValidating(false);
    }
  }

  async function handleReject(notes: string) {
    setValidateError(null);
    setIsValidating(true);
    try {
      await validateStage4(projectId, "rejected", notes || undefined);
      return true;
    } catch (err) {
      setValidateError(errorText(err, "No pudimos registrar el rechazo."));
      return false;
    } finally {
      setIsValidating(false);
    }
  }

  const stories = review?.stories ?? [];
  const hasAnyPrioritized = stories.some((s) => s.prioritization);
  const unprioritizedCount = stories.filter((s) => !s.prioritization).length;
  const incompleteCount = stories.filter((s) => s.prioritization?.score == null).length;

  return (
    <div className="mx-auto flex max-w-4xl flex-col gap-5 py-6">
      <PageHeader
        eyebrow="Etapa 4 · Priorización"
        title="Ordena el backlog por prioridad"
        description={
          <>
            El agente valora el <strong>valor de negocio</strong>, la <strong>urgencia</strong> y la{" "}
            <strong>reducción de riesgo</strong> de cada HU y propone su categoría MoSCoW. El
            sistema las ordena con el método elegido usando los Story Points de la etapa 3, y el
            equipo puede reordenarlas.
          </>
        }
        actions={
          hasAnyPrioritized &&
          unprioritizedCount > 0 &&
          !approved && (
            <Button variant="outline" onClick={handlePrioritize} disabled={isPrioritizing}>
              {isPrioritizing ? <Loader2 className="animate-spin" /> : <Sparkles />}
              Priorizar {plural(unprioritizedCount, "pendiente")}
            </Button>
          )
        }
      >
        {hasAnyPrioritized && incompleteCount > 0 && (
          <Badge variant="warning">{incompleteCount} con datos incompletos</Badge>
        )}
      </PageHeader>

      {loadError && <Alert>{loadError}</Alert>}
      {hasAnyPrioritized && actionError && <Alert>{actionError}</Alert>}

      {isLoading ? (
        <div className="flex items-center gap-2 py-10 text-sm text-muted-foreground">
          <Loader2 className="size-4 animate-spin" />
          Cargando historias...
        </div>
      ) : !review || stories.length === 0 ? (
        <Card className="p-8 text-center text-sm text-muted-foreground">
          No hay historias para priorizar todavía. Completa y aprueba primero la etapa 3
          (Estimación).
        </Card>
      ) : !hasAnyPrioritized ? (
        <Card className="flex flex-col items-center px-6 py-10 text-center">
          <span className="flex size-12 items-center justify-center rounded-full bg-accent-ia-bg">
            <Sparkles className="size-5 text-accent-ia-fg" />
          </span>
          <h2 className="mt-4 font-display text-xl text-foreground">
            {plural(stories.length, "historia")} por priorizar
          </h2>
          <p className="mt-1 max-w-md text-sm text-muted-foreground">
            El agente propondrá el valor de cada historia con su justificación. Después podrás
            elegir el método, ajustar los datos y reordenar la lista.
          </p>
          {actionError && <Alert className="mt-4 max-w-md text-left">{actionError}</Alert>}
          <Button className="mt-5" size="lg" onClick={handlePrioritize} disabled={isPrioritizing}>
            {isPrioritizing ? <Loader2 className="animate-spin" /> : <Sparkles />}
            {isPrioritizing ? "Priorizando..." : "Priorizar con IA"}
          </Button>
        </Card>
      ) : (
        <>
          <MethodSelector
            reference={review.reference}
            method={review.method}
            disabled={approved || isChangingMethod}
            isSaving={isChangingMethod}
            onChange={handleMethod}
          />

          <Card className="overflow-hidden">
            <ol className="divide-y divide-border/70">
              {stories.map((story, index) => (
                <StoryRow
                  key={story.id}
                  projectId={projectId}
                  story={story}
                  index={index}
                  total={stories.length}
                  reference={review.reference}
                  method={review.method}
                  readOnly={approved}
                  isMoving={movingId !== null}
                  onMove={(direction) => handleMove(story.id, direction)}
                  onReview={setReview}
                />
              ))}
            </ol>
          </Card>

          {approved ? (
            <Card className="flex flex-col items-start gap-3 border-success-fg/20 bg-success-bg/50 p-5 sm:flex-row sm:items-center">
              <span className="flex size-10 shrink-0 items-center justify-center rounded-full bg-success-bg">
                <CheckCircle2 className="size-5 text-success-fg" />
              </span>
              <div className="flex-1">
                <h2 className="text-sm font-semibold text-foreground">Etapa 4 aprobada</h2>
                <p className="mt-0.5 text-[13px] text-muted-foreground">
                  El backlog quedó priorizado. Continúa con la consolidación final en la etapa 5.
                </p>
              </div>
              <Button asChild>
                <Link href={`/proyectos/${projectId}/smart-backlog`}>Ir al Smart Backlog</Link>
              </Button>
            </Card>
          ) : (
            <HitlValidationBar
              title="Validación HITL 4 · ¿Orden de prioridad correcto?"
              description={
                incompleteCount > 0
                  ? `Antes de aprobar, completa los datos de ${plural(incompleteCount, "historia")}.`
                  : "Aprobar cierra esta etapa con este orden. Usa ↑/↓ para reordenar antes de aprobar."
              }
              approveLabel="Aprobar etapa 4"
              approveDisabled={incompleteCount > 0}
              rejectPlaceholder="Ej. el login debería ir antes que los reportes porque bloquea la demo..."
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

export { PrioritizationReview };
