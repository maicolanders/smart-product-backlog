import type { Metadata } from "next";

import { PageHeader } from "@/components/ui/page-header";
import { PlanSprintDialog } from "@/components/scrum/plan-sprint-dialog";
import { SprintList } from "@/components/scrum/sprint-list";
import { requireFinalBacklog } from "@/lib/api/pipeline.server";
import { getScrumOverview } from "@/lib/api/scrum.server";

export const metadata: Metadata = {
  title: "Scrum — ReQubo",
};

type PageProps = { params: Promise<{ id: string }> };

export default async function ScrumPage({ params }: PageProps) {
  const { id } = await params;
  await requireFinalBacklog(id);
  const overview = await getScrumOverview(id);

  return (
    <div className="mx-auto flex max-w-4xl flex-col gap-6 py-6">
      <PageHeader
        eyebrow="Ejecución"
        title="Sprints"
        description={`Planifica, ejecuta y cierra sprints con el backlog final. ${overview.available.length} HU disponibles para planificar.`}
        actions={<PlanSprintDialog projectId={id} overview={overview} />}
      />
      <SprintList projectId={id} sprints={overview.sprints} />
    </div>
  );
}
