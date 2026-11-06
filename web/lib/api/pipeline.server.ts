import "server-only";

import { cache } from "react";
import { notFound, redirect } from "next/navigation";

import type { ApiPipelineStatus } from "@/lib/api/backlog";
import { API_INTERNAL_URL } from "@/lib/auth/cookie";
import { getSessionToken } from "@/lib/auth/require-token";
import { FINAL_STAGE, isStageReached } from "@/lib/pipeline-stages";

// `cache` evita pedir el pipeline dos veces en el mismo render (layout + página).
export const getProjectPipeline = cache(
  async (projectId: string): Promise<ApiPipelineStatus> => {
    const token = await getSessionToken();
    if (!token) redirect("/login");

    const response = await fetch(
      `${API_INTERNAL_URL}/api/v1/projects/${projectId}/pipeline`,
      {
        headers: { Authorization: `Bearer ${token}` },
        cache: "no-store",
      }
    );
    if (response.status === 401) redirect("/login");
    if (!response.ok) notFound();
    return (await response.json()) as ApiPipelineStatus;
  }
);

// Guard de las páginas de etapa: si el proyecto aún no llegó a esa etapa,
// devuelve al usuario a la etapa más avanzada que sí tiene disponible.
export async function requireStageReached(
  projectId: string,
  stageNumber: number
): Promise<void> {
  const pipeline = await getProjectPipeline(projectId);
  if (!isStageReached(pipeline, stageNumber)) redirect(`/proyectos/${projectId}`);
}

// Guard de las vistas construidas sobre el backlog final (reporte, spec):
// mientras no tenga aprobación final, lleva a la etapa 5.
export async function requireFinalBacklog(projectId: string): Promise<void> {
  const pipeline = await getProjectPipeline(projectId);
  if (pipeline.current_stage <= FINAL_STAGE) redirect(`/proyectos/${projectId}`);
}
