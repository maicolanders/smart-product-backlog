import Link from "next/link";
import { AlertTriangle, Bot, FileCode2, UserRound } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { PageHeader } from "@/components/ui/page-header";
import { DistributionCard, ShareBar, StatTile } from "@/components/ui/stats";
import { moscowBadgeVariant } from "@/lib/moscow";
import { PrintButton } from "@/components/reporte/print-button";
import { BacklogDashboard } from "@/components/smart-backlog/backlog-dashboard";
import { storyTitle, type ApiProjectReport, type ApiStoryRef } from "@/lib/api/insights";
import { PROJECT_STAGES } from "@/lib/pipeline-stages";
import { plural } from "@/lib/utils";

const CONFIDENCE_LEVELS = [
  { key: "alta", label: "Alta", barClass: "bg-success-fg" },
  { key: "media", label: "Media", barClass: "bg-warning-fg" },
  { key: "baja", label: "Baja", barClass: "bg-danger-fg" },
];

function StoryRefRow({ story }: { story: ApiStoryRef }) {
  const isIa = story.story_type === "IA";
  return (
    <li className="flex items-start gap-3 px-4 py-2.5 sm:px-5">
      <span className="mt-0.5 w-8 shrink-0 text-xs font-semibold tabular-nums text-muted-foreground">
        P{story.priority ?? "—"}
      </span>
      <div className="min-w-0 flex-1">
        <p className="text-[13px] text-foreground">{storyTitle(story)}</p>
        <p className="text-xs text-muted-foreground">{story.epic_title}</p>
      </div>
      <div className="flex shrink-0 flex-wrap justify-end gap-1">
        <Badge variant={isIa ? "ia" : "tradicional"} title={story.story_type ?? "Tradicional"}>
          {isIa ? <Bot /> : <UserRound />}
        </Badge>
        {story.moscow && (
          <Badge variant={moscowBadgeVariant[story.moscow]}>{story.moscow}</Badge>
        )}
        <Badge variant="info" className="tabular-nums">
          {story.story_points ?? "—"} SP
        </Badge>
      </div>
    </li>
  );
}

function RiskGroup({
  title,
  hint,
  stories,
}: {
  title: string;
  hint: string;
  stories: ApiStoryRef[];
}) {
  return (
    <div>
      <div className="flex items-center gap-2 px-4 pt-4 sm:px-5">
        <h3 className="text-sm font-semibold text-foreground">{title}</h3>
        <Badge variant={stories.length > 0 ? "warning" : "success"}>{stories.length}</Badge>
      </div>
      <p className="px-4 text-xs text-muted-foreground sm:px-5">{hint}</p>
      {stories.length > 0 && (
        <ul className="mt-1 divide-y divide-border/50">
          {stories.map((story) => (
            <StoryRefRow key={story.id} story={story} />
          ))}
        </ul>
      )}
    </div>
  );
}

function VelocityForm({ velocity, sprintWeeks }: { velocity: number; sprintWeeks: number }) {
  return (
    <form
      method="get"
      className="flex flex-col gap-3 sm:flex-row sm:items-end print:hidden"
      aria-label="Parámetros del plan de sprints"
    >
      <div className="flex flex-col gap-1.5">
        <Label htmlFor="velocidad">Velocidad del equipo (SP por sprint)</Label>
        <Input
          id="velocidad"
          name="velocidad"
          type="number"
          min={1}
          max={500}
          defaultValue={velocity}
          className="sm:w-48"
        />
      </div>
      <div className="flex flex-col gap-1.5">
        <Label htmlFor="semanas">Duración del sprint (semanas)</Label>
        <Input
          id="semanas"
          name="semanas"
          type="number"
          min={1}
          max={8}
          defaultValue={sprintWeeks}
          className="sm:w-48"
        />
      </div>
      <Button type="submit" variant="outline">
        Recalcular plan
      </Button>
    </form>
  );
}

function ProjectReport({ projectId, report }: { projectId: string; report: ApiProjectReport }) {
  const { backlog, work, validations } = report;
  const totalStories = backlog.summary.total_stories;
  const confidenceTotal = Object.values(work.confidence_counts).reduce((a, b) => a + b, 0);
  const riskCount =
    work.risks.spikes.length +
    work.risks.low_confidence.length +
    work.risks.oversized.length +
    work.risks.without_criteria.length;

  return (
    <div className="mx-auto flex max-w-5xl flex-col gap-6 py-6">
      <PageHeader
        eyebrow="Reporte del proyecto"
        title={backlog.project_name}
        description="Indicadores del backlog final y análisis del trabajo a realizar: plan de sprints según la velocidad del equipo, riesgos y calidad del proceso."
        actions={
          <div className="flex flex-col gap-2 sm:flex-row print:hidden">
            <PrintButton />
            <Button asChild>
              <Link href={`/proyectos/${projectId}/spec`}>
                <FileCode2 />
                Spec técnica
              </Link>
            </Button>
          </div>
        }
      />

      <section aria-labelledby="kpis-title" className="flex flex-col gap-3">
        <h2 id="kpis-title" className="font-display text-xl text-foreground">
          KPIs del trabajo
        </h2>
        <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
          <StatTile
            label="Sprints estimados"
            value={work.total_sprints}
            hint={`${work.total_weeks} semanas a ${work.velocity} SP/sprint`}
          />
          <StatTile
            label="Alcance Must"
            value={work.must_sprints}
            hint={work.must_sprints === 1 ? "sprint para las HU Must" : "sprints para las HU Must"}
          />
          <StatTile
            label="Ajustadas por el equipo"
            value={`${work.adjusted_percent}%`}
            hint="Estimación o prioridad corregida"
          />
          <StatTile
            label="Validaciones HITL"
            value={validations.total}
            hint={`${validations.approved} aprobadas · ${validations.rejected} rechazadas`}
          />
        </div>
      </section>

      <BacklogDashboard backlog={backlog} title="Indicadores del backlog" />

      <section aria-labelledby="sprints-title" className="flex flex-col gap-3">
        <div className="flex flex-col gap-1">
          <h2 id="sprints-title" className="font-display text-xl text-foreground">
            Plan de sprints
          </h2>
          <p className="text-sm text-muted-foreground">
            Las historias se reparten en orden de prioridad sin superar la velocidad; una
            historia más grande que la velocidad ocupa un sprint propio.
          </p>
        </div>
        <VelocityForm velocity={work.velocity} sprintWeeks={work.sprint_weeks} />
        <div className="grid gap-3 md:grid-cols-2">
          {work.sprints.map((sprint) => {
            const startWeek = (sprint.number - 1) * work.sprint_weeks + 1;
            const overloaded = sprint.story_points > work.velocity;
            return (
              <Card key={sprint.number} className="overflow-hidden break-inside-avoid">
                <div className="flex items-center gap-2 border-b border-border bg-secondary/35 px-4 py-3 sm:px-5">
                  <h3 className="flex-1 text-sm font-semibold text-foreground">
                    Sprint {sprint.number}
                    <span className="ml-2 font-normal text-muted-foreground">
                      Semanas {startWeek}–{startWeek + work.sprint_weeks - 1}
                    </span>
                  </h3>
                  <Badge variant={overloaded ? "warning" : "info"} className="tabular-nums">
                    {overloaded && <AlertTriangle />}
                    {sprint.story_points}/{work.velocity} SP
                  </Badge>
                </div>
                <ul className="divide-y divide-border/50">
                  {sprint.stories.map((story) => (
                    <StoryRefRow key={story.id} story={story} />
                  ))}
                </ul>
              </Card>
            );
          })}
        </div>
      </section>

      <section aria-labelledby="risks-title" className="flex flex-col gap-3">
        <h2 id="risks-title" className="font-display text-xl text-foreground">
          Riesgos del trabajo{" "}
          <span className="text-base text-muted-foreground">({riskCount})</span>
        </h2>
        <Card className="divide-y divide-border pb-1">
          <RiskGroup
            title="Spikes"
            hint="Necesitan investigación antes de comprometer Story Points."
            stories={work.risks.spikes}
          />
          <RiskGroup
            title="Más grandes que la velocidad"
            hint="Conviene dividirlas antes de llevarlas a un sprint."
            stories={work.risks.oversized}
          />
          <RiskGroup
            title="Estimación con confianza baja"
            hint="El agente tuvo poca información; revísalas con el equipo."
            stories={work.risks.low_confidence}
          />
          <RiskGroup
            title="Sin criterios de aceptación"
            hint="Sin criterios no hay forma objetiva de darlas por terminadas."
            stories={work.risks.without_criteria}
          />
        </Card>
      </section>

      <section aria-labelledby="quality-title" className="flex flex-col gap-3">
        <h2 id="quality-title" className="font-display text-xl text-foreground">
          Calidad del proceso
        </h2>
        <div className="grid gap-3 md:grid-cols-2">
          <DistributionCard title="Confianza de la estimación">
            {CONFIDENCE_LEVELS.map((level) => (
              <ShareBar
                key={level.key}
                label={level.label}
                value={work.confidence_counts[level.key] ?? 0}
                total={confidenceTotal}
                barClass={level.barClass}
              />
            ))}
          </DistributionCard>
          <DistributionCard title="Rechazos por etapa (retrabajo)">
            {PROJECT_STAGES.map((stage) => (
              <ShareBar
                key={stage.number}
                label={`${stage.number} · ${stage.label}`}
                value={
                  validations.rejections_by_stage.find((r) => r.stage_number === stage.number)
                    ?.rejections ?? 0
                }
                total={validations.rejected}
                barClass="bg-danger-fg"
              />
            ))}
          </DistributionCard>
        </div>
        <p className="text-xs text-muted-foreground">
          {plural(totalStories, "historia")} en el backlog final · {validations.rejected}{" "}
          {validations.rejected === 1 ? "rechazo registrado" : "rechazos registrados"} en las
          validaciones HITL.
        </p>
      </section>
    </div>
  );
}

export { ProjectReport };
