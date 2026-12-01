"use client";

import { RotateCcw, UserRound } from "lucide-react";

import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { Select } from "@/components/ui/select";
import { useScrumAction } from "@/components/scrum/use-scrum-action";
import {
  BOARD_COLUMNS,
  scrumApi,
  scrumStoryTitle,
  type ApiSprintBoard,
  type ApiSprintItem,
  type BoardStatus,
} from "@/lib/api/scrum";

function ItemCard({
  item,
  editable,
  onMove,
}: {
  item: ApiSprintItem;
  editable: boolean;
  onMove: (status: BoardStatus) => void;
}) {
  return (
    <li className="animate-fade-up rounded-md border border-border bg-card p-3 shadow-card transition-all duration-200 hover:-translate-y-0.5 hover:border-border-strong hover:shadow-hover">
      <p className="text-[13px] leading-snug text-foreground">{scrumStoryTitle(item.story)}</p>
      <div className="mt-2 flex flex-wrap items-center gap-1.5">
        <Badge variant="info" className="tabular-nums">
          {item.story_points} SP
        </Badge>
        {item.carried_over && (
          <Badge variant="warning" title="Viene de un sprint anterior">
            <RotateCcw />
            Arrastre
          </Badge>
        )}
        {item.review_result === "accepted" && <Badge variant="success">Aceptada</Badge>}
        {item.review_result === "rejected" && <Badge variant="danger">Rechazada</Badge>}
        <span className="ml-auto flex items-center gap-1 text-xs text-muted-foreground">
          <UserRound className="size-3" />
          {item.story?.assignee_name ?? "Sin responsable"}
        </span>
      </div>
      {editable && (
        <Select
          aria-label="Mover a"
          className="mt-2 h-8 text-[13px]"
          value={item.board_status}
          onChange={(e) => onMove(e.target.value as BoardStatus)}
        >
          {BOARD_COLUMNS.map((column) => (
            <option key={column.status} value={column.status}>
              {column.label}
            </option>
          ))}
        </Select>
      )}
    </li>
  );
}

// Tablero del sprint: 4 columnas en desktop, lista agrupada en móvil. Cada
// cambio de columna queda registrado en el backend con su fecha.
function SprintBoard({ projectId, board }: { projectId: string; board: ApiSprintBoard }) {
  const { run, pending, error } = useScrumAction();
  const editable = board.sprint.status === "active";

  return (
    <div className="flex flex-col gap-3">
      {!editable && (
        <Alert variant="info">
          {board.sprint.status === "planned"
            ? "Inicia el sprint para mover las HU por el tablero."
            : "El sprint está cerrado: el tablero es de solo lectura."}
        </Alert>
      )}
      {error && <Alert>{error}</Alert>}
      <div className={pending ? "pointer-events-none opacity-60" : undefined}>
        <div className="grid gap-3 md:grid-cols-4">
          {BOARD_COLUMNS.map((column) => {
            const items = board.items.filter((item) => item.board_status === column.status);
            const points = items.reduce((sum, item) => sum + item.story_points, 0);
            return (
              <Card key={column.status} className="bg-secondary/35 p-3">
                <div className="mb-2 flex items-baseline justify-between">
                  <h3 className="text-sm font-semibold text-foreground">{column.label}</h3>
                  <span className="text-xs tabular-nums text-muted-foreground">
                    {items.length} · {points} SP
                  </span>
                </div>
                <ul className="flex flex-col gap-2">
                  {items.map((item) => (
                    <ItemCard
                      key={item.id}
                      item={item}
                      editable={editable}
                      onMove={(status) =>
                        run(() =>
                          scrumApi.updateItem(projectId, board.sprint.id, item.id, {
                            board_status: status,
                          })
                        )
                      }
                    />
                  ))}
                  {items.length === 0 && (
                    <li className="py-3 text-center text-xs text-muted-foreground">Sin HU</li>
                  )}
                </ul>
              </Card>
            );
          })}
        </div>
      </div>
    </div>
  );
}

export { SprintBoard };
