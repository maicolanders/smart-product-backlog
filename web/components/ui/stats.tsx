import type { ReactNode } from "react";

import type { LucideIcon } from "lucide-react";

import { AnimatedNumber } from "@/components/ui/animated-number";
import { Card } from "@/components/ui/card";
import { cn } from "@/lib/utils";

// Piezas de indicadores (KPI y distribuciones) compartidas por el backlog
// final, el reporte del proyecto y el dashboard.

const TILE_TONES = {
  default: "bg-secondary text-foreground",
  brand: "bg-brand-soft text-brand",
  success: "bg-success-bg text-success-fg",
  warning: "bg-warning-bg text-warning-fg",
  danger: "bg-danger-bg text-danger-fg",
  info: "bg-info-bg text-info-fg",
};

function StatTile({
  label,
  value,
  hint,
  icon: Icon,
  tone = "default",
}: {
  label: string;
  value: number | string;
  hint?: string;
  icon?: LucideIcon;
  tone?: keyof typeof TILE_TONES;
}) {
  return (
    <Card interactive className="group relative overflow-hidden p-4">
      <span className="pointer-events-none absolute inset-x-0 top-0 h-0.5 origin-left scale-x-0 bg-brand transition-transform duration-500 group-hover:scale-x-100" />
      <div className="flex items-start justify-between gap-2">
        <p className="text-xs font-medium text-muted-foreground">{label}</p>
        {Icon && (
          <span
            className={cn(
              "flex size-7 shrink-0 items-center justify-center rounded-md transition-transform duration-300 group-hover:scale-110",
              TILE_TONES[tone]
            )}
          >
            <Icon className="size-3.5" />
          </span>
        )}
      </div>
      <p className="mt-1 font-display text-2xl tabular-nums text-foreground">
        {typeof value === "number" ? <AnimatedNumber value={value} /> : value}
      </p>
      {hint && <p className="mt-0.5 text-xs text-muted-foreground">{hint}</p>}
    </Card>
  );
}

// Barra de proporción con su etiqueta y valor; el total da el 100 %.
function ShareBar({
  label,
  value,
  total,
  barClass,
}: {
  label: string;
  value: number;
  total: number;
  barClass: string;
}) {
  const percent = total > 0 ? Math.round((value / total) * 100) : 0;
  return (
    <li className="group flex flex-col gap-1">
      <div className="flex items-baseline justify-between gap-2 text-[13px]">
        <span className="min-w-0 truncate text-foreground transition-colors group-hover:text-brand">{label}</span>
        <span className="shrink-0 tabular-nums text-muted-foreground">
          {value} · {percent}%
        </span>
      </div>
      <div className="h-2 overflow-hidden rounded-full bg-secondary">
        <div
          className={cn(
            "h-full origin-left animate-grow-x rounded-full transition-[filter] group-hover:brightness-110",
            barClass
          )}
          style={{ width: `${percent}%` }}
        />
      </div>
    </li>
  );
}

function DistributionCard({
  title,
  children,
}: {
  title: string;
  children: ReactNode;
}) {
  return (
    <Card interactive className="p-4">
      <h3 className="text-sm font-semibold text-foreground">{title}</h3>
      <ul className="mt-3 flex flex-col gap-3">{children}</ul>
    </Card>
  );
}

// Serie de barras verticales en CSS (por día o por sprint), sin librería de
// gráficas. `reference` dibuja una línea guía (p. ej. la ideal del burndown).
function BarSeries({
  points,
  barClass = "bg-primary/80",
  reference,
  emptyText = "Aún no hay datos.",
}: {
  points: { label: string; value: number; reference?: number }[];
  barClass?: string;
  reference?: string;
  emptyText?: string;
}) {
  if (points.length === 0) {
    return <p className="py-6 text-center text-xs text-muted-foreground">{emptyText}</p>;
  }
  const max = Math.max(1, ...points.map((p) => Math.max(p.value, p.reference ?? 0)));
  return (
    <div>
      <div className="flex h-32 items-end gap-1" role="img" aria-label="Gráfico de barras">
        {points.map((point, index) => (
          <div
            key={point.label}
            className="group relative flex h-full min-w-0 flex-1 flex-col justify-end"
            title={`${point.label}: ${point.value}`}
          >
            <span className="pointer-events-none absolute -top-1 left-1/2 z-10 -translate-x-1/2 -translate-y-full whitespace-nowrap rounded-md bg-foreground px-1.5 py-0.5 text-[10px] font-medium tabular-nums text-background opacity-0 shadow-float transition-opacity group-hover:opacity-100">
              {point.value}
            </span>
            {point.reference !== undefined && (
              <span
                className="absolute inset-x-0 border-t border-dashed border-muted-foreground/60"
                style={{ bottom: `${(point.reference / max) * 100}%` }}
              />
            )}
            <div
              className={cn(
                "w-full origin-bottom animate-grow-y rounded-t-sm transition-[filter,opacity] group-hover:brightness-125",
                barClass
              )}
              style={{
                height: `${(point.value / max) * 100}%`,
                minHeight: point.value ? 2 : 0,
                animationDelay: `${Math.min(index, 20) * 25}ms`,
              }}
            />
          </div>
        ))}
      </div>
      <div className="mt-1 flex gap-1 text-[10px] text-muted-foreground">
        {points.map((point, index) => (
          <span key={point.label} className="min-w-0 flex-1 truncate text-center">
            {points.length <= 10 || index % Math.ceil(points.length / 7) === 0 ? point.label : ""}
          </span>
        ))}
      </div>
      {reference && (
        <p className="mt-1 text-[11px] text-muted-foreground">
          <span className="mr-1 inline-block w-4 border-t border-dashed border-muted-foreground/60 align-middle" />
          {reference}
        </p>
      )}
    </div>
  );
}

export { BarSeries, DistributionCard, ShareBar, StatTile };
