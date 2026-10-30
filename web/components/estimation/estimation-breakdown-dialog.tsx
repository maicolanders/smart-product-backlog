"use client";

import { Calculator, FlaskConical, Info } from "lucide-react";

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
import { StoryStatement } from "@/components/backlog/story-statement";
import { BreakdownSection as Section, FactorScale } from "@/components/pipeline/breakdown-parts";
import { anchorFor, formatNumber } from "@/lib/factor-rubric";
import { cn } from "@/lib/utils";
import type {
  ApiEstimation,
  ApiEstimationReference,
  ApiEstimationStory,
  ApiFactorRubric,
} from "@/lib/api/estimation";

export function rubricFor(reference: ApiEstimationReference, story: ApiEstimationStory) {
  return reference.rubrics[story.story_type ?? "Tradicional"];
}

function multiplierFor(reference: ApiEstimationReference, uncertainty: number) {
  return 1 + reference.uncertainty_step * (uncertainty - 1);
}

function FactorsSection({
  reference,
  rubric,
  estimation,
}: {
  reference: ApiEstimationReference;
  rubric: ApiFactorRubric[];
  estimation: ApiEstimation;
}) {
  const values = Object.fromEntries(estimation.factors.map((f) => [f.key, f]));
  return (
    <ul className="flex flex-col gap-4">
      {rubric.map((factor) => {
        const value = values[factor.key]?.value ?? null;
        const isUncertainty = factor.key === reference.uncertainty_factor;
        return (
          <li key={factor.key}>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="flex items-center gap-1.5 text-sm font-medium text-foreground">
                {factor.label}
                {isUncertainty && <Badge variant="outline">Modificador</Badge>}
              </span>
              {value === null ? (
                <Badge variant="warning">Sin valorar</Badge>
              ) : (
                <Badge variant="info" className="tabular-nums">
                  {value}/{reference.max_value}
                </Badge>
              )}
            </div>
            {value !== null && (
              <p className="mt-1 text-[13px] text-foreground">{anchorFor(factor, value)}</p>
            )}
            {values[factor.key]?.justification && (
              <p className="mt-1 border-l-2 border-border-strong pl-2 text-xs italic text-muted-foreground">
                Agente: {values[factor.key].justification}
              </p>
            )}
            <FactorScale rubric={factor} value={value} />
          </li>
        );
      })}
    </ul>
  );
}

function CalculationSection({
  reference,
  rubric,
  estimation,
}: {
  reference: ApiEstimationReference;
  rubric: ApiFactorRubric[];
  estimation: ApiEstimation;
}) {
  const values = Object.fromEntries(estimation.factors.map((f) => [f.key, f.value]));
  const missing = rubric.filter((f) => values[f.key] == null);
  const baseFactors = rubric.filter((f) => f.key !== reference.uncertainty_factor);
  const uncertainty = values[reference.uncertainty_factor] ?? null;

  if (missing.length > 0 || estimation.effort === null || uncertainty === null) {
    return (
      <Alert>
        No se puede calcular todavía: falta valorar{" "}
        {missing.map((f) => f.label).join(", ") || "algún factor"}. Responde las preguntas del
        agente o asigna el valor manualmente.
      </Alert>
    );
  }

  const base = baseFactors.reduce((sum, f) => sum + (values[f.key] ?? 0), 0);
  const multiplier = multiplierFor(reference, uncertainty);
  const step = formatNumber(reference.uncertainty_step);
  const stepPercent = Math.round(reference.uncertainty_step * 100);

  return (
    <div className="flex flex-col gap-3 text-sm">
      <div className="rounded-md bg-secondary/50 p-3 font-mono text-[13px] leading-relaxed text-foreground">
        <p>
          <span className="text-muted-foreground">base = </span>
          {baseFactors.map((f) => values[f.key]).join(" + ")} = <strong>{base}</strong>
        </p>
        <p>
          <span className="text-muted-foreground">multiplicador = </span>1 + {step} × ({uncertainty}{" "}
          − 1) = <strong>{formatNumber(multiplier)}</strong>
        </p>
        <p>
          <span className="text-muted-foreground">puntaje = </span>
          {base} × {formatNumber(multiplier)} = <strong>{formatNumber(estimation.effort)}</strong>
        </p>
      </div>

      <p className="text-[13px] text-muted-foreground">
        La <strong className="text-foreground">base</strong> suma{" "}
        {baseFactors.map((f) => f.label).join(", ")}: mide cuánto trabajo hay. La{" "}
        <strong className="text-foreground">incertidumbre</strong> no se suma como un factor más:
        multiplica la base, porque el riesgo de no saber si algo funcionará pesa más cuanto más
        grande es la tarea. Cada punto de incertidumbre por encima de 1 agrega un {stepPercent} % al
        esfuerzo.
      </p>

      <div className="overflow-x-auto">
        <table className="w-full text-center text-xs tabular-nums">
          <caption className="mb-1 text-left text-xs font-medium text-foreground">
            Multiplicador según la incertidumbre
          </caption>
          <tbody>
            <tr className="text-muted-foreground">
              <th className="py-1 pr-2 text-left font-normal">Incertidumbre</th>
              {[1, 2, 3, 4, 5].map((u) => (
                <td
                  key={u}
                  className={cn("py-1", u === uncertainty && "font-semibold text-foreground")}
                >
                  {u}
                </td>
              ))}
            </tr>
            <tr>
              <th className="py-1 pr-2 text-left font-normal text-muted-foreground">
                Multiplicador
              </th>
              {[1, 2, 3, 4, 5].map((u) => (
                <td
                  key={u}
                  className={cn(
                    "rounded-sm py-1",
                    u === uncertainty ? "bg-primary text-primary-foreground" : "text-foreground"
                  )}
                >
                  ×{formatNumber(multiplierFor(reference, u))}
                </td>
              ))}
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  );
}

function StoryPointsSection({
  reference,
  rubric,
  estimation,
}: {
  reference: ApiEstimationReference;
  rubric: ApiFactorRubric[];
  estimation: ApiEstimation;
}) {
  const effort = estimation.effort;
  const matchIndex =
    effort === null ? -1 : reference.bands.findIndex((band) => effort <= band.max_effort);
  const lastBand = reference.bands[reference.bands.length - 1];
  const maxedFactors = rubric.filter(
    (f) =>
      reference.spike_factors.includes(f.key) &&
      estimation.factors.find((e) => e.key === f.key)?.value === reference.max_value
  );

  return (
    <div className="flex flex-col gap-3">
      <table className="w-full text-sm tabular-nums">
        <thead>
          <tr className="text-left text-xs text-muted-foreground">
            <th className="pb-1 font-normal">Puntaje</th>
            <th className="pb-1 text-right font-normal">Story Points</th>
          </tr>
        </thead>
        <tbody>
          {reference.bands.map((band, i) => {
            const previous = reference.bands[i - 1];
            const active = i === matchIndex;
            return (
              <tr
                key={band.story_points}
                className={cn(
                  active ? "bg-primary/5 font-semibold text-foreground" : "text-muted-foreground"
                )}
              >
                <td
                  className={cn(
                    "px-2 py-1",
                    active && "rounded-l-sm border-y border-l border-primary"
                  )}
                >
                  {previous
                    ? `> ${formatNumber(previous.max_effort)} y ≤ ${formatNumber(band.max_effort)}`
                    : `≤ ${formatNumber(band.max_effort)}`}
                </td>
                <td
                  className={cn(
                    "px-2 py-1 text-right",
                    active && "rounded-r-sm border-y border-r border-primary"
                  )}
                >
                  {band.story_points} SP
                </td>
              </tr>
            );
          })}
          <tr
            className={cn(
              effort !== null && matchIndex === -1
                ? "bg-danger-bg font-semibold text-danger-fg"
                : "text-muted-foreground"
            )}
          >
            <td className="px-2 py-1">&gt; {formatNumber(lastBand.max_effort)}</td>
            <td className="px-2 py-1 text-right">Spike</td>
          </tr>
        </tbody>
      </table>

      {estimation.needs_spike && (
        <div className="flex gap-2 rounded-md bg-danger-bg/60 p-3 text-[13px] text-danger-fg">
          <FlaskConical className="mt-0.5 size-4 shrink-0" />
          <p>
            <strong>Se recomienda un spike</strong> (investigación acotada) antes de comprometer
            Story Points:{" "}
            {maxedFactors.length > 0
              ? `${maxedFactors.map((f) => f.label).join(" y ")} tiene${maxedFactors.length > 1 ? "n" : ""} el valor máximo (${reference.max_value}), así que no está claro si la HU es viable.`
              : `el puntaje supera ${formatNumber(lastBand.max_effort)}; conviene dividir la historia.`}
            {matchIndex !== -1 &&
              ` Por puntaje correspondería a ${reference.bands[matchIndex].story_points} SP.`}
          </p>
        </div>
      )}

      <p className="flex gap-1.5 text-xs text-muted-foreground">
        <Info className="mt-px size-3.5 shrink-0" />
        Tabla de calibración inicial. El puntaje es una medida preliminar de complejidad, no horas:
        los cortes se ajustarán comparándolos con las estimaciones reales del equipo.
      </p>
    </div>
  );
}

function EstimationBreakdownDialog({
  story,
  reference,
}: {
  story: ApiEstimationStory;
  reference: ApiEstimationReference;
}) {
  const estimation = story.estimation;
  if (!estimation) return null;
  const rubric = rubricFor(reference, story);

  return (
    <Dialog>
      <DialogTrigger asChild>
        <Button
          variant="ghost"
          size="sm"
          className="-ml-2 mt-2 text-muted-foreground hover:text-foreground"
        >
          <Calculator /> ¿Cómo se calculó?
        </Button>
      </DialogTrigger>
      <DialogContent>
        <DialogTitle>¿Cómo se calculó esta estimación?</DialogTitle>
        <DialogDescription asChild>
          <div>
            <StoryStatement story={story} />
            <div className="mt-2 flex flex-wrap gap-1.5">
              <Badge variant={story.story_type === "IA" ? "ia" : "tradicional"}>
                Rúbrica {story.story_type ?? "Tradicional"}
              </Badge>
              {estimation.confidence && (
                <Badge variant="outline">Confianza del agente: {estimation.confidence}</Badge>
              )}
              {estimation.adjusted_by_user && <Badge>Ajustada por el equipo</Badge>}
            </div>
          </div>
        </DialogDescription>

        <Section step={1} title="Valoración de cada factor (1 a 5)">
          <FactorsSection reference={reference} rubric={rubric} estimation={estimation} />
        </Section>
        <Section step={2} title="Cálculo del puntaje">
          <CalculationSection reference={reference} rubric={rubric} estimation={estimation} />
        </Section>
        <Section step={3} title="Conversión a Story Points">
          <StoryPointsSection reference={reference} rubric={rubric} estimation={estimation} />
        </Section>
      </DialogContent>
    </Dialog>
  );
}

export { EstimationBreakdownDialog };
