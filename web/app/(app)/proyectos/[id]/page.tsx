import { redirect } from "next/navigation";

import { getProjectPipeline } from "@/lib/api/pipeline.server";
import { furthestStageHref } from "@/lib/pipeline-stages";

type PageProps = {
  params: Promise<{ id: string }>;
};

// Abrir un proyecto lleva a la etapa más avanzada que ya alcanzó; desde ahí
// la navegación de etapas permite moverse a cualquiera de las anteriores.
export default async function ProjectPage({ params }: PageProps) {
  const { id } = await params;
  redirect(furthestStageHref(id, await getProjectPipeline(id)));
}
