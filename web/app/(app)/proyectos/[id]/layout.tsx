import type { ReactNode } from "react";

import { ProjectStageNav } from "@/components/proyectos/project-stage-nav";
import { getProjectPipeline } from "@/lib/api/pipeline.server";
import { PROJECT_STAGES, isStageReached } from "@/lib/pipeline-stages";

type ProjectLayoutProps = {
  children: ReactNode;
  params: Promise<{ id: string }>;
};

export default async function ProjectLayout({ children, params }: ProjectLayoutProps) {
  const { id } = await params;
  const pipeline = await getProjectPipeline(id);
  const reachedStages = PROJECT_STAGES.filter((stage) =>
    isStageReached(pipeline, stage.number)
  ).map((stage) => stage.number);

  return (
    <>
      <ProjectStageNav
        projectId={id}
        reachedStages={reachedStages}
        currentStage={pipeline.current_stage}
      />
      {children}
    </>
  );
}
