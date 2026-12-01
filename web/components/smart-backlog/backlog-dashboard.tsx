import { FileJson, FileSpreadsheet, FlaskConical, Gauge, Layers, ListChecks } from "lucide-react";

import { Button } from "@/components/ui/button";
import { DistributionCard, ShareBar, StatTile } from "@/components/ui/stats";
import { MOSCOW_ORDER, moscowBarClass } from "@/lib/moscow";
import {
  smartBacklogExportHref,
  type ApiSmartBacklog,
  type ExportFormat,
} from "@/lib/api/smart-backlog";

const EXPORTS: {
  format: ExportFormat;
  label: string;
  icon: typeof FileJson;
}[] = [
  { format: "csv", label: "Exportar CSV", icon: FileSpreadsheet },
  { format: "json", label: "Exportar JSON", icon: FileJson },
];

// Dashboard del backlog final: indicadores, distribuciones y exportación.
function BacklogDashboard({
  backlog,
  title = "Dashboard",
}: {
  backlog: ApiSmartBacklog;
  title?: string;
}) {
  const { summary } = backlog;
  const ia = summary.stories_by_type.IA ?? 0;
  const tradicional = summary.stories_by_type.Tradicional ?? 0;

  return (
    <section aria-labelledby="dashboard-title" className="flex flex-col gap-3">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <h2
          id="dashboard-title"
          className="font-display text-xl text-foreground"
        >
          {title}
        </h2>
        {backlog.approved && (
          <div className="flex gap-2">
            {EXPORTS.map(({ format, label, icon: Icon }) => (
              <Button
                key={format}
                asChild
                variant="outline"
                className="flex-1 sm:flex-none"
              >
                <a
                  href={smartBacklogExportHref(backlog.project_id, format)}
                  download
                >
                  <Icon />
                  {label}
                </a>
              </Button>
            ))}
          </div>
        )}
      </div>

      <div className="stagger grid grid-cols-2 gap-3 lg:grid-cols-4">
        <StatTile label="Épicas" value={summary.total_epics} icon={Layers} tone="info" />
        <StatTile label="Historias" value={summary.total_stories} icon={ListChecks} tone="brand" />
        <StatTile label="Story Points" value={summary.total_story_points} icon={Gauge} tone="success" />
        <StatTile
          icon={FlaskConical}
          tone="warning"
          label="Spikes"
          value={summary.spikes}
          hint="Requieren investigación"
        />
      </div>

      <div className="grid gap-3 md:grid-cols-3">
        <DistributionCard title="Tipo de historia">
          <ShareBar
            label={`IA · ${summary.story_points_by_type.IA ?? 0} SP`}
            value={ia}
            total={summary.total_stories}
            barClass="bg-accent-ia-fg"
          />
          <ShareBar
            label={`Tradicional · ${summary.story_points_by_type.Tradicional ?? 0} SP`}
            value={tradicional}
            total={summary.total_stories}
            barClass="bg-accent-trad-fg"
          />
        </DistributionCard>

        <DistributionCard title="MoSCoW">
          {MOSCOW_ORDER.map((category) => (
            <ShareBar
              key={category}
              label={category}
              value={summary.stories_by_moscow[category] ?? 0}
              total={summary.total_stories}
              barClass={moscowBarClass[category]}
            />
          ))}
        </DistributionCard>

        <DistributionCard title="Story Points por épica">
          {backlog.epics.map((epic) => (
            <ShareBar
              key={epic.id}
              label={epic.title}
              value={epic.story_points}
              total={summary.total_story_points}
              barClass="bg-primary"
            />
          ))}
        </DistributionCard>
      </div>
    </section>
  );
}

export { BacklogDashboard };
