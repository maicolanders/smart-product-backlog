"use client";

import { MOODS } from "@/lib/api/scrum";
import { cn } from "@/lib/utils";

// Selector 1-5: con caras para el ánimo de la Daily o números para el health check.
function ScorePicker({
  value,
  onChange,
  label,
  faces = false,
}: {
  value: number | null;
  onChange: (value: number) => void;
  label: string;
  faces?: boolean;
}) {
  return (
    <div role="radiogroup" aria-label={label} className="flex gap-1.5">
      {MOODS.map((mood) => (
        <button
          key={mood.value}
          type="button"
          role="radio"
          aria-checked={value === mood.value}
          title={mood.label}
          onClick={() => onChange(mood.value)}
          className={cn(
            "flex size-9 items-center justify-center rounded-full border text-sm tabular-nums transition-colors",
            value === mood.value
              ? "border-primary bg-primary text-primary-foreground"
              : "border-border bg-card text-foreground hover:border-border-strong"
          )}
        >
          {faces ? <span className="text-lg leading-none">{mood.emoji}</span> : mood.value}
        </button>
      ))}
    </div>
  );
}

export { ScorePicker };
