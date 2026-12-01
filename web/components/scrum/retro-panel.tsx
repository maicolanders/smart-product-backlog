"use client";

import { useState } from "react";
import { Plus, Trash2 } from "lucide-react";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { NotesCard } from "@/components/scrum/notes-card";
import { ScorePicker } from "@/components/scrum/score-picker";
import { useScrumAction } from "@/components/scrum/use-scrum-action";
import {
  HEALTH_LABELS,
  scrumApi,
  type ApiRetro,
  type ApiSprint,
  type RetroCategory,
} from "@/lib/api/scrum";
import { cn } from "@/lib/utils";

const CATEGORIES: { key: RetroCategory; title: string; placeholder: string }[] = [
  { key: "went_well", title: "Qué salió bien", placeholder: "Algo que repetir…" },
  { key: "to_improve", title: "Qué mejorar", placeholder: "Algo que cambiar…" },
  { key: "action", title: "Acciones", placeholder: "Compromiso concreto…" },
];

function RetroColumn({
  projectId,
  sprintId,
  retro,
  category,
}: {
  projectId: string;
  sprintId: string;
  retro: ApiRetro;
  category: (typeof CATEGORIES)[number];
}) {
  const [text, setText] = useState("");
  const [ownerId, setOwnerId] = useState("");
  const { run, pending, error } = useScrumAction();
  const items = retro.items.filter((item) => item.category === category.key);
  const isAction = category.key === "action";

  function add(event: React.FormEvent) {
    event.preventDefault();
    run(
      () =>
        scrumApi.addRetroItem(projectId, sprintId, {
          category: category.key,
          text,
          owner_id: isAction && ownerId ? ownerId : null,
        }),
      () => {
        setText("");
        setOwnerId("");
      }
    );
  }

  return (
    <Card className="flex flex-col bg-secondary/35 p-3">
      <h3 className="mb-2 text-sm font-semibold text-foreground">{category.title}</h3>
      <ul className="flex flex-col gap-2">
        {items.map((item) => (
          <li key={item.id} className="flex animate-fade-up items-start gap-2 rounded-md border border-border bg-card p-2.5 transition-all hover:border-border-strong hover:shadow-card">
            {isAction && (
              <input
                type="checkbox"
                aria-label="Acción cumplida"
                className="mt-0.5 size-4 accent-primary"
                checked={item.done}
                disabled={pending}
                onChange={(e) =>
                  run(() => scrumApi.updateRetroItem(projectId, sprintId, item.id, e.target.checked))
                }
              />
            )}
            <div className="min-w-0 flex-1">
              <p className={cn("text-[13px] text-foreground", item.done && "text-muted-foreground line-through")}>
                {item.text}
              </p>
              {item.owner_name && (
                <p className="text-xs text-muted-foreground">Responsable: {item.owner_name}</p>
              )}
            </div>
            <Button
              size="icon-sm"
              variant="ghost"
              aria-label="Eliminar"
              disabled={pending}
              onClick={() => run(() => scrumApi.deleteRetroItem(projectId, sprintId, item.id))}
            >
              <Trash2 />
            </Button>
          </li>
        ))}
      </ul>
      <form onSubmit={add} className="mt-2 flex flex-col gap-2">
        <Input
          aria-label={category.title}
          value={text}
          maxLength={1000}
          onChange={(e) => setText(e.target.value)}
          placeholder={category.placeholder}
          className="h-9 text-[13px]"
        />
        {isAction && (
          <Select
            aria-label="Responsable"
            className="h-9 text-[13px]"
            value={ownerId}
            onChange={(e) => setOwnerId(e.target.value)}
          >
            <option value="">Sin responsable</option>
            {retro.members.map((member) => (
              <option key={member.user_id} value={member.user_id}>
                {member.name}
              </option>
            ))}
          </Select>
        )}
        {error && <Alert>{error}</Alert>}
        <Button type="submit" size="sm" variant="secondary" disabled={pending || !text.trim()}>
          <Plus />
          Agregar
        </Button>
      </form>
    </Card>
  );
}

function HealthCheck({
  projectId,
  sprintId,
  retro,
}: {
  projectId: string;
  sprintId: string;
  retro: ApiRetro;
}) {
  const [scores, setScores] = useState<Record<string, number>>(retro.my_scores);
  const { run, pending, error } = useScrumAction();
  const complete = retro.dimensions.every((dimension) => scores[dimension]);

  return (
    <Card className="p-4 sm:p-5">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h3 className="text-sm font-semibold text-foreground">Health check del equipo</h3>
        <span className="text-xs text-muted-foreground">
          {retro.respondents} {retro.respondents === 1 ? "respuesta" : "respuestas"}
        </span>
      </div>
      <p className="mt-0.5 text-xs text-muted-foreground">
        Califica de 1 (muy mal) a 5 (muy bien). Tu respuesta es individual; el equipo ve el promedio.
      </p>
      <ul className="mt-3 flex flex-col gap-3">
        {retro.dimensions.map((dimension) => (
          <li key={dimension} className="flex flex-col gap-1.5 sm:flex-row sm:items-center sm:justify-between">
            <span className="text-[13px] text-foreground">
              {HEALTH_LABELS[dimension] ?? dimension}
              {retro.team_scores[dimension] !== undefined && (
                <span className="ml-2 text-xs tabular-nums text-muted-foreground">
                  Equipo: {retro.team_scores[dimension]}
                </span>
              )}
            </span>
            <ScorePicker
              label={HEALTH_LABELS[dimension] ?? dimension}
              value={scores[dimension] ?? null}
              onChange={(value) => setScores((current) => ({ ...current, [dimension]: value }))}
            />
          </li>
        ))}
      </ul>
      {error && <Alert className="mt-3">{error}</Alert>}
      <div className="mt-3 flex justify-end">
        <Button
          size="sm"
          disabled={pending || !complete}
          onClick={() => run(() => scrumApi.saveHealth(projectId, sprintId, scores))}
        >
          {pending ? "Guardando…" : "Guardar mi health check"}
        </Button>
      </div>
    </Card>
  );
}

// Retrospectiva: bien / mejorar / acciones, health check y notas.
function RetroPanel({
  projectId,
  sprint,
  retro,
}: {
  projectId: string;
  sprint: ApiSprint;
  retro: ApiRetro;
}) {
  if (sprint.status === "planned") {
    return <Alert variant="info">Inicia el sprint para registrar su retrospectiva.</Alert>;
  }
  return (
    <div className="flex flex-col gap-4">
      <div className="grid gap-3 md:grid-cols-3">
        {CATEGORIES.map((category) => (
          <RetroColumn
            key={category.key}
            projectId={projectId}
            sprintId={sprint.id}
            retro={retro}
            category={category}
          />
        ))}
      </div>
      <HealthCheck projectId={projectId} sprintId={sprint.id} retro={retro} />
      <NotesCard
        projectId={projectId}
        sprintId={sprint.id}
        type="retro"
        title="Notas de la Retro"
        placeholder="Conclusiones generales…"
        initial={retro.notes ?? ""}
      />
    </div>
  );
}

export { RetroPanel };
