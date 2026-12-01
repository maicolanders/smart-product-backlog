"use client";

import { useState } from "react";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import { useScrumAction } from "@/components/scrum/use-scrum-action";
import { scrumApi, type NotesType } from "@/lib/api/scrum";

// Notas libres de una ceremonia (Planning, Review o Retro).
function NotesCard({
  projectId,
  sprintId,
  type,
  title,
  placeholder,
  initial,
}: {
  projectId: string;
  sprintId: string;
  type: NotesType;
  title: string;
  placeholder: string;
  initial: string;
}) {
  const [notes, setNotes] = useState(initial);
  const { run, pending, error } = useScrumAction();

  return (
    <Card className="p-4 sm:p-5">
      <h3 className="text-sm font-semibold text-foreground">{title}</h3>
      <Textarea
        aria-label={title}
        className="mt-2 min-h-20"
        value={notes}
        maxLength={5000}
        placeholder={placeholder}
        onChange={(e) => setNotes(e.target.value)}
      />
      {error && <Alert className="mt-2">{error}</Alert>}
      <div className="mt-2 flex justify-end">
        <Button
          size="sm"
          variant="secondary"
          disabled={pending || notes === initial}
          onClick={() => run(() => scrumApi.saveNotes(projectId, sprintId, type, notes))}
        >
          {pending ? "Guardando…" : "Guardar notas"}
        </Button>
      </div>
    </Card>
  );
}

export { NotesCard };
