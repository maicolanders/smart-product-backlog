"use client";

import { useId, useState, type ReactNode } from "react";
import { Layers } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { CollapseToggle } from "@/components/backlog/collapse-toggle";
import { cn, plural } from "@/lib/utils";

// Grupo colapsable de historias bajo el título de su épica.
function EpicGroup({
  title,
  storyCount,
  children,
}: {
  title: string;
  storyCount: number;
  children: ReactNode;
}) {
  const [isOpen, setIsOpen] = useState(true);
  const storiesId = useId();

  return (
    <Card className="overflow-hidden">
      <div
        className={cn(
          "flex items-center gap-2 bg-secondary/35 py-3.5 pl-3 pr-5",
          isOpen && "border-b border-border"
        )}
      >
        <CollapseToggle
          isOpen={isOpen}
          onToggle={() => setIsOpen((open) => !open)}
          controls={storiesId}
        />
        <span className="flex size-9 shrink-0 items-center justify-center rounded-md bg-accent-text-bg">
          <Layers className="size-4 text-accent-text-fg" />
        </span>
        <h3 className="min-w-0 flex-1 font-display text-lg leading-snug text-foreground">
          {title}
        </h3>
        <Badge>{plural(storyCount, "historia")}</Badge>
      </div>
      {/* Se oculta en vez de desmontar para no perder una edición en curso. */}
      <ul id={storiesId} hidden={!isOpen} className="divide-y divide-border/70">
        {children}
      </ul>
    </Card>
  );
}

export { EpicGroup };
