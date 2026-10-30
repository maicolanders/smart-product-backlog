"use client";

import { MessageCircleQuestion } from "lucide-react";

import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { cn } from "@/lib/utils";
import { anchorFor, factorValues } from "@/lib/factor-rubric";
import type {
  ApiEstimationFactor,
  ApiEstimationQuestion,
  ApiFactorRubric,
} from "@/lib/api/estimation";

// Piezas comunes de las etapas en que el agente valora factores de 1 a 5 y
// hace preguntas previas (estimación y priorización).

function FactorList({
  factors,
  rubric,
}: {
  factors: ApiEstimationFactor[];
  rubric: ApiFactorRubric[];
}) {
  return (
    <dl className="mt-3 grid gap-x-4 gap-y-2 sm:grid-cols-2">
      {factors.map((factor) => (
        <div key={factor.key} className="min-w-0">
          <dt className="flex items-center justify-between gap-2 text-xs font-medium text-foreground">
            {rubric.find((r) => r.key === factor.key)?.label ?? factor.key}
            <span
              className={cn(
                "tabular-nums",
                factor.value === null ? "text-warning-fg" : "text-muted-foreground"
              )}
            >
              {factor.value === null ? "Sin valorar" : `${factor.value}/5`}
            </span>
          </dt>
          {factor.justification && (
            <dd className="mt-0.5 text-xs text-muted-foreground">{factor.justification}</dd>
          )}
        </div>
      ))}
    </dl>
  );
}

function FactorPicker({
  factor,
  rubric,
  value,
  onChange,
}: {
  factor: ApiEstimationFactor;
  rubric: ApiFactorRubric | undefined;
  value: number | null;
  onChange: (value: number | null) => void;
}) {
  const label = rubric?.label ?? factor.key;
  const anchor = rubric ? anchorFor(rubric, value) : null;
  return (
    <div className="flex flex-col gap-1">
      <Label className="text-xs">{label}</Label>
      <div
        role="radiogroup"
        aria-label={label}
        className="grid grid-cols-6 gap-1 rounded-sm border border-input bg-card p-1"
      >
        {[null, ...factorValues].map((option) => {
          const selected = value === option;
          return (
            <button
              key={option ?? "none"}
              type="button"
              role="radio"
              aria-checked={selected}
              title={
                option === null
                  ? "Sin valorar"
                  : rubric
                    ? (anchorFor(rubric, option) ?? undefined)
                    : undefined
              }
              onClick={() => onChange(option)}
              className={cn(
                "flex h-8 cursor-pointer items-center justify-center rounded-[6px] text-[13px] font-medium tabular-nums outline-none transition-colors focus-visible:ring-2 focus-visible:ring-ring",
                selected
                  ? "bg-primary text-primary-foreground"
                  : "text-muted-foreground hover:bg-secondary"
              )}
            >
              {option ?? "?"}
            </button>
          );
        })}
      </div>
      {anchor && <p className="text-xs font-medium text-foreground">{anchor}</p>}
      {factor.justification && (
        <p className="text-xs text-muted-foreground">Agente: {factor.justification}</p>
      )}
    </div>
  );
}

function PendingQuestions({ questions }: { questions: ApiEstimationQuestion[] }) {
  const pending = questions.filter((q) => !q.answer);
  if (pending.length === 0) return null;
  return (
    <ul className="mt-3 flex flex-col gap-1 rounded-md bg-warning-bg/60 px-3 py-2">
      {pending.map((q) => (
        <li key={q.question} className="flex gap-2 text-xs text-warning-fg">
          <MessageCircleQuestion className="mt-px size-3.5 shrink-0" />
          {q.question}
        </li>
      ))}
    </ul>
  );
}

function QuestionAnswers({
  idPrefix,
  questions,
  answers,
  onChange,
}: {
  idPrefix: string;
  questions: ApiEstimationQuestion[];
  answers: string[];
  onChange: (answers: string[]) => void;
}) {
  if (questions.length === 0) return null;
  return (
    <div className="mt-4 flex flex-col gap-3">
      <h4 className="text-xs font-semibold text-foreground">Preguntas del agente</h4>
      {questions.map((q, i) => (
        <div key={q.question} className="flex flex-col gap-1">
          <Label htmlFor={`${idPrefix}-q${i}`} className="text-xs font-normal">
            {q.question}
          </Label>
          <Textarea
            id={`${idPrefix}-q${i}`}
            value={answers[i] ?? ""}
            onChange={(e) => onChange(answers.map((a, j) => (j === i ? e.target.value : a)))}
            className="min-h-14 text-sm"
            placeholder="Respuesta del equipo..."
          />
        </div>
      ))}
    </div>
  );
}

export { FactorList, FactorPicker, PendingQuestions, QuestionAnswers };
