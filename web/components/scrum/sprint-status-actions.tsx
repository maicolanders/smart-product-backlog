"use client";

import { useRouter } from "next/navigation";
import { Lock, Play, Trash2 } from "lucide-react";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { useScrumAction } from "@/components/scrum/use-scrum-action";
import { scrumApi, type ApiSprint } from "@/lib/api/scrum";

// Acciones de ciclo de vida del sprint: iniciar, eliminar (sin iniciar) y cerrar.
function SprintStatusActions({
  projectId,
  sprint,
  afterDeleteHref,
}: {
  projectId: string;
  sprint: Pick<ApiSprint, "id" | "status">;
  // Ruta a la que volver tras eliminar (desde el detalle del sprint).
  afterDeleteHref?: string;
}) {
  const router = useRouter();
  const { run, pending, error } = useScrumAction();

  return (
    <div className="flex flex-col items-end gap-2">
      <div className="flex flex-wrap justify-end gap-2">
        {sprint.status === "planned" && (
          <>
            <Button
              size="sm"
              variant="ghost"
              disabled={pending}
              onClick={() => run(
                  () => scrumApi.deleteSprint(projectId, sprint.id),
                  afterDeleteHref ? () => router.push(afterDeleteHref) : undefined
                )}
            >
              <Trash2 />
              Eliminar
            </Button>
            <Button
              size="sm"
              disabled={pending}
              onClick={() => run(() => scrumApi.startSprint(projectId, sprint.id))}
            >
              <Play />
              Iniciar sprint
            </Button>
          </>
        )}
        {sprint.status === "active" && (
          <Button
            size="sm"
            variant="outline"
            disabled={pending}
            onClick={() => run(() => scrumApi.closeSprint(projectId, sprint.id))}
          >
            <Lock />
            Cerrar sprint
          </Button>
        )}
      </div>
      {error && <Alert className="max-w-sm">{error}</Alert>}
    </div>
  );
}

export { SprintStatusActions };
