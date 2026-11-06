import type { Metadata } from "next";

import { ProjectReport } from "@/components/reporte/project-report";
import { getProjectReport } from "@/lib/api/insights.server";
import { requireFinalBacklog } from "@/lib/api/pipeline.server";

export const metadata: Metadata = {
  title: "Reporte del proyecto — ReQubo",
};

const DEFAULT_VELOCITY = 20;
const DEFAULT_SPRINT_WEEKS = 2;

type PageProps = {
  params: Promise<{ id: string }>;
  searchParams: Promise<{ velocidad?: string; semanas?: string }>;
};

function clamp(raw: string | undefined, fallback: number, max: number): number {
  const value = Number.parseInt(raw ?? "", 10);
  return Number.isFinite(value) && value >= 1 ? Math.min(value, max) : fallback;
}

export default async function ProjectReportPage({ params, searchParams }: PageProps) {
  const { id } = await params;
  const query = await searchParams;
  await requireFinalBacklog(id);

  const velocity = clamp(query.velocidad, DEFAULT_VELOCITY, 500);
  const sprintWeeks = clamp(query.semanas, DEFAULT_SPRINT_WEEKS, 8);
  const report = await getProjectReport(id, velocity, sprintWeeks);
  return <ProjectReport projectId={id} report={report} />;
}
