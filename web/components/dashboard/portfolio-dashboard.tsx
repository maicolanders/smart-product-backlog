import Link from "next/link";
import {
  Activity,
  ArrowRight,
  BarChart3,
  FileCode2,
  FolderOpen,
  Plus,
  SquareKanban,
  Folder,
  ListChecks,
  Gauge,
  ShieldCheck,
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { PageHeader } from "@/components/ui/page-header";
import { DistributionCard, ShareBar, StatTile } from "@/components/ui/stats";
import { HistoryItem } from "@/components/historial/validation-history";
import { ProjectStageBadge } from "@/components/proyectos/project-stage-badge";
import { PortfolioMetricsExport } from "@/components/dashboard/portfolio-metrics-export";
import type { ApiDashboard } from "@/lib/api/insights";
import { FINAL_STAGE, PROJECT_STAGES } from "@/lib/pipeline-stages";

function ProjectRow({ project }: { project: ApiDashboard["projects"][number] }) {
  const isFinal = project.current_stage > FINAL_STAGE;
  return (
    <li className="flex flex-col gap-2 px-4 py-3.5 sm:flex-row sm:items-center sm:gap-4 sm:px-5">
      <div className="min-w-0 flex-1">
        <Link
          href={`/proyectos/${project.id}`}
          className="block truncate font-medium text-foreground hover:underline hover:underline-offset-4"
        >
          {project.name}
        </Link>
        <p className="mt-0.5 text-xs tabular-nums text-muted-foreground">
          {project.stories} HU · {project.story_points} SP
        </p>
      </div>
      <ProjectStageBadge stage={project.current_stage} status={project.stage_status} />
      {isFinal && (
        <div className="flex flex-wrap gap-1.5">
          <Button asChild variant="outline" size="sm">
            <Link href={`/proyectos/${project.id}/scrum`}>
              <SquareKanban />
              Sprints
            </Link>
          </Button>
          <Button asChild variant="outline" size="sm">
            <Link href={`/proyectos/${project.id}/metricas`}>
              <Activity />
              Métricas
            </Link>
          </Button>
          <Button asChild variant="outline" size="sm">
            <Link href={`/proyectos/${project.id}/reporte`}>
              <BarChart3 />
              Reporte
            </Link>
          </Button>
          <Button asChild variant="outline" size="sm">
            <Link href={`/proyectos/${project.id}/spec`}>
              <FileCode2 />
              Spec
            </Link>
          </Button>
        </div>
      )}
    </li>
  );
}

// El dashboard muestra los más recientes; el listado completo está en /proyectos.
const MAX_PROJECTS = 8;

function PortfolioDashboard({ dashboard }: { dashboard: ApiDashboard }) {
  const validations = dashboard.approved_validations + dashboard.rejected_validations;
  const approvalRate =
    validations > 0 ? Math.round((dashboard.approved_validations / validations) * 100) : 0;
  const stageCount = (stage: number) =>
    dashboard.projects_by_stage.find((s) => s.stage_number === stage)?.count ?? 0;

  return (
    <div className="mx-auto flex max-w-5xl flex-col gap-6 py-6">
      <PageHeader
        eyebrow="Dashboard"
        title="Panorama de tus proyectos"
        description="Avance del pipeline, tamaño de los backlogs y actividad de validación de todos los proyectos en los que participas."
        actions={
          <div className="flex flex-wrap gap-2">
            <PortfolioMetricsExport projects={dashboard.projects} />
            <Button asChild>
              <Link href="/nuevo-proyecto">
                <Plus />
                Nuevo proyecto
              </Link>
            </Button>
          </div>
        }
      />

      {dashboard.total_projects === 0 ? (
        <Card className="flex flex-col items-center gap-3 px-5 py-14 text-center">
          <span className="flex size-12 items-center justify-center rounded-full bg-secondary">
            <FolderOpen className="size-5 text-muted-foreground" />
          </span>
          <p className="text-sm text-foreground">Todavía no tienes ningún proyecto.</p>
          <Button asChild variant="outline" size="sm">
            <Link href="/plantillas">Empezar desde una plantilla</Link>
          </Button>
        </Card>
      ) : (
        <>
          <div className="stagger grid grid-cols-2 gap-3 lg:grid-cols-4">
            <StatTile
              icon={Folder}
              tone="info"
              label="Proyectos"
              value={dashboard.total_projects}
              hint={`${dashboard.completed_projects} con backlog final`}
            />
            <StatTile
              icon={ListChecks}
              tone="brand"
              label="Historias"
              value={dashboard.total_stories}
              hint={`${dashboard.ia_stories} de tipo IA`}
            />
            <StatTile label="Story Points" value={dashboard.total_story_points} icon={Gauge} tone="success" />
            <StatTile
              icon={ShieldCheck}
              tone="warning"
              label="Aprobación HITL"
              value={`${approvalRate}%`}
              hint={`${dashboard.approved_validations} aprobadas · ${dashboard.rejected_validations} rechazadas`}
            />
          </div>

          <div className="grid gap-3 md:grid-cols-2">
            <DistributionCard title="Proyectos por etapa">
              {PROJECT_STAGES.map((stage) => (
                <ShareBar
                  key={stage.number}
                  label={`${stage.number} · ${stage.label}`}
                  value={stageCount(stage.number)}
                  total={dashboard.total_projects}
                  barClass="bg-primary"
                />
              ))}
              <ShareBar
                label="Backlog final aprobado"
                value={dashboard.completed_projects}
                total={dashboard.total_projects}
                barClass="bg-success-fg"
              />
            </DistributionCard>
            <DistributionCard title="Tipo de historia">
              <ShareBar
                label="IA"
                value={dashboard.ia_stories}
                total={dashboard.total_stories}
                barClass="bg-accent-ia-fg"
              />
              <ShareBar
                label="Tradicional"
                value={dashboard.total_stories - dashboard.ia_stories}
                total={dashboard.total_stories}
                barClass="bg-accent-trad-fg"
              />
            </DistributionCard>
          </div>

          <section aria-labelledby="projects-title" className="flex flex-col gap-3">
            <div className="flex items-center justify-between gap-3">
              <h2 id="projects-title" className="font-display text-xl text-foreground">
                Proyectos
              </h2>
              <Button asChild variant="ghost" size="sm">
                <Link href="/proyectos">
                  Ver todos
                  <ArrowRight />
                </Link>
              </Button>
            </div>
            <Card className="overflow-hidden">
              <ul className="divide-y divide-border/70">
                {dashboard.projects.slice(0, MAX_PROJECTS).map((project) => (
                  <ProjectRow key={project.id} project={project} />
                ))}
              </ul>
            </Card>
          </section>

          <section aria-labelledby="activity-title" className="flex flex-col gap-3">
            <div className="flex items-center justify-between gap-3">
              <h2 id="activity-title" className="font-display text-xl text-foreground">
                Actividad reciente
              </h2>
              <Button asChild variant="ghost" size="sm">
                <Link href="/historial">
                  Ver historial
                  <ArrowRight />
                </Link>
              </Button>
            </div>
            <Card className="overflow-hidden">
              {dashboard.recent_validations.length === 0 ? (
                <p className="px-5 py-8 text-center text-sm text-muted-foreground">
                  Todavía no hay validaciones.
                </p>
              ) : (
                <ol className="divide-y divide-border/70">
                  {dashboard.recent_validations.map((item) => (
                    <HistoryItem key={item.id} item={item} />
                  ))}
                </ol>
              )}
            </Card>
          </section>
        </>
      )}
    </div>
  );
}

export { PortfolioDashboard };
