"use client";

import { useState } from "react";
import { CalendarPlus, RotateCcw } from "lucide-react";

import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { useScrumAction } from "@/components/scrum/use-scrum-action";
import { scrumApi, scrumStoryTitle, type ApiScrumOverview } from "@/lib/api/scrum";
import { cn } from "@/lib/utils";

function isoDate(date: Date): string {
  return date.toISOString().slice(0, 10);
}

// Sprint Planning: objetivo, fechas y selección de HU frente a la capacidad.
function PlanSprintDialog({
  projectId,
  overview,
}: {
  projectId: string;
  overview: ApiScrumOverview;
}) {
  const [open, setOpen] = useState(false);
  const [goal, setGoal] = useState("");
  const [notes, setNotes] = useState("");
  const [startDate, setStartDate] = useState(() => isoDate(new Date()));
  const [endDate, setEndDate] = useState(() =>
    isoDate(new Date(Date.now() + 13 * 24 * 60 * 60 * 1000))
  );
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const { run, pending, error } = useScrumAction();

  const capacity = overview.suggested_capacity;
  const selectedPoints = overview.available
    .filter(({ story }) => selected.has(story.id))
    .reduce((sum, { story }) => sum + story.story_points, 0);

  function toggle(id: string) {
    setSelected((current) => {
      const next = new Set(current);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  function submit(event: React.FormEvent) {
    event.preventDefault();
    run(
      () =>
        scrumApi.createSprint(projectId, {
          goal,
          notes,
          start_date: startDate,
          end_date: endDate,
          story_ids: [...selected],
        }),
      () => {
        setOpen(false);
        setSelected(new Set());
        setGoal("");
        setNotes("");
      }
    );
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button disabled={overview.available.length === 0}>
          <CalendarPlus />
          Planificar sprint
        </Button>
      </DialogTrigger>
      <DialogContent>
        <DialogTitle>Sprint Planning</DialogTitle>
        <DialogDescription>
          Define el objetivo y elige las HU que el equipo se compromete a terminar.
        </DialogDescription>

        <form onSubmit={submit} className="mt-4 flex flex-col gap-4">
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="sprint-goal">Objetivo del sprint</Label>
            <Input
              id="sprint-goal"
              value={goal}
              maxLength={500}
              onChange={(e) => setGoal(e.target.value)}
              placeholder="Ej. Usuarios pueden registrarse y entrar"
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div className="flex flex-col gap-1.5">
              <Label htmlFor="sprint-start">Inicio</Label>
              <Input
                id="sprint-start"
                type="date"
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
                required
              />
            </div>
            <div className="flex flex-col gap-1.5">
              <Label htmlFor="sprint-end">Fin</Label>
              <Input
                id="sprint-end"
                type="date"
                value={endDate}
                min={startDate}
                onChange={(e) => setEndDate(e.target.value)}
                required
              />
            </div>
          </div>

          <div>
            <div className="flex flex-wrap items-baseline justify-between gap-2">
              <Label>HU del sprint</Label>
              <span
                className={cn(
                  "text-xs tabular-nums",
                  selectedPoints > capacity ? "text-danger-fg" : "text-muted-foreground"
                )}
              >
                {selectedPoints} / {capacity} SP de capacidad sugerida
              </span>
            </div>
            <ul className="mt-2 max-h-72 divide-y divide-border/60 overflow-y-auto rounded-sm border border-border">
              {overview.available.map(({ story, carried_over }) => (
                <li key={story.id}>
                  <label className="flex cursor-pointer items-start gap-3 px-3 py-2.5 hover:bg-secondary/40">
                    <input
                      type="checkbox"
                      className="mt-1 size-4 accent-primary"
                      checked={selected.has(story.id)}
                      onChange={() => toggle(story.id)}
                    />
                    <span className="min-w-0 flex-1">
                      <span className="block text-[13px] text-foreground">
                        {scrumStoryTitle(story)}
                      </span>
                      <span className="text-xs text-muted-foreground">
                        P{story.priority ?? "—"} · {story.epic_title}
                      </span>
                    </span>
                    <span className="flex shrink-0 flex-col items-end gap-1">
                      <Badge variant="info" className="tabular-nums">
                        {story.story_points} SP
                      </Badge>
                      {carried_over && (
                        <Badge variant="warning" title="Viene de un sprint anterior">
                          <RotateCcw />
                          Arrastre
                        </Badge>
                      )}
                    </span>
                  </label>
                </li>
              ))}
            </ul>
            {selectedPoints > capacity && (
              <p className="mt-1.5 text-xs text-danger-fg">
                El compromiso supera la velocidad del equipo: considera quitar alguna HU.
              </p>
            )}
          </div>

          <div className="flex flex-col gap-1.5">
            <Label htmlFor="sprint-notes">Notas del Planning (opcional)</Label>
            <Textarea
              id="sprint-notes"
              value={notes}
              maxLength={5000}
              onChange={(e) => setNotes(e.target.value)}
              className="min-h-20"
              placeholder="Acuerdos, riesgos, dependencias…"
            />
          </div>

          {error && <Alert>{error}</Alert>}
          <div className="flex justify-end gap-2">
            <Button type="button" variant="ghost" onClick={() => setOpen(false)}>
              Cancelar
            </Button>
            <Button type="submit" disabled={pending || selected.size === 0}>
              {pending ? "Guardando…" : `Crear sprint (${selected.size} HU)`}
            </Button>
          </div>
        </form>
      </DialogContent>
    </Dialog>
  );
}

export { PlanSprintDialog };
