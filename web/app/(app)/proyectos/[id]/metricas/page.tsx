import type { Metadata } from "next";

import { FileSpreadsheet } from "lucide-react";

import { Button } from "@/components/ui/button";
import { PageHeader } from "@/components/ui/page-header";
import { PrintButton } from "@/components/reporte/print-button";
import { MetricsDashboard } from "@/components/scrum/metrics-dashboard";
import { requireFinalBacklog } from "@/lib/api/pipeline.server";
import { scrumMetricsExportHref } from "@/lib/api/scrum";
import { getScrumMetrics } from "@/lib/api/scrum.server";

export const metadata: Metadata = {
  title: "Métricas del equipo — ReQubo",
};

type PageProps = { params: Promise<{ id: string }> };

export default async function ScrumMetricsPage({ params }: PageProps) {
  const { id } = await params;
  await requireFinalBacklog(id);
  const metrics = await getScrumMetrics(id);
  const hasData = metrics.sprints.some((s) => s.status !== "planned");
  const generated = new Date().toLocaleDateString("es-CO", { dateStyle: "long" });

  return (
    <div className="mx-auto flex max-w-5xl flex-col gap-6 py-6 print:max-w-none print:py-0">
      {/* Solo en el PDF: identifica el proyecto y la fecha del corte. */}
      <p className="hidden border-b border-border pb-2 text-xs text-muted-foreground print:block">
        ReQubo · {metrics.project_name} · Generado el {generated}
      </p>
      <PageHeader
        eyebrow="Seguimiento"
        title="Métricas del equipo"
        description={
          metrics.current_sprint_number
            ? `Avance, flujo, calidad y salud del equipo. Sprint de referencia: ${metrics.current_sprint_number}.`
            : "Avance, flujo, calidad y salud del equipo."
        }
        actions={
          hasData && (
            <div className="flex flex-wrap gap-2 print:hidden">
              <Button asChild variant="outline">
                <a href={scrumMetricsExportHref(id)} download>
                  <FileSpreadsheet />
                  Exportar CSV
                </a>
              </Button>
              <PrintButton label="Exportar PDF" />
            </div>
          )
        }
      />
      <MetricsDashboard projectId={id} metrics={metrics} />
    </div>
  );
}
