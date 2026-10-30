"use client";

import type { ReactNode } from "react";

import { cn } from "@/lib/utils";
import type { ApiFactorRubric } from "@/lib/api/estimation";

// Piezas de los modales «¿Cómo se calculó?» (etapas 3 y 4).

function BreakdownSection({
  step,
  title,
  children,
}: {
  step: number;
  title: string;
  children: ReactNode;
}) {
  return (
    <section className="mt-5 border-t border-border pt-4">
      <h3 className="flex items-center gap-2 text-sm font-semibold text-foreground">
        <span className="flex size-5 items-center justify-center rounded-full bg-secondary text-[11px] tabular-nums">
          {step}
        </span>
        {title}
      </h3>
      <div className="mt-3">{children}</div>
    </section>
  );
}

function FactorScale({ rubric, value }: { rubric: ApiFactorRubric; value: number | null }) {
  const anchors = [
    { at: 1, text: rubric.low },
    { at: 3, text: rubric.mid },
    { at: 5, text: rubric.high },
  ];
  return (
    <ol className="mt-2 grid gap-1 sm:grid-cols-3">
      {anchors.map((anchor) => {
        const exact = value === anchor.at;
        // Un 2 o un 4 queda entre dos anclas: se marcan ambas.
        const near = value !== null && Math.abs(value - anchor.at) === 1;
        return (
          <li
            key={anchor.at}
            className={cn(
              "rounded-sm border px-2 py-1.5 text-[11px] leading-snug",
              exact
                ? "border-primary bg-primary/5 text-foreground"
                : near
                  ? "border-border-strong text-foreground"
                  : "border-border text-muted-foreground"
            )}
          >
            <span className="font-semibold tabular-nums">{anchor.at}</span> · {anchor.text}
          </li>
        );
      })}
    </ol>
  );
}

export { BreakdownSection, FactorScale };
