import { Sparkles, Wrench } from "lucide-react";

import { cn } from "@/lib/utils";

type PreviewStory = {
  title: string;
  type: "ia" | "tradicional";
  points: number;
  priority: "Must" | "Should" | "Could";
};

const stories: PreviewStory[] = [
  { title: "Sugerir etiquetas de HU con LLM", type: "ia", points: 8, priority: "Must" },
  { title: "Registrar validación HITL con auditoría", type: "tradicional", points: 5, priority: "Must" },
  { title: "Clasificar HU-IA vs. tradicional", type: "ia", points: 13, priority: "Should" },
  { title: "Exportar backlog a Jira/Trello", type: "tradicional", points: 3, priority: "Could" },
];

const priorityStyles: Record<PreviewStory["priority"], string> = {
  Must: "bg-primary/10 text-primary",
  Should: "bg-accent-images-bg text-accent-images-fg",
  Could: "bg-secondary text-muted-foreground",
};

function BacklogPreview({ className }: { className?: string }) {
  return (
    <div
      className={cn(
        "rounded-lg border border-card-border bg-card p-5 sm:p-6 shadow-[0_20px_60px_-25px_rgba(27,36,32,0.35)]",
        className
      )}
    >
      <div className="flex items-center justify-between border-b border-border pb-4">
        <div>
          <p className="text-[11px] font-semibold uppercase tracking-[0.18em] text-muted-foreground">
            Épica
          </p>
          <p className="font-display text-lg text-foreground">
            Autenticación de usuarios
          </p>
        </div>
        <span className="rounded-full bg-secondary px-3 py-1 text-xs font-medium text-muted-foreground">
          4 HU
        </span>
      </div>

      <ul className="mt-4 flex flex-col gap-3">
        {stories.map((story) => (
          <li
            key={story.title}
            className="flex items-center justify-between gap-3 rounded-md border border-border/70 bg-background/60 px-3.5 py-3"
          >
            <div className="flex items-center gap-3 min-w-0">
              <span
                className={cn(
                  "flex size-8 shrink-0 items-center justify-center rounded-full",
                  story.type === "ia"
                    ? "bg-accent-audio-bg text-accent-audio-fg"
                    : "bg-accent-docs-bg text-accent-docs-fg"
                )}
              >
                {story.type === "ia" ? (
                  <Sparkles className="size-4" />
                ) : (
                  <Wrench className="size-4" />
                )}
              </span>
              <span className="truncate text-sm text-foreground">{story.title}</span>
            </div>
            <div className="flex shrink-0 items-center gap-2">
              <span className="text-xs text-muted-foreground">{story.points} pts</span>
              <span
                className={cn(
                  "rounded-full px-2.5 py-1 text-[11px] font-medium",
                  priorityStyles[story.priority]
                )}
              >
                {story.priority}
              </span>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}

export { BacklogPreview };
