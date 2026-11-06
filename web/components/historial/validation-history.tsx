import Link from "next/link";
import { CheckCircle2, ChevronLeft, ChevronRight, History, XCircle } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import type {
  ApiValidationHistory,
  ApiValidationHistoryItem,
  ValidationDecision,
} from "@/lib/api/history.server";
import { PROJECT_STAGES } from "@/lib/pipeline-stages";
import { cn } from "@/lib/utils";

const FILTERS: { value: ValidationDecision | undefined; label: string }[] = [
  { value: undefined, label: "Todas" },
  { value: "approved", label: "Aprobadas" },
  { value: "rejected", label: "Rechazadas" },
];

function historyHref(decision: ValidationDecision | undefined, page = 1) {
  const query = new URLSearchParams();
  if (decision) query.set("decision", decision);
  if (page > 1) query.set("page", String(page));
  const search = query.toString();
  return search ? `/historial?${search}` : "/historial";
}

function formatDateTime(iso: string) {
  return new Date(iso).toLocaleString("es-CO", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function HistoryItem({ item }: { item: ApiValidationHistoryItem }) {
  const stage = PROJECT_STAGES.find((s) => s.number === item.stage_number);
  const approved = item.decision === "approved";
  const Icon = approved ? CheckCircle2 : XCircle;

  return (
    <li className="flex gap-3 px-4 py-4 sm:px-5">
      <span
        className={cn(
          "flex size-8 shrink-0 items-center justify-center rounded-full",
          approved ? "bg-success-bg" : "bg-danger-bg"
        )}
      >
        <Icon className={cn("size-4", approved ? "text-success-fg" : "text-danger-fg")} />
      </span>
      <div className="min-w-0 flex-1">
        <div className="flex flex-wrap items-center gap-1.5">
          <Link
            href={
              stage?.slug
                ? `/proyectos/${item.project_id}/${stage.slug}`
                : `/proyectos/${item.project_id}`
            }
            className="font-medium text-foreground hover:underline hover:underline-offset-4"
          >
            {item.project_name}
          </Link>
          <Badge variant="outline" className="font-normal">
            Etapa {item.stage_number}
            {stage && ` · ${stage.label}`}
          </Badge>
          <Badge variant={approved ? "success" : "danger"}>
            {approved ? "Aprobada" : "Rechazada"}
          </Badge>
        </div>
        <p className="mt-1 text-xs text-muted-foreground">
          {item.validated_by} · {formatDateTime(item.validated_at)}
        </p>
        {item.changes && (
          <p className="mt-2 whitespace-pre-line rounded-md bg-secondary/50 px-3 py-2 text-[13px] text-foreground/85">
            {item.changes}
          </p>
        )}
      </div>
    </li>
  );
}

function ValidationHistory({
  history,
  decision,
}: {
  history: ApiValidationHistory;
  decision: ValidationDecision | undefined;
}) {
  const totalPages = Math.max(1, Math.ceil(history.total / history.page_size));

  return (
    <>
      <nav aria-label="Filtrar por decisión" className="flex flex-wrap gap-2">
        {FILTERS.map((filter) => (
          <Button
            key={filter.label}
            asChild
            size="sm"
            variant={filter.value === decision ? "default" : "outline"}
          >
            <Link href={historyHref(filter.value)}>{filter.label}</Link>
          </Button>
        ))}
      </nav>

      <Card className="overflow-hidden">
        {history.items.length === 0 ? (
          <div className="flex flex-col items-center gap-3 px-5 py-14 text-center">
            <span className="flex size-12 items-center justify-center rounded-full bg-secondary">
              <History className="size-5 text-muted-foreground" />
            </span>
            <p className="text-sm text-foreground">
              {decision
                ? "No hay validaciones con este filtro."
                : "Todavía no hay validaciones en tus proyectos."}
            </p>
          </div>
        ) : (
          <ol className="divide-y divide-border/70">
            {history.items.map((item) => (
              <HistoryItem key={item.id} item={item} />
            ))}
          </ol>
        )}

        {totalPages > 1 && (
          <div className="flex items-center justify-between gap-3 border-t border-border bg-secondary/25 px-5 py-2.5">
            <p className="text-xs text-muted-foreground">
              {history.total} validacion{history.total === 1 ? "" : "es"}
            </p>
            <div className="flex items-center gap-1.5">
              {history.page > 1 ? (
                <Button asChild variant="outline" size="icon-sm" aria-label="Página anterior">
                  <Link href={historyHref(decision, history.page - 1)}>
                    <ChevronLeft />
                  </Link>
                </Button>
              ) : (
                <Button variant="outline" size="icon-sm" aria-label="Página anterior" disabled>
                  <ChevronLeft />
                </Button>
              )}
              <span className="px-1.5 text-xs tabular-nums text-muted-foreground">
                {history.page} / {totalPages}
              </span>
              {history.page < totalPages ? (
                <Button asChild variant="outline" size="icon-sm" aria-label="Página siguiente">
                  <Link href={historyHref(decision, history.page + 1)}>
                    <ChevronRight />
                  </Link>
                </Button>
              ) : (
                <Button variant="outline" size="icon-sm" aria-label="Página siguiente" disabled>
                  <ChevronRight />
                </Button>
              )}
            </div>
          </div>
        )}
      </Card>
    </>
  );
}

export { HistoryItem, ValidationHistory };
