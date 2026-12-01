"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Activity, BarChart3, Check, FileCode2, FolderOpen, SquareKanban, Lock } from "lucide-react";

import { cn } from "@/lib/utils";
import { FINAL_STAGE, PROJECT_STAGES, sourcesHref } from "@/lib/pipeline-stages";

const itemClass =
  "flex h-8 shrink-0 items-center gap-2 rounded-full px-3 text-[13px] transition-all duration-200";
// Vistas disponibles una vez aprobado el backlog final: ejecución Scrum,
// métricas del equipo, reporte y spec técnica.
const FINAL_VIEWS = [
  { slug: "scrum", label: "Sprints", icon: SquareKanban },
  { slug: "metricas", label: "Métricas", icon: Activity },
  { slug: "reporte", label: "Reporte", icon: BarChart3 },
  { slug: "spec", label: "Spec", icon: FileCode2 },
];

const stepClass =
  "flex size-5 shrink-0 items-center justify-center rounded-full text-[11px] font-semibold tabular-nums";

function ProjectStageNav({
  projectId,
  reachedStages,
  currentStage,
}: {
  projectId: string;
  reachedStages: number[];
  // Etapa en curso del pipeline: las anteriores ya fueron aprobadas.
  currentStage: number;
}) {
  const pathname = usePathname();

  return (
    <nav
      aria-label="Etapas del proyecto"
      className="mx-auto flex max-w-5xl flex-wrap items-center gap-2 pb-1 pt-1 print:hidden"
    >
      <Link
        href={sourcesHref(projectId)}
        className={cn(
          itemClass,
          "border border-border bg-card text-muted-foreground shadow-card hover:-translate-y-px hover:border-border-strong hover:text-foreground"
        )}
      >
        <FolderOpen className="size-3.5 shrink-0" />
        Fuentes
      </Link>

      <ol className="flex max-w-full items-center gap-0.5 overflow-x-auto rounded-full border border-border bg-card/80 p-1 shadow-card backdrop-blur">
        {PROJECT_STAGES.map((stage) => {
          const href = `/proyectos/${projectId}/${stage.slug}`;
          const reached = stage.slug !== null && reachedStages.includes(stage.number);

          if (!reached) {
            return (
              <li key={stage.number}>
                <span
                  aria-disabled="true"
                  title={
                    stage.slug === null
                      ? "Disponible próximamente"
                      : "Completa la etapa anterior para desbloquearla"
                  }
                  className={cn(itemClass, "cursor-not-allowed text-muted-foreground/55")}
                >
                  <span className={cn(stepClass, "bg-secondary/70")}>
                    <Lock className="size-2.5" />
                  </span>
                  {stage.label}
                </span>
              </li>
            );
          }

          const active = pathname === href;
          const completed = stage.number < currentStage;
          return (
            <li key={stage.number}>
              <Link
                href={href}
                aria-current={active ? "step" : undefined}
                className={cn(
                  itemClass,
                  active
                    ? "bg-gradient-primary font-medium text-primary-foreground shadow-card"
                    : "text-foreground hover:bg-secondary"
                )}
              >
                <span
                  className={cn(
                    stepClass,
                    completed
                      ? "bg-success-bg text-success-fg"
                      : active
                        ? "bg-primary-foreground/15"
                        : "bg-secondary text-muted-foreground"
                  )}
                >
                  {completed ? <Check className="size-3" strokeWidth={3} /> : stage.number}
                </span>
                {stage.label}
              </Link>
            </li>
          );
        })}
      </ol>

      {currentStage > FINAL_STAGE &&
        FINAL_VIEWS.map(({ slug, label, icon: Icon }) => {
          const href = `/proyectos/${projectId}/${slug}`;
          return (
            <Link
              key={slug}
              href={href}
              aria-current={pathname.startsWith(href) ? "page" : undefined}
              className={cn(
                itemClass,
                pathname.startsWith(href)
                  ? "bg-gradient-primary font-medium text-primary-foreground shadow-card"
                  : "border border-border bg-card text-muted-foreground shadow-card hover:-translate-y-px hover:border-border-strong hover:text-foreground"
              )}
            >
              <Icon className="size-3.5 shrink-0" />
              {label}
            </Link>
          );
        })}
    </nav>
  );
}

export { ProjectStageNav };
