"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { AlertTriangle } from "lucide-react";

import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { ScorePicker } from "@/components/scrum/score-picker";
import { useScrumAction } from "@/components/scrum/use-scrum-action";
import { MOODS, scrumApi, type ApiDaily, type ApiDailyEntry, type ApiSprint } from "@/lib/api/scrum";

function DailyForm({
  projectId,
  sprintId,
  date,
  mine,
}: {
  projectId: string;
  sprintId: string;
  date: string;
  mine: ApiDailyEntry | undefined;
}) {
  const [yesterday, setYesterday] = useState(mine?.yesterday ?? "");
  const [today, setToday] = useState(mine?.today ?? "");
  const [blockers, setBlockers] = useState(mine?.blockers ?? "");
  const [mood, setMood] = useState<number | null>(mine?.mood ?? null);
  const [saved, setSaved] = useState(false);
  const { run, pending, error } = useScrumAction();

  function submit(event: React.FormEvent) {
    event.preventDefault();
    if (mood === null) return;
    setSaved(false);
    run(
      () => scrumApi.saveDaily(projectId, sprintId, { date, yesterday, today, blockers, mood }),
      () => setSaved(true)
    );
  }

  return (
    <Card className="p-4 sm:p-5">
      <h3 className="text-sm font-semibold text-foreground">Mi Daily</h3>
      <form onSubmit={submit} className="mt-3 flex flex-col gap-3">
        {(
          [
            ["daily-yesterday", "¿Qué hice ayer?", yesterday, setYesterday],
            ["daily-today", "¿Qué haré hoy?", today, setToday],
            ["daily-blockers", "Bloqueos o impedimentos", blockers, setBlockers],
          ] as const
        ).map(([id, label, value, setValue]) => (
          <div key={id} className="flex flex-col gap-1.5">
            <Label htmlFor={id}>{label}</Label>
            <Textarea
              id={id}
              value={value}
              maxLength={2000}
              onChange={(e) => setValue(e.target.value)}
              className="min-h-16"
            />
          </div>
        ))}
        <div className="flex flex-col gap-1.5">
          <Label>¿Cómo te sientes hoy?</Label>
          <ScorePicker value={mood} onChange={setMood} label="Ánimo" faces />
        </div>
        {error && <Alert>{error}</Alert>}
        {saved && !error && <Alert variant="success">Daily guardada.</Alert>}
        <div className="flex justify-end">
          <Button type="submit" disabled={pending || mood === null}>
            {pending ? "Guardando…" : mine ? "Actualizar" : "Guardar Daily"}
          </Button>
        </div>
      </form>
    </Card>
  );
}

// Daily del día: mi registro y lo que reportó el resto del equipo.
function DailyPanel({
  projectId,
  sprint,
  daily,
  currentUserId,
}: {
  projectId: string;
  sprint: ApiSprint;
  daily: ApiDaily;
  currentUserId: string;
}) {
  const router = useRouter();
  const mine = daily.entries.find((entry) => entry.user_id === currentUserId);
  const others = daily.entries.filter((entry) => entry.user_id !== currentUserId);
  const todayIso = new Date().toISOString().slice(0, 10);

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-end gap-3">
        <div className="flex flex-col gap-1.5">
          <Label htmlFor="daily-date">Fecha</Label>
          <Input
            id="daily-date"
            type="date"
            className="w-44"
            value={daily.date}
            min={sprint.start_date}
            max={todayIso}
            onChange={(e) =>
              e.target.value && router.push(`?vista=daily&fecha=${e.target.value}`)
            }
          />
        </div>
        {daily.missing.length > 0 && (
          <p className="pb-2 text-xs text-muted-foreground">
            Sin registrar: {daily.missing.map((member) => member.name).join(", ")}
          </p>
        )}
      </div>

      {sprint.status === "active" ? (
        <DailyForm
          key={`${daily.date}-${mine?.mood ?? "new"}`}
          projectId={projectId}
          sprintId={sprint.id}
          date={daily.date}
          mine={mine}
        />
      ) : (
        <Alert variant="info">La Daily solo se registra mientras el sprint está en curso.</Alert>
      )}

      <Card className="overflow-hidden">
        <div className="bg-secondary/35 px-4 py-2.5 text-sm font-semibold text-foreground sm:px-5">
          Equipo ({daily.entries.length})
        </div>
        {daily.entries.length === 0 ? (
          <p className="p-5 text-center text-sm text-muted-foreground">
            Nadie ha registrado la Daily de este día.
          </p>
        ) : (
          <ul className="divide-y divide-border/60">
            {[...(mine ? [mine] : []), ...others].map((entry) => (
              <li key={entry.user_id} className="px-4 py-3 sm:px-5">
                <div className="flex items-center gap-2">
                  <span className="text-sm font-medium text-foreground">{entry.user_name}</span>
                  <span title={MOODS[entry.mood - 1]?.label}>{MOODS[entry.mood - 1]?.emoji}</span>
                  {entry.blockers && (
                    <Badge variant="danger" className="ml-auto">
                      <AlertTriangle />
                      Bloqueado
                    </Badge>
                  )}
                </div>
                <dl className="mt-1 grid gap-1 text-[13px] sm:grid-cols-2">
                  <div>
                    <dt className="text-xs text-muted-foreground">Ayer</dt>
                    <dd className="whitespace-pre-line text-foreground">{entry.yesterday ?? "—"}</dd>
                  </div>
                  <div>
                    <dt className="text-xs text-muted-foreground">Hoy</dt>
                    <dd className="whitespace-pre-line text-foreground">{entry.today ?? "—"}</dd>
                  </div>
                </dl>
                {entry.blockers && (
                  <p className="mt-1.5 rounded-sm bg-danger-bg px-2.5 py-1.5 text-[13px] text-danger-fg">
                    {entry.blockers}
                  </p>
                )}
              </li>
            ))}
          </ul>
        )}
      </Card>
    </div>
  );
}

export { DailyPanel };
