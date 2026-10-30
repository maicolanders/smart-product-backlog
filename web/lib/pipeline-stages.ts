import type { ApiPipelineStatus } from "@/lib/api/backlog";

export type ProjectStage = {
  number: number;
  label: string;
  // null: la etapa todavía no tiene vista construida.
  slug: string | null;
};

export const PROJECT_STAGES: ProjectStage[] = [
  { number: 1, label: "Generación de HU", slug: "backlog" },
  { number: 2, label: "Clasificación", slug: "clasificacion" },
  { number: 3, label: "Estimación", slug: "estimacion" },
  { number: 4, label: "Priorización", slug: "priorizacion" },
];

export function sourcesHref(projectId: string): string {
  return `/nuevo-proyecto?proyecto=${projectId}`;
}

// La etapa 1 se alcanza cuando la IA ya generó el backlog (deja de estar
// "pending"); las siguientes, cuando se aprueba la etapa anterior.
export function isStageReached(pipeline: ApiPipelineStatus, stageNumber: number): boolean {
  if (pipeline.current_stage > stageNumber) return true;
  if (pipeline.current_stage < stageNumber) return false;
  if (stageNumber > 1) return true;
  const first = pipeline.stages.find((stage) => stage.stage_number === 1);
  return first !== undefined && first.status !== "pending";
}

// Ruta de la etapa más avanzada a la que el proyecto ya llegó; si aún no hay
// backlog generado, la carga de fuentes.
export function furthestStageHref(projectId: string, pipeline: ApiPipelineStatus): string {
  const stage = PROJECT_STAGES.findLast(
    (candidate) => candidate.slug !== null && isStageReached(pipeline, candidate.number)
  );
  return stage ? `/proyectos/${projectId}/${stage.slug}` : sourcesHref(projectId);
}
