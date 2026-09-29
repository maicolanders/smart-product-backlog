import { Mic, FileText, Image as ImageIcon, AlignLeft, CheckCircle2 } from "lucide-react";

import { cn } from "@/lib/utils";
import type { ApiSource, SourceType } from "@/lib/api/projects";

const TYPE_META: Record<SourceType, { label: string; icon: typeof Mic }> = {
  audio: { label: "Audio", icon: Mic },
  documentos: { label: "Documento", icon: FileText },
  imagenes: { label: "Imagen", icon: ImageIcon },
  texto: { label: "Texto", icon: AlignLeft },
};

function SourceHistoryList({
  sources,
  selectedIds,
  onToggle,
}: {
  sources: ApiSource[];
  selectedIds: Set<string>;
  onToggle: (id: string) => void;
}) {
  if (sources.length === 0) return null;

  return (
    <div className="flex flex-col gap-2">
      <p className="text-sm font-medium text-foreground">
        Fuentes ya cargadas en este proyecto
      </p>
      <p className="text-xs text-muted-foreground">
        De sesiones anteriores que aún no se han analizado. Selecciónalas para incluirlas.
      </p>
      <ul className="mt-1 flex flex-col gap-2">
        {sources.map((source) => {
          const meta = TYPE_META[source.type];
          const selected = selectedIds.has(source.id);
          const processed = source.status === "processed";
          return (
            <li key={source.id}>
              <button
                type="button"
                disabled={processed}
                onClick={() => onToggle(source.id)}
                className={cn(
                  "flex w-full items-center gap-3 rounded-md border px-3.5 py-2.5 text-left transition-colors",
                  processed
                    ? "cursor-not-allowed border-border bg-secondary/30 opacity-60"
                    : selected
                      ? "border-primary bg-secondary/50"
                      : "border-border hover:border-primary/40"
                )}
              >
                <meta.icon className="size-4 shrink-0 text-muted-foreground" />
                <span className="min-w-0 flex-1 truncate text-sm text-foreground">
                  {source.file_name ?? meta.label}
                </span>
                {processed ? (
                  <span className="shrink-0 rounded-full bg-secondary px-2.5 py-1 text-[11px] font-medium text-muted-foreground">
                    Procesado
                  </span>
                ) : selected ? (
                  <CheckCircle2 className="size-4 shrink-0 text-primary" />
                ) : (
                  <span className="shrink-0 rounded-full bg-accent-docs-bg px-2.5 py-1 text-[11px] font-medium text-accent-docs-fg">
                    Cargado
                  </span>
                )}
              </button>
            </li>
          );
        })}
      </ul>
    </div>
  );
}

export { SourceHistoryList };
