"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Bot, CheckCircle2, FlaskConical, Loader2, UserRound } from "lucide-react";

import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { PageHeader } from "@/components/ui/page-header";
import { AcceptanceCriteriaList } from "@/components/backlog/acceptance-criteria";
import { EpicGroup } from "@/components/backlog/epic-group";
import { StoryStatement } from "@/components/backlog/story-statement";
import { HitlValidationBar } from "@/components/pipeline/hitl-validation-bar";
import { moscowBadgeVariant } from "@/lib/moscow";
import { BacklogDashboard } from "@/components/smart-backlog/backlog-dashboard";
import { ApiError } from "@/lib/api/client";
import {
  getSmartBacklog,
  validateStage5,
  type ApiSmartBacklog,
  type ApiSmartBacklogStory,
} from "@/lib/api/smart-backlog";
import { plural } from "@/lib/utils";

function errorText(err: unknown, fallback: string) {
  return err instanceof ApiError ? err.message : fallback;
}

function StoryItem({ story }: { story: ApiSmartBacklogStory }) {
  const isIa = story.story_type === "IA";
  return (
    <li className="flex gap-3 px-4 py-4 sm:px-5">
      <span className="flex size-7 shrink-0 items-center justify-center rounded-full bg-secondary text-xs font-semibold tabular-nums text-foreground">
        {story.priority ?? "—"}
      </span>
      <div className="min-w-0 flex-1">
        <div className="mb-1.5 flex flex-wrap items-center gap-1.5">
          <Badge variant={isIa ? "ia" : "tradicional"}>
            {isIa ? <Bot /> : <UserRound />}
            {story.story_type ?? "Tradicional"}
          </Badge>
          {story.story_points !== null && <Badge variant="info">{story.story_points} SP</Badge>}
          {story.needs_spike && (
            <Badge variant="danger">
              <FlaskConical />
              Spike
            </Badge>
          )}
          {story.moscow && (
            <Badge variant={moscowBadgeVariant[story.moscow]}>{story.moscow}</Badge>
          )}
        </div>
        <StoryStatement story={story} />
        <AcceptanceCriteriaList criteria={story.acceptance_criteria} />
      </div>
    </li>
  );
}

function SmartBacklogReview({ projectId }: { projectId: string }) {
  const router = useRouter();
  const [backlog, setBacklog] = useState<ApiSmartBacklog | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [isValidating, setIsValidating] = useState(false);
  const [validateError, setValidateError] = useState<string | null>(null);

  useEffect(() => {
    getSmartBacklog(projectId)
      .then(setBacklog)
      .catch((err) => setLoadError(errorText(err, "No pudimos cargar el backlog.")))
      .finally(() => setIsLoading(false));
  }, [projectId]);

  async function handleApprove() {
    setValidateError(null);
    setIsValidating(true);
    try {
      await validateStage5(projectId, "approved");
      setBacklog(await getSmartBacklog(projectId));
      // La navegación del proyecto (servidor) gana los enlaces a Reporte y Spec.
      router.refresh();
    } catch (err) {
      setValidateError(errorText(err, "No pudimos registrar la aprobación final."));
    } finally {
      setIsValidating(false);
    }
  }

  async function handleReject(notes: string) {
    setValidateError(null);
    setIsValidating(true);
    try {
      await validateStage5(projectId, "rejected", notes || undefined);
      return true;
    } catch (err) {
      setValidateError(errorText(err, "No pudimos registrar el rechazo."));
      return false;
    } finally {
      setIsValidating(false);
    }
  }

  const epics = backlog?.epics ?? [];

  return (
    <div className="mx-auto flex max-w-4xl flex-col gap-5 py-6">
      <PageHeader
        eyebrow="Etapa 5 · Smart Product Backlog"
        title={backlog?.approved ? "Backlog final" : "Revisa la versión final del backlog"}
        description={
          <>
            Las historias aprobadas en las etapas anteriores se consolidan y se organizan por{" "}
            <strong>épicas</strong>, en el orden de prioridad acordado. Con la aprobación final
            el backlog queda cerrado y listo para exportar.
          </>
        }
      >
        {backlog?.approved && (
          <Badge variant="success">
            <CheckCircle2 />
            Aprobado
          </Badge>
        )}
      </PageHeader>

      {loadError && <Alert>{loadError}</Alert>}

      {isLoading ? (
        <div className="flex items-center gap-2 py-10 text-sm text-muted-foreground">
          <Loader2 className="size-4 animate-spin" />
          Consolidando el backlog...
        </div>
      ) : !backlog || epics.length === 0 ? (
        <Card className="p-8 text-center text-sm text-muted-foreground">
          No hay historias para consolidar todavía. Completa y aprueba primero la etapa 4
          (Priorización).
        </Card>
      ) : (
        <>
          <BacklogDashboard backlog={backlog} />

          <section aria-labelledby="epics-title" className="flex flex-col gap-3">
            <h2 id="epics-title" className="font-display text-xl text-foreground">
              Historias por épica
            </h2>
            {epics.map((epic) => (
              <EpicGroup key={epic.id} title={epic.title} storyCount={epic.stories.length}>
                {epic.stories.map((story) => (
                  <StoryItem key={story.id} story={story} />
                ))}
              </EpicGroup>
            ))}
          </section>

          {backlog.approved ? (
            <Card className="flex flex-col items-start gap-3 border-success-fg/20 bg-success-bg/50 p-5 sm:flex-row sm:items-center">
              <span className="flex size-10 shrink-0 items-center justify-center rounded-full bg-success-bg">
                <CheckCircle2 className="size-5 text-success-fg" />
              </span>
              <div className="flex-1">
                <h2 className="text-sm font-semibold text-foreground">Aprobación final registrada</h2>
                <p className="mt-0.5 text-[13px] text-muted-foreground">
                  El Smart Product Backlog quedó cerrado. Planifica los sprints y registra las
                  ceremonias del equipo, revisa el reporte o genera la spec técnica.
                </p>
              </div>
              <div className="flex w-full flex-wrap gap-2 sm:w-auto">
                <Button asChild variant="outline" className="flex-1 sm:flex-none">
                  <Link href={`/proyectos/${projectId}/reporte`}>Ver reporte</Link>
                </Button>
                <Button asChild variant="outline" className="flex-1 sm:flex-none">
                  <Link href={`/proyectos/${projectId}/spec`}>Spec técnica</Link>
                </Button>
                <Button asChild className="flex-1 sm:flex-none">
                  <Link href={`/proyectos/${projectId}/scrum`}>Ir a Sprints</Link>
                </Button>
              </div>
            </Card>
          ) : (
            <HitlValidationBar
              title="Aprobación final · ¿Backlog listo?"
              description={`Aprobar cierra la versión final con ${plural(
                backlog.summary.total_stories,
                "historia"
              )} en ${plural(backlog.summary.total_epics, "épica")}.`}
              approveLabel="Aprobar backlog final"
              rejectPlaceholder="Ej. falta agrupar las HU de pagos en una épica propia..."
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

export { SmartBacklogReview };
