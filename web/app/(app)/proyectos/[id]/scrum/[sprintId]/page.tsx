import type { Metadata } from "next";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { PageHeader } from "@/components/ui/page-header";
import { DailyPanel } from "@/components/scrum/daily-panel";
import { NotesCard } from "@/components/scrum/notes-card";
import { RetroPanel } from "@/components/scrum/retro-panel";
import { ReviewPanel } from "@/components/scrum/review-panel";
import { SprintBoard } from "@/components/scrum/sprint-board";
import { SprintStatusActions } from "@/components/scrum/sprint-status-actions";
import { requireFinalBacklog } from "@/lib/api/pipeline.server";
import { SPRINT_STATUS_LABEL, formatDay } from "@/lib/api/scrum";
import { getDaily, getRetro, getSprintBoard, listDefects } from "@/lib/api/scrum.server";
import { getSessionUser } from "@/lib/auth/get-session-user";
import { cn } from "@/lib/utils";

export const metadata: Metadata = {
  title: "Sprint — ReQubo",
};

const VIEWS = [
  { key: "tablero", label: "Tablero" },
  { key: "daily", label: "Daily" },
  { key: "review", label: "Review" },
  { key: "retro", label: "Retro" },
] as const;
type View = (typeof VIEWS)[number]["key"];

type PageProps = {
  params: Promise<{ id: string; sprintId: string }>;
  searchParams: Promise<{ vista?: string; fecha?: string }>;
};

export default async function SprintPage({ params, searchParams }: PageProps) {
  const { id, sprintId } = await params;
  const query = await searchParams;
  await requireFinalBacklog(id);

  const view: View = VIEWS.some((v) => v.key === query.vista) ? (query.vista as View) : "tablero";
  const fecha = query.fecha && /^\d{4}-\d{2}-\d{2}$/.test(query.fecha) ? query.fecha : undefined;
  const board = await getSprintBoard(id, sprintId);
  const { sprint } = board;
  const donePoints = board.items
    .filter((item) => item.board_status === "done")
    .reduce((sum, item) => sum + item.story_points, 0);
  const totalPoints = board.items.reduce((sum, item) => sum + item.story_points, 0);

  return (
    <div className="mx-auto flex max-w-5xl flex-col gap-5 py-6">
      <Link
        href={`/proyectos/${id}/scrum`}
        className="flex w-fit items-center gap-1.5 text-[13px] text-muted-foreground hover:text-foreground"
      >
        <ArrowLeft className="size-3.5" />
        Sprints
      </Link>
      <PageHeader
        eyebrow={`${formatDay(sprint.start_date)} – ${formatDay(sprint.end_date)}`}
        title={`Sprint ${sprint.number}`}
        description={sprint.goal ?? "Sin objetivo definido"}
        actions={
          <SprintStatusActions
            projectId={id}
            sprint={sprint}
            afterDeleteHref={`/proyectos/${id}/scrum`}
          />
        }
      >
        <Badge variant={sprint.status === "active" ? "info" : "default"}>
          {SPRINT_STATUS_LABEL[sprint.status]}
        </Badge>
        <Badge variant="outline" className="tabular-nums">
          {donePoints}/{totalPoints} SP en Hecho
        </Badge>
      </PageHeader>

      <nav
        aria-label="Ceremonias del sprint"
        className="flex w-fit gap-0.5 overflow-x-auto rounded-full border border-border bg-card p-1 shadow-card"
      >
        {VIEWS.map((v) => (
          <Link
            key={v.key}
            href={`?vista=${v.key}`}
            aria-current={view === v.key ? "page" : undefined}
            className={cn(
              "flex h-8 shrink-0 items-center rounded-full px-4 text-[13px] transition-colors",
              view === v.key
                ? "bg-primary font-medium text-primary-foreground"
                : "text-foreground hover:bg-secondary"
            )}
          >
            {v.label}
          </Link>
        ))}
      </nav>

      {view === "tablero" && (
        <>
          <SprintBoard projectId={id} board={board} />
          <NotesCard
            projectId={id}
            sprintId={sprint.id}
            type="planning"
            title="Notas del Planning"
            placeholder="Acuerdos, riesgos, dependencias…"
            initial={board.notes.planning ?? ""}
          />
        </>
      )}
      {view === "daily" && (
        <DailyPanel
          projectId={id}
          sprint={sprint}
          daily={await getDaily(id, sprintId, fecha)}
          currentUserId={(await getSessionUser())?.id ?? ""}
        />
      )}
      {view === "review" && (
        <ReviewPanel projectId={id} board={board} defects={await listDefects(id, sprintId)} />
      )}
      {view === "retro" && (
        <RetroPanel projectId={id} sprint={sprint} retro={await getRetro(id, sprintId)} />
      )}
    </div>
  );
}
