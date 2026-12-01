"use client";

import { useState } from "react";
import { Bug, Check, X } from "lucide-react";

import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { NotesCard } from "@/components/scrum/notes-card";
import { useScrumAction } from "@/components/scrum/use-scrum-action";
import {
  scrumApi,
  scrumStoryTitle,
  type ApiDefect,
  type ApiSprintBoard,
  type DefectSeverity,
} from "@/lib/api/scrum";

const SEVERITY_VARIANT: Record<DefectSeverity, "default" | "warning" | "danger"> = {
  baja: "default",
  media: "warning",
  alta: "danger",
};

function DefectForm({ projectId, board }: { projectId: string; board: ApiSprintBoard }) {
  const [title, setTitle] = useState("");
  const [severity, setSeverity] = useState<DefectSeverity>("media");
  const [storyId, setStoryId] = useState("");
  const [escaped, setEscaped] = useState(false);
  const { run, pending, error } = useScrumAction();

  function submit(event: React.FormEvent) {
    event.preventDefault();
    run(
      () =>
        scrumApi.createDefect(projectId, board.sprint.id, {
          title,
          severity,
          escaped,
          story_id: storyId || null,
        }),
      () => {
        setTitle("");
        setStoryId("");
        setEscaped(false);
      }
    );
  }

  return (
    <form onSubmit={submit} className="flex flex-col gap-3 border-t border-border/60 p-4 sm:p-5">
      <div className="flex flex-col gap-1.5">
        <Label htmlFor="defect-title">Nuevo defecto</Label>
        <Input
          id="defect-title"
          value={title}
          maxLength={500}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Describe el defecto encontrado"
        />
      </div>
      <div className="grid gap-3 sm:grid-cols-[1fr_2fr]">
        <Select
          aria-label="Severidad"
          value={severity}
          onChange={(e) => setSeverity(e.target.value as DefectSeverity)}
        >
          <option value="baja">Severidad baja</option>
          <option value="media">Severidad media</option>
          <option value="alta">Severidad alta</option>
        </Select>
        <Select aria-label="HU relacionada" value={storyId} onChange={(e) => setStoryId(e.target.value)}>
          <option value="">Sin HU relacionada</option>
          {board.items
            .filter((item) => item.story)
            .map((item) => (
              <option key={item.id} value={item.story!.id}>
                {scrumStoryTitle(item.story)}
              </option>
            ))}
        </Select>
      </div>
      <label className="flex items-center gap-2 text-[13px] text-foreground">
        <input
          type="checkbox"
          className="size-4 accent-primary"
          checked={escaped}
          onChange={(e) => setEscaped(e.target.checked)}
        />
        Escapó a producción
      </label>
      {error && <Alert>{error}</Alert>}
      <div className="flex justify-end">
        <Button type="submit" size="sm" disabled={pending || !title.trim()}>
          <Bug />
          Registrar defecto
        </Button>
      </div>
    </form>
  );
}

// Sprint Review: aceptación de lo terminado, notas y defectos del sprint.
function ReviewPanel({
  projectId,
  board,
  defects,
}: {
  projectId: string;
  board: ApiSprintBoard;
  defects: ApiDefect[];
}) {
  const { run, pending, error } = useScrumAction();
  const active = board.sprint.status === "active";
  const done = board.items.filter((item) => item.board_status === "done");
  const started = board.sprint.status !== "planned";

  return (
    <div className="flex flex-col gap-4">
      <Card className="overflow-hidden">
        <div className="bg-secondary/35 px-4 py-2.5 text-sm font-semibold text-foreground sm:px-5">
          HU terminadas ({done.length})
        </div>
        {error && <Alert className="m-4">{error}</Alert>}
        {done.length === 0 ? (
          <p className="p-5 text-center text-sm text-muted-foreground">
            Aún no hay HU en Hecho para revisar.
          </p>
        ) : (
          <ul className="divide-y divide-border/60">
            {done.map((item) => (
              <li key={item.id} className="flex flex-col gap-2 px-4 py-3 sm:flex-row sm:items-center sm:px-5">
                <div className="min-w-0 flex-1">
                  <p className="text-[13px] text-foreground">{scrumStoryTitle(item.story)}</p>
                  <p className="text-xs text-muted-foreground">
                    {item.story_points} SP · {item.story?.assignee_name ?? "Sin responsable"}
                  </p>
                </div>
                {active ? (
                  <div className="flex shrink-0 gap-2">
                    {(["accepted", "rejected"] as const).map((result) => {
                      const selected = item.review_result === result;
                      return (
                        <Button
                          key={result}
                          size="sm"
                          disabled={pending}
                          variant={selected ? (result === "accepted" ? "default" : "destructive") : "outline"}
                          onClick={() =>
                            run(() =>
                              scrumApi.updateItem(
                                projectId,
                                board.sprint.id,
                                item.id,
                                selected ? { clear_review: true } : { review_result: result }
                              )
                            )
                          }
                        >
                          {result === "accepted" ? <Check /> : <X />}
                          {result === "accepted" ? "Aceptar" : "Rechazar"}
                        </Button>
                      );
                    })}
                  </div>
                ) : (
                  item.review_result && (
                    <Badge variant={item.review_result === "accepted" ? "success" : "danger"}>
                      {item.review_result === "accepted" ? "Aceptada" : "Rechazada"}
                    </Badge>
                  )
                )}
              </li>
            ))}
          </ul>
        )}
      </Card>

      {started && (
        <NotesCard
          projectId={projectId}
          sprintId={board.sprint.id}
          type="review"
          title="Notas de la Review"
          placeholder="Feedback de stakeholders, cambios solicitados…"
          initial={board.notes.review ?? ""}
        />
      )}

      <Card className="overflow-hidden">
        <div className="bg-secondary/35 px-4 py-2.5 text-sm font-semibold text-foreground sm:px-5">
          Defectos ({defects.length})
        </div>
        {defects.length > 0 && (
          <ul className="divide-y divide-border/60">
            {defects.map((defect) => (
              <li key={defect.id} className="flex flex-wrap items-center gap-2 px-4 py-2.5 sm:px-5">
                <span
                  className={
                    defect.resolved_at
                      ? "min-w-0 flex-1 text-[13px] text-muted-foreground line-through"
                      : "min-w-0 flex-1 text-[13px] text-foreground"
                  }
                >
                  {defect.title}
                </span>
                <Badge variant={SEVERITY_VARIANT[defect.severity]}>{defect.severity}</Badge>
                {defect.escaped && <Badge variant="danger">Escapado</Badge>}
                <Button
                  size="sm"
                  variant="ghost"
                  disabled={pending}
                  onClick={() =>
                    run(() =>
                      scrumApi.updateDefect(projectId, defect.id, { resolved: !defect.resolved_at })
                    )
                  }
                >
                  {defect.resolved_at ? "Reabrir" : "Resolver"}
                </Button>
              </li>
            ))}
          </ul>
        )}
        {started ? (
          <DefectForm projectId={projectId} board={board} />
        ) : (
          <p className="p-5 text-center text-sm text-muted-foreground">
            Inicia el sprint para registrar defectos.
          </p>
        )}
      </Card>
    </div>
  );
}

export { ReviewPanel };
