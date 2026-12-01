import Link from "next/link";
import {
  AlertTriangle,
  ArrowDown,
  ArrowUp,
  Bug,
  CheckCheck,
  Clock,
  Gauge,
  Layers,
  Smile,
  Target,
  Timer,
  TrendingUp,
} from "lucide-react";

import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { BarSeries, DistributionCard, ShareBar, StatTile } from "@/components/ui/stats";
import {
  BOARD_COLUMNS,
  HEALTH_LABELS,
  MOODS,
  formatDay,
  scrumStoryTitle,
  type ApiScrumMetrics,
} from "@/lib/api/scrum";

type Metrics = ApiScrumMetrics;

function show(value: number | null, suffix = ""): string {
  return value === null ? "—" : `${value}${suffix}`;
}

function moodLabel(value: number | null): string {
  if (value === null) return "—";
  return `${MOODS[Math.round(value) - 1]?.emoji ?? ""} ${value}`;
}

function Delta({ current, previous }: { current: number | null; previous: number | null }) {
  if (current === null || previous === null || current === previous) return null;
  const up = current > previous;
  const Icon = up ? ArrowUp : ArrowDown;
  return (
    <span className={up ? "text-success-fg" : "text-danger-fg"} title={`Antes: ${previous}`}>
      <Icon className="inline size-3" />
      {Math.abs(Math.round((current - previous) * 10) / 10)}
    </span>
  );
}

function Section({ title, hint, children }: { title: string; hint?: string; children: React.ReactNode }) {
  return (
    <section className="flex flex-col gap-3">
      <div>
        <h2 className="font-display text-xl text-foreground">{title}</h2>
        {hint && <p className="text-xs text-muted-foreground">{hint}</p>}
      </div>
      {children}
    </section>
  );
}

function ActiveSprintSection({ active }: { active: NonNullable<Metrics["active"]> }) {
  const days = active.burndown.length;
  const span =
    (new Date(active.end_date).getTime() - new Date(active.start_date).getTime()) / 86400000 + 1;
  const burndown = active.burndown.map((point, index) => ({
    label: formatDay(point.day),
    value: point.value,
    reference: Math.max(0, Math.round(active.total_points * (1 - (index + 1) / span) * 10) / 10),
  }));

  return (
    <Section
      title={`Avance del Sprint ${active.number}`}
      hint={active.goal ?? `${formatDay(active.start_date)} – ${formatDay(active.end_date)}`}
    >
      {active.overdue && (
        <Alert variant="warning">La fecha de fin ya pasó y el sprint sigue abierto.</Alert>
      )}
      {!active.overdue && active.progress_percent + 15 < active.elapsed_percent && (
        <Alert variant="warning">
          El avance ({active.progress_percent}%) va por detrás del tiempo transcurrido (
          {active.elapsed_percent}%): riesgo de retraso.
        </Alert>
      )}
      <div className="grid gap-3 md:grid-cols-2">
        <DistributionCard title="Avance vs. tiempo">
          <ShareBar
            label={`SP en Hecho (${active.done_points}/${active.total_points})`}
            value={active.done_points}
            total={active.total_points}
            barClass="bg-success-fg"
          />
          <ShareBar
            label={`Tiempo transcurrido (${days} de ${span} días)`}
            value={active.elapsed_percent}
            total={100}
            barClass="bg-info-fg"
          />
          {BOARD_COLUMNS.map((column) => (
            <li key={column.status} className="flex justify-between text-[13px]">
              <span className="text-muted-foreground">{column.label}</span>
              <span className="tabular-nums text-foreground">{active.status_counts[column.status] ?? 0} HU</span>
            </li>
          ))}
        </DistributionCard>
        <Card className="p-4">
          <h3 className="text-sm font-semibold text-foreground">Burndown (SP pendientes)</h3>
          <div className="mt-3">
            <BarSeries points={burndown} reference="Ritmo ideal" />
          </div>
        </Card>
        <Card className="p-4">
          <h3 className="text-sm font-semibold text-foreground">WIP diario (HU en curso)</h3>
          <div className="mt-3">
            <BarSeries
              barClass="bg-warning-fg/80"
              points={active.wip_trend.map((p) => ({ label: formatDay(p.day), value: p.value }))}
            />
          </div>
        </Card>
        <Card className="overflow-hidden">
          <div className="px-4 pt-4">
            <h3 className="text-sm font-semibold text-foreground">Retrasos y bloqueos</h3>
          </div>
          {active.aging.length === 0 && active.blockers.length === 0 ? (
            <p className="p-4 text-xs text-muted-foreground">Sin HU estancadas ni bloqueos reportados.</p>
          ) : (
            <ul className="mt-2 divide-y divide-border/60">
              {active.aging.map((aging, index) => (
                <li key={`a-${index}`} className="flex items-start gap-2 px-4 py-2 text-[13px]">
                  <Clock className="mt-0.5 size-3.5 shrink-0 text-warning-fg" />
                  <span className="min-w-0 flex-1 text-foreground">{scrumStoryTitle(aging.story)}</span>
                  <Badge variant="warning">{aging.days} días</Badge>
                </li>
              ))}
              {active.blockers.slice(0, 8).map((blocker, index) => (
                <li key={`b-${index}`} className="flex items-start gap-2 px-4 py-2 text-[13px]">
                  <AlertTriangle className="mt-0.5 size-3.5 shrink-0 text-danger-fg" />
                  <span className="min-w-0 flex-1 text-foreground">
                    {blocker.text}
                    <span className="block text-xs text-muted-foreground">
                      {blocker.user_name} · {formatDay(blocker.day)}
                    </span>
                  </span>
                </li>
              ))}
            </ul>
          )}
        </Card>
      </div>
    </Section>
  );
}

function MembersSection({ members }: { members: Metrics["members"] }) {
  const columns: { label: string; value: (m: Metrics["members"][number]) => string }[] = [
    { label: "HU", value: (m) => `${m.completed_stories}/${m.assigned_stories}` },
    { label: "SP hechos", value: (m) => `${m.completed_points}/${m.assigned_points}` },
    { label: "WIP", value: (m) => `${m.wip}` },
    { label: "Cycle time", value: (m) => show(m.avg_cycle_days, " d") },
    { label: "Bloqueos", value: (m) => `${m.blockers}` },
    { label: "Dailies", value: (m) => `${m.dailies}` },
    { label: "Ánimo", value: (m) => moodLabel(m.avg_mood) },
  ];
  return (
    <Section title="Integrantes" hint="Datos del sprint actual por responsable de la HU.">
      <Card className="overflow-hidden">
        <table className="hidden w-full text-[13px] md:table">
          <thead className="bg-secondary/40 text-[11px] uppercase tracking-wide text-muted-foreground">
            <tr>
              <th className="px-4 py-2 text-left font-semibold">Integrante</th>
              {columns.map((c) => (
                <th key={c.label} className="px-3 py-2 text-right font-semibold">{c.label}</th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-border/60">
            {members.map((m) => (
              <tr key={m.user_id}>
                <td className="px-4 py-2.5 text-foreground">{m.name}</td>
                {columns.map((c) => (
                  <td key={c.label} className="px-3 py-2.5 text-right tabular-nums text-foreground">{c.value(m)}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
        <ul className="divide-y divide-border/60 md:hidden">
          {members.map((m) => (
            <li key={m.user_id} className="px-4 py-3">
              <p className="text-sm font-medium text-foreground">{m.name}</p>
              <dl className="mt-1 grid grid-cols-3 gap-x-3 gap-y-1 text-xs">
                {columns.map((c) => (
                  <div key={c.label}>
                    <dt className="text-muted-foreground">{c.label}</dt>
                    <dd className="tabular-nums text-foreground">{c.value(m)}</dd>
                  </div>
                ))}
              </dl>
            </li>
          ))}
        </ul>
      </Card>
    </Section>
  );
}

function MetricsDashboard({ projectId, metrics }: { projectId: string; metrics: Metrics }) {
  const { flow, velocity, quality, team, active } = metrics;
  const closed = metrics.sprints.filter((s) => s.status === "closed");

  if (metrics.sprints.every((s) => s.status === "planned")) {
    return (
      <Card className="p-8 text-center text-sm text-muted-foreground">
        Las métricas aparecen cuando inicias el primer sprint.{" "}
        <Link href={`/proyectos/${projectId}/scrum`} className="text-foreground underline">
          Ir a Sprints
        </Link>
      </Card>
    );
  }

  return (
    <div className="flex flex-col gap-8">
      <div className="stagger grid grid-cols-2 gap-3 sm:grid-cols-4">
        <StatTile icon={Target} tone="brand" label="Avance sprint" value={active ? `${active.progress_percent}%` : "—"} hint={active ? `Tiempo: ${active.elapsed_percent}%` : "Sin sprint en curso"} />
        <StatTile icon={Gauge} tone="info" label="Velocidad" value={show(velocity.average, " SP")} hint={`Cumplimiento: ${show(velocity.say_do_percent, "%")}`} />
        <StatTile icon={Timer} tone="default" label="Cycle time" value={show(flow.avg_cycle_days, " d")} hint={`Mediana: ${show(flow.median_cycle_days, " d")}`} />
        <StatTile icon={TrendingUp} tone="success" label="Throughput" value={show(flow.avg_throughput)} hint="HU completadas por sprint" />
        <StatTile icon={Layers} tone="warning" label="WIP actual" value={flow.wip} hint="En progreso + en revisión" />
        <StatTile icon={CheckCheck} tone="success" label="Aceptación" value={show(quality.acceptance_percent, "%")} hint={`${quality.accepted} aceptadas · ${quality.rejected} rechazadas`} />
        <StatTile icon={Bug} tone="danger" label="Defectos" value={quality.defects} hint={`${quality.escaped_defects} escapados · ${quality.open_defects} abiertos`} />
        <StatTile icon={Smile} tone="brand" label="Ánimo" value={moodLabel(team.avg_mood)} hint={team.previous_mood !== null ? `Sprint anterior: ${team.previous_mood}` : "Promedio de las Daily"} />
      </div>

      {active && <ActiveSprintSection active={active} />}

      <Section title="Velocidad y entrega" hint="SP completados por sprint; la línea marca lo comprometido.">
        <div className="grid gap-3 md:grid-cols-2">
          <Card className="p-4">
            <h3 className="text-sm font-semibold text-foreground">Velocidad por sprint</h3>
            <div className="mt-3">
              <BarSeries
                barClass="bg-success-fg/80"
                reference="Comprometido"
                emptyText="Cierra un sprint para ver la velocidad."
                points={closed.map((s) => ({ label: `S${s.number}`, value: s.completed_points, reference: s.committed_points }))}
              />
            </div>
          </Card>
          <Card className="p-4">
            <h3 className="text-sm font-semibold text-foreground">Throughput por sprint (HU)</h3>
            <div className="mt-3">
              <BarSeries
                emptyText="Cierra un sprint para ver el throughput."
                points={closed.map((s) => ({ label: `S${s.number}`, value: s.completed_stories }))}
              />
            </div>
          </Card>
        </div>
      </Section>

      <Section title="Calidad" hint="Resultado de las Review, defectos y arrastre entre sprints.">
        <div className="grid gap-3 md:grid-cols-2">
          <DistributionCard title="Review de HU terminadas">
            <ShareBar label="Aceptadas" value={quality.accepted} total={quality.accepted + quality.rejected} barClass="bg-success-fg" />
            <ShareBar label="Rechazadas" value={quality.rejected} total={quality.accepted + quality.rejected} barClass="bg-danger-fg" />
          </DistributionCard>
          <DistributionCard title="Por sprint">
            {metrics.sprints.filter((s) => s.status !== "planned").map((s) => (
              <li key={s.id} className="flex flex-wrap justify-between gap-2 text-[13px]">
                <span className="text-foreground">Sprint {s.number}</span>
                <span className="tabular-nums text-muted-foreground">
                  {s.defects} defectos · {s.escaped_defects} escapados · {s.carry_over_stories} arrastre
                </span>
              </li>
            ))}
            <li className="text-xs text-muted-foreground">
              Tasa de arrastre global: {show(quality.carry_over_percent, "%")}
            </li>
          </DistributionCard>
        </div>
      </Section>

      <Section title="Salud del equipo" hint="Último health check de la Retro frente al anterior (escala 1-5).">
        <div className="grid gap-3 md:grid-cols-2">
          <DistributionCard title="Health check">
            {team.health.map((h) => (
              <li key={h.dimension} className="flex flex-col gap-1">
                <div className="flex items-baseline justify-between gap-2 text-[13px]">
                  <span className="text-foreground">{HEALTH_LABELS[h.dimension] ?? h.dimension}</span>
                  <span className="flex gap-2 tabular-nums text-muted-foreground">
                    <Delta current={h.current} previous={h.previous} />
                    {show(h.current)}
                  </span>
                </div>
                <div className="h-2 overflow-hidden rounded-full bg-secondary">
                  <div
                    className={(h.current ?? 0) < 3 ? "h-full rounded-full bg-danger-fg" : "h-full rounded-full bg-success-fg"}
                    style={{ width: `${((h.current ?? 0) / 5) * 100}%` }}
                  />
                </div>
              </li>
            ))}
          </DistributionCard>
          <Card className="p-4">
            <h3 className="text-sm font-semibold text-foreground">Ánimo promedio por sprint</h3>
            <div className="mt-3">
              <BarSeries
                barClass="bg-info-fg/80"
                emptyText="Registra la Daily para medir el ánimo."
                points={metrics.sprints.filter((s) => s.avg_mood !== null).map((s) => ({ label: `S${s.number}`, value: s.avg_mood ?? 0 }))}
              />
            </div>
          </Card>
        </div>
      </Section>

      {metrics.members.length > 0 && <MembersSection members={metrics.members} />}
    </div>
  );
}

export { MetricsDashboard };
