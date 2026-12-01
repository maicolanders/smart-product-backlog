import Link from "next/link";
import { ArrowRight } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { SprintStatusActions } from "@/components/scrum/sprint-status-actions";
import {
  SPRINT_STATUS_LABEL,
  formatDay,
  type ApiSprintSummary,
  type SprintStatus,
} from "@/lib/api/scrum";

const STATUS_VARIANT: Record<SprintStatus, "default" | "info" | "success"> = {
  planned: "default",
  active: "info",
  closed: "success",
};

function SprintList({
  projectId,
  sprints,
}: {
  projectId: string;
  sprints: ApiSprintSummary[];
}) {
  if (sprints.length === 0) {
    return (
      <Card className="p-8 text-center text-sm text-muted-foreground">
        Aún no hay sprints. Planifica el primero con las HU del backlog final.
      </Card>
    );
  }

  return (
    <Card className="overflow-hidden">
      <ul className="stagger divide-y divide-border/60">
        {[...sprints].reverse().map((sprint) => {
          const points = sprint.status === "planned" ? sprint.planned_points : sprint.committed_points;
          return (
            <li key={sprint.id} className="flex flex-col gap-3 p-4 transition-colors hover:bg-secondary/30 sm:flex-row sm:items-center sm:p-5">
              <Link
                href={`/proyectos/${projectId}/scrum/${sprint.id}`}
                className="group min-w-0 flex-1"
              >
                <div className="flex flex-wrap items-center gap-2">
                  <span className="font-display text-lg text-foreground">Sprint {sprint.number}</span>
                  <Badge variant={STATUS_VARIANT[sprint.status]}>
                    {SPRINT_STATUS_LABEL[sprint.status]}
                  </Badge>
                  <ArrowRight className="size-4 text-muted-foreground transition-transform group-hover:translate-x-0.5" />
                </div>
                {sprint.goal && (
                  <p className="mt-0.5 text-[13px] text-foreground">{sprint.goal}</p>
                )}
                <p className="mt-1 text-xs tabular-nums text-muted-foreground">
                  {formatDay(sprint.start_date)} – {formatDay(sprint.end_date)} ·{" "}
                  {sprint.completed_points}/{points} SP completados
                  {sprint.carry_over_stories > 0 &&
                    ` · ${sprint.carry_over_stories} HU de arrastre`}
                </p>
              </Link>
              <SprintStatusActions projectId={projectId} sprint={sprint} />
            </li>
          );
        })}
      </ul>
    </Card>
  );
}

export { SprintList };
