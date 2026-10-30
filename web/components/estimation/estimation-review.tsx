"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  Bot,
  Check,
  CheckCircle2,
  FlaskConical,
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
import { PageHeader } from "@/components/ui/page-header";
import { EpicGroup } from "@/components/backlog/epic-group";
import { StoryStatement } from "@/components/backlog/story-statement";
import {
  EstimationBreakdownDialog,
  rubricFor,
} from "@/components/estimation/estimation-breakdown-dialog";
import {
  FactorList,
  FactorPicker,
  PendingQuestions,
  QuestionAnswers,
} from "@/components/pipeline/factor-fields";
import { HitlValidationBar } from "@/components/pipeline/hitl-validation-bar";
import { formatNumber } from "@/lib/factor-rubric";
import { plural } from "@/lib/utils";
import { ApiError } from "@/lib/api/client";
import { getPipelineStatus } from "@/lib/api/backlog";
import {
  estimateProject,
  getEstimationReview,
  reestimateStory,
  updateStoryEstimation,
  validateStage3,
  type ApiEstimation,
  type ApiEstimationReference,
  type ApiEstimationStory,
} from "@/lib/api/estimation";

function isComplete(estimation: ApiEstimation | null) {
  return estimation !== null && estimation.effort !== null;
}

function EstimateBadges({ estimation }: { estimation: ApiEstimation | null }) {
  if (!estimation) return <Badge variant="warning">Sin estimar</Badge>;
  return (
    <>
      {estimation.needs_spike ? (
        <Badge variant="danger" title="Conviene investigar (spike) antes de comprometer SP">
          <FlaskConical />
          Spike
        </Badge>
      ) : estimation.story_points !== null ? (
        <Badge variant="info">{estimation.story_points} SP</Badge>
      ) : (
        <Badge variant="warning">Factores incompletos</Badge>
      )}
      {estimation.effort !== null && (
        <Badge variant="outline" className="font-normal text-muted-foreground">
          Puntaje {formatNumber(estimation.effort)}
        </Badge>
      )}
      {estimation.confidence && (
        <Badge variant="outline" className="font-normal text-muted-foreground">
          Confianza {estimation.confidence}
        </Badge>
      )}
      {estimation.adjusted_by_user && <Badge>Ajustada por el equipo</Badge>}
    </>
  );
}

function StoryCard({
  projectId,
  story,
  reference,
  readOnly,
  onChanged,
}: {
  projectId: string;
  story: ApiEstimationStory;
  reference: ApiEstimationReference;
  readOnly: boolean;
  onChanged: (estimation: ApiEstimation) => void;
}) {
  const estimation = story.estimation;
  const [isEditing, setIsEditing] = useState(false);
  const [values, setValues] = useState<Record<string, number | null>>({});
  const [answers, setAnswers] = useState<string[]>([]);
  const [busyAction, setBusyAction] = useState<"save" | "reestimate" | null>(null);
  const [error, setError] = useState<string | null>(null);

  const rubric = rubricFor(reference, story);
  const questions = estimation?.questions ?? [];
  const hasNewAnswers = answers.some((answer, i) => answer.trim() && !questions[i]?.answer);

  function startEditing() {
    if (!estimation) return;
    setValues(Object.fromEntries(estimation.factors.map((f) => [f.key, f.value])));
    setAnswers(questions.map((q) => q.answer ?? ""));
    setError(null);
    setIsEditing(true);
  }

  async function run(action: "save" | "reestimate") {
    setError(null);
    setBusyAction(action);
    try {
      const cleanAnswers = answers.map((answer) => answer.trim() || null);
      const updated =
        action === "save"
          ? await updateStoryEstimation(projectId, story.id, {
              factors: values,
              answers: cleanAnswers,
            })
          : await reestimateStory(projectId, story.id, cleanAnswers);
      onChanged(updated);
      setIsEditing(false);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "No pudimos guardar los cambios.");
    } finally {
      setBusyAction(null);
    }
  }

  const isIa = story.story_type === "IA";
  const header = (
    <div className="mb-1.5 flex flex-wrap items-center gap-1.5">
      <Badge variant={isIa ? "ia" : "tradicional"}>
        {isIa ? <Bot /> : <UserRound />}
        {story.story_type ?? "Tradicional"}
      </Badge>
      <EstimateBadges estimation={estimation} />
    </div>
  );

  if (isEditing && estimation) {
    return (
      <li className="bg-secondary/40 px-5 py-4">
        {header}
        <StoryStatement story={story} />

        <div className="mt-3 grid gap-3 sm:grid-cols-2">
          {estimation.factors.map((factor) => (
            <FactorPicker
              key={factor.key}
              factor={factor}
              rubric={rubric.find((r) => r.key === factor.key)}
              value={values[factor.key] ?? null}
              onChange={(value) => setValues((prev) => ({ ...prev, [factor.key]: value }))}
            />
          ))}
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
              onClick={() => run("reestimate")}
              disabled={busyAction !== null || !hasNewAnswers}
              title="El agente vuelve a valorar los factores usando tus respuestas"
            >
              {busyAction === "reestimate" ? <Loader2 className="animate-spin" /> : <RefreshCw />}
              Re-estimar con respuestas
            </Button>
          )}
          <Button size="sm" onClick={() => run("save")} disabled={busyAction !== null}>
            {busyAction === "save" ? <Loader2 className="animate-spin" /> : <Check />}
            Guardar ajustes
          </Button>
        </div>
      </li>
    );
  }

  return (
    <li className="flex items-start justify-between gap-3 px-5 py-3.5 transition-colors hover:bg-secondary/25">
      <div className="min-w-0 flex-1">
        {header}
        <StoryStatement story={story} />
        {estimation && <FactorList factors={estimation.factors} rubric={rubric} />}
        <PendingQuestions questions={questions} />
        <EstimationBreakdownDialog story={story} reference={reference} />
      </div>
      {!readOnly && estimation && (
        <Button
          variant="ghost"
          size="icon-sm"
          onClick={startEditing}
          aria-label="Ajustar estimación"
          className="shrink-0 text-muted-foreground hover:text-foreground"
        >
          <Pencil />
        </Button>
      )}
    </li>
  );
}

function EstimationReview({ projectId }: { projectId: string }) {
  const [stories, setStories] = useState<ApiEstimationStory[]>([]);
  const [reference, setReference] = useState<ApiEstimationReference | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [isEstimating, setIsEstimating] = useState(false);
  const [estimateError, setEstimateError] = useState<string | null>(null);

  const [isValidating, setIsValidating] = useState(false);
  const [validateError, setValidateError] = useState<string | null>(null);
  const [approved, setApproved] = useState(false);

  useEffect(() => {
    Promise.all([getEstimationReview(projectId), getPipelineStatus(projectId)])
      .then(([review, pipeline]) => {
        setStories(review.stories);
        setReference(review.reference);
        setApproved(pipeline.stages.some((s) => s.stage_number === 3 && s.status === "completed"));
      })
      .catch((err) =>
        setLoadError(err instanceof ApiError ? err.message : "No pudimos cargar las historias.")
      )
      .finally(() => setIsLoading(false));
  }, [projectId]);

  async function handleEstimate() {
    setEstimateError(null);
    setIsEstimating(true);
    try {
      const review = await estimateProject(projectId);
      setStories(review.stories);
      setReference(review.reference);
    } catch (err) {
      setEstimateError(err instanceof ApiError ? err.message : "No pudimos estimar las historias.");
    } finally {
      setIsEstimating(false);
    }
  }

  async function handleApprove() {
    setValidateError(null);
    setIsValidating(true);
    try {
      await validateStage3(projectId, "approved");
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
      await validateStage3(projectId, "rejected", notes || undefined);
      return true;
    } catch (err) {
      setValidateError(err instanceof ApiError ? err.message : "No pudimos registrar el rechazo.");
      return false;
    } finally {
      setIsValidating(false);
    }
  }

  const hasAnyEstimated = stories.some((s) => s.estimation);
  const unestimatedCount = stories.filter((s) => !s.estimation).length;
  const incompleteCount = stories.filter((s) => !isComplete(s.estimation)).length;
  const spikeCount = stories.filter((s) => s.estimation?.needs_spike).length;
  const totalPoints = stories.reduce((sum, s) => sum + (s.estimation?.story_points ?? 0), 0);
  const storiesByEpic = stories.reduce<Record<string, ApiEstimationStory[]>>((acc, story) => {
    (acc[story.epic_title] ??= []).push(story);
    return acc;
  }, {});

  return (
    <div className="mx-auto flex max-w-4xl flex-col gap-5 py-6">
      <PageHeader
        eyebrow="Etapa 3 · Estimación"
        title="Estima el esfuerzo de las historias"
        description={
          <>
            El agente valora de 1 a 5 cada factor de esfuerzo y pregunta lo que no sabe. El sistema
            calcula un <strong>puntaje preliminar</strong> y lo convierte a Story Points; la
            incertidumbre amplifica el resto de factores.
          </>
        }
        actions={
          hasAnyEstimated &&
          unestimatedCount > 0 &&
          !approved && (
            <Button variant="outline" onClick={handleEstimate} disabled={isEstimating}>
              {isEstimating ? <Loader2 className="animate-spin" /> : <Sparkles />}
              Estimar {plural(unestimatedCount, "pendiente")}
            </Button>
          )
        }
      >
        {hasAnyEstimated && (
          <>
            <Badge variant="info">{totalPoints} SP en total</Badge>
            {spikeCount > 0 && (
              <Badge variant="danger">
                <FlaskConical />
                {plural(spikeCount, "spike")}
              </Badge>
            )}
            {incompleteCount > 0 && (
              <Badge variant="warning">{incompleteCount} por completar</Badge>
            )}
          </>
        )}
      </PageHeader>

      {loadError && <Alert>{loadError}</Alert>}
      {hasAnyEstimated && estimateError && <Alert>{estimateError}</Alert>}

      {isLoading ? (
        <div className="flex items-center gap-2 py-10 text-sm text-muted-foreground">
          <Loader2 className="size-4 animate-spin" />
          Cargando historias...
        </div>
      ) : stories.length === 0 ? (
        <Card className="p-8 text-center text-sm text-muted-foreground">
          No hay historias para estimar todavía. Completa y aprueba primero la etapa 2
          (Clasificación).
        </Card>
      ) : !hasAnyEstimated || !reference ? (
        <Card className="flex flex-col items-center px-6 py-10 text-center">
          <span className="flex size-12 items-center justify-center rounded-full bg-accent-ia-bg">
            <Sparkles className="size-5 text-accent-ia-fg" />
          </span>
          <h2 className="mt-4 font-display text-xl text-foreground">
            {plural(stories.length, "historia")} por estimar
          </h2>
          <p className="mt-1 max-w-md text-sm text-muted-foreground">
            El agente propondrá un valor y una justificación para cada factor. Después podrás
            ajustarlos y responder sus preguntas para afinar la estimación.
          </p>
          {estimateError && <Alert className="mt-4 max-w-md text-left">{estimateError}</Alert>}
          <Button className="mt-5" size="lg" onClick={handleEstimate} disabled={isEstimating}>
            {isEstimating ? <Loader2 className="animate-spin" /> : <Sparkles />}
            {isEstimating ? "Estimando..." : "Estimar con IA"}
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
                    reference={reference}
                    readOnly={approved}
                    onChanged={(estimation) =>
                      setStories((prev) =>
                        prev.map((s) => (s.id === story.id ? { ...s, estimation } : s))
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
                <h2 className="text-sm font-semibold text-foreground">Etapa 3 aprobada</h2>
                <p className="mt-0.5 text-[13px] text-muted-foreground">
                  Las historias quedaron estimadas. Ya puedes priorizarlas.
                </p>
              </div>
              <Button asChild>
                <Link href={`/proyectos/${projectId}/priorizacion`}>Ir a Priorización</Link>
              </Button>
            </Card>
          ) : (
            <HitlValidationBar
              title="Validación HITL 3 · ¿Estimaciones razonables?"
              description={
                incompleteCount > 0
                  ? `Antes de aprobar, completa los factores de ${plural(incompleteCount, "historia")}.`
                  : "Aprobar cierra esta etapa. Las HU marcadas como spike quedan señaladas para investigarlas."
              }
              approveLabel="Aprobar etapa 3"
              approveDisabled={incompleteCount > 0}
              rejectPlaceholder="Ej. la historia del recomendador está subestimada: no tenemos datos históricos..."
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

export { EstimationReview };
