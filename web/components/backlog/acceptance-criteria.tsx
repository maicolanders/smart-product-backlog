"use client";

import { Check, ChevronRight, ListChecks, Plus, X } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

// Plegable (abierto por defecto) para que una lista larga de historias se
// pueda recorrer rápido sin perder los criterios de vista.
function AcceptanceCriteriaList({ criteria }: { criteria: string[] }) {
  if (criteria.length === 0) {
    return (
      <p className="mt-2 inline-flex items-center gap-1.5 text-xs text-muted-foreground/80">
        <ListChecks className="size-3.5" />
        Sin criterios de aceptación
      </p>
    );
  }
  return (
    <details open className="group mt-2">
      <summary className="inline-flex cursor-pointer list-none items-center gap-1 rounded-full text-xs font-medium text-muted-foreground outline-none hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring [&::-webkit-details-marker]:hidden">
        <ChevronRight className="size-3.5 transition-transform group-open:rotate-90" />
        {criteria.length} criterio{criteria.length === 1 ? "" : "s"} de aceptación
      </summary>
      <ul className="mt-1.5 flex flex-col gap-1 pl-1">
        {criteria.map((criterion, index) => (
          <li key={index} className="flex items-start gap-2 text-[13px] text-foreground/85">
            <span className="mt-0.5 flex size-4 shrink-0 items-center justify-center rounded-full bg-success-bg">
              <Check className="size-2.5 text-success-fg" strokeWidth={3} />
            </span>
            {criterion}
          </li>
        ))}
      </ul>
    </details>
  );
}

function AcceptanceCriteriaEditor({
  value,
  onChange,
}: {
  value: string[];
  onChange: (criteria: string[]) => void;
}) {
  return (
    <div className="flex flex-col gap-1.5">
      <Label className="text-xs">Criterios de aceptación</Label>
      {value.map((criterion, index) => (
        <div key={index} className="flex items-center gap-1.5">
          <span className="flex size-6 shrink-0 items-center justify-center rounded-full bg-secondary text-[11px] font-medium tabular-nums text-muted-foreground">
            {index + 1}
          </span>
          <Input
            value={criterion}
            onChange={(e) =>
              onChange(value.map((item, i) => (i === index ? e.target.value : item)))
            }
            placeholder="Condición verificable para dar la historia por terminada"
            aria-label={`Criterio de aceptación ${index + 1}`}
            className="h-9 text-sm"
          />
          <Button
            type="button"
            variant="ghost"
            size="icon-sm"
            onClick={() => onChange(value.filter((_, i) => i !== index))}
            aria-label={`Eliminar criterio ${index + 1}`}
            className="shrink-0 text-muted-foreground hover:bg-danger-bg hover:text-danger-fg"
          >
            <X />
          </Button>
        </div>
      ))}
      <Button
        type="button"
        variant="secondary"
        size="sm"
        className="self-start"
        onClick={() => onChange([...value, ""])}
      >
        <Plus /> Agregar criterio
      </Button>
    </div>
  );
}

// Los criterios vacíos no se guardan.
function cleanCriteria(criteria: string[]): string[] {
  return criteria.map((criterion) => criterion.trim()).filter(Boolean);
}

export { AcceptanceCriteriaEditor, AcceptanceCriteriaList, cleanCriteria };
