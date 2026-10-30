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
import { BreakdownSection, FactorScale } from "@/components/pipeline/breakdown-parts";
import { anchorFor, formatNumber } from "@/lib/factor-rubric";
import type {
  ApiPrioritization,
  ApiPrioritizationReference,
  ApiPrioritizationStory,
  PrioritizationMethod,
} from "@/lib/api/prioritization";

export const moscowBadgeVariant = {
  Must: "danger",
  Should: "warning",
  Could: "info",
  "Won't": "default",
} as const;

function ValueSection({
  reference,
  prioritization,
}: {
  reference: ApiPrioritizationReference;
  prioritization: ApiPrioritization;
}) {
  const factors = Object.fromEntries(prioritization.factors.map((f) => [f.key, f]));
  const moscow = reference.moscow_categories.find((c) => c.key === prioritization.moscow);
  return (
    <ul className="flex flex-col gap-4">
      {reference.value_rubric.map((rubric) => {
        const value = factors[rubric.key]?.value ?? null;
        return (
          <li key={rubric.key}>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="text-sm font-medium text-foreground">{rubric.label}</span>
              {value === null ? (
                <Badge variant="warning">Sin valorar</Badge>
              ) : (
                <Badge variant="info" className="tabular-nums">
                  {value}/5
                </Badge>
              )}
            </div>
            {value !== null && (
              <p className="mt-1 text-[13px] text-foreground">{anchorFor(rubric, value)}</p>
            )}
            {factors[rubric.key]?.justification && (
              <p className="mt-1 border-l-2 border-border-strong pl-2 text-xs italic text-muted-foreground">
                Agente: {factors[rubric.key].justification}
              </p>
            )}
            <FactorScale rubric={rubric} value={value} />
          </li>
        );
      })}
      <li>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <span className="text-sm font-medium text-foreground">Categoría MoSCoW</span>
          {moscow ? (
            <Badge variant={moscowBadgeVariant[moscow.key]}>{moscow.label}</Badge>
          ) : (
            <Badge variant="warning">Sin categoría</Badge>
          )}
        </div>
        {moscow && <p className="mt-1 text-[13px] text-foreground">{moscow.description}</p>}
        {prioritization.moscow_justification && (
          <p className="mt-1 border-l-2 border-border-strong pl-2 text-xs italic text-muted-foreground">
            Agente: {prioritization.moscow_justification}
          </p>
        )}
      </li>
    </ul>
  );
}

function EffortSection({ story }: { story: ApiPrioritizationStory }) {
  if (story.job_size === null) {
    return <Alert>Esta HU no tiene una estimación completa en la etapa 3.</Alert>;
  }
  return story.needs_spike ? (
    <div className="flex gap-2 rounded-md bg-danger-bg/60 p-3 text-[13px] text-danger-fg">
      <FlaskConical className="mt-0.5 size-4 shrink-0" />
      <p>
        Es un <strong>spike</strong>: no tiene Story Points comprometidos. Para priorizarla se usa{" "}
        <strong>{story.job_size} SP</strong>, la banda que le corresponde por su puntaje de
        esfuerzo.
      </p>
    </div>
  ) : (
    <p className="text-sm text-foreground">
      <strong>{story.job_size} SP</strong>{" "}
      <span className="text-muted-foreground">según la estimación de la etapa 3.</span>
    </p>
  );
}

function formulaFor(
  method: PrioritizationMethod,
  values: Record<string, number | null>,
  reference: ApiPrioritizationReference,
  size: number
): string {
  const value = values[reference.business_value_factor];
  if (method !== "WSJF") return `${value} ÷ ${size}`;
  const sum = reference.value_rubric.map((r) => values[r.key]).join(" + ");
  return `(${sum}) ÷ ${size}`;
}

function CalculationSection({
  story,
  reference,
  prioritization,
  method,
}: {
  story: ApiPrioritizationStory;
  reference: ApiPrioritizationReference;
  prioritization: ApiPrioritization;
  method: PrioritizationMethod;
}) {
  const methodInfo = reference.methods.find((m) => m.key === method);
  const values = Object.fromEntries(prioritization.factors.map((f) => [f.key, f.value]));
  const moscow = reference.moscow_categories.find((c) => c.key === prioritization.moscow);

  return (
    <div className="flex flex-col gap-3 text-sm">
      {methodInfo && (
        <p className="text-[13px] text-muted-foreground">
          <strong className="text-foreground">{methodInfo.label}:</strong> {methodInfo.description}
        </p>
      )}
      {prioritization.score === null || story.job_size === null ? (
        <Alert>
          No se puede calcular con {methodInfo?.label ?? method}: faltan datos (
          {method === "WSJF"
            ? "valor, urgencia y reducción de riesgo"
            : method === "MoSCoW"
              ? "categoría MoSCoW y valor de negocio"
              : "valor de negocio"}
          , y el tamaño de la etapa 3). Complétalos o responde las preguntas del agente.
        </Alert>
      ) : (
        <div className="rounded-md bg-secondary/50 p-3 font-mono text-[13px] leading-relaxed text-foreground">
          {method === "MoSCoW" && (
            <p>
              <span className="text-muted-foreground">grupo = </span>
              <strong>{moscow?.label}</strong>
            </p>
          )}
          <p>
            <span className="text-muted-foreground">
              {method === "MoSCoW" ? "desempate = " : "puntaje = "}
            </span>
            {formulaFor(method, values, reference, story.job_size)} ={" "}
            <strong>{formatNumber(prioritization.score)}</strong>
          </p>
        </div>
      )}
      {methodInfo && <p className="text-xs text-muted-foreground">Fórmula: {methodInfo.formula}</p>}
    </div>
  );
}

function PositionSection({
  prioritization,
  total,
}: {
  prioritization: ApiPrioritization;
  total: number;
}) {
  return (
    <div className="flex flex-col gap-2">
      <p className="text-sm text-foreground">
        Posición <strong className="tabular-nums">#{prioritization.priority}</strong> de {total}.
      </p>
      <p className="flex gap-1.5 text-xs text-muted-foreground">
        <Info className="mt-px size-3.5 shrink-0" />
        {prioritization.adjusted_by_user
          ? "El equipo ajustó esta HU (sus datos o su posición). Cambiar el método o los datos de cualquier HU vuelve a calcular el orden y descarta los movimientos manuales."
          : "El orden es de mayor a menor puntaje. Las HU con datos incompletos quedan al final hasta que se completen."}
      </p>
    </div>
  );
}

function PriorityBreakdownDialog({
  story,
  reference,
  method,
  total,
}: {
  story: ApiPrioritizationStory;
  reference: ApiPrioritizationReference;
  method: PrioritizationMethod;
  total: number;
}) {
  const prioritization = story.prioritization;
  if (!prioritization) return null;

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
        <DialogTitle>¿Cómo se calculó esta prioridad?</DialogTitle>
        <DialogDescription asChild>
          <div>
            <StoryStatement story={story} />
            <div className="mt-2 flex flex-wrap gap-1.5">
              <Badge variant="outline">{story.epic_title}</Badge>
              {prioritization.confidence && (
                <Badge variant="outline">Confianza del agente: {prioritization.confidence}</Badge>
              )}
            </div>
          </div>
        </DialogDescription>

        <BreakdownSection step={1} title="Datos de valor (1 a 5) y categoría">
          <ValueSection reference={reference} prioritization={prioritization} />
        </BreakdownSection>
        <BreakdownSection step={2} title="Esfuerzo (tamaño del trabajo)">
          <EffortSection story={story} />
        </BreakdownSection>
        <BreakdownSection step={3} title="Cálculo con el método vigente">
          <CalculationSection
            story={story}
            reference={reference}
            prioritization={prioritization}
            method={method}
          />
        </BreakdownSection>
        <BreakdownSection step={4} title="Posición en el backlog">
          <PositionSection prioritization={prioritization} total={total} />
        </BreakdownSection>
      </DialogContent>
    </Dialog>
  );
}

export { PriorityBreakdownDialog };
