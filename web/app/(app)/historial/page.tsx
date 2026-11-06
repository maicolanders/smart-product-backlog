import type { Metadata } from "next";

import { ValidationHistory } from "@/components/historial/validation-history";
import { PageHeader } from "@/components/ui/page-header";
import { getValidationHistory, type ValidationDecision } from "@/lib/api/history.server";

export const metadata: Metadata = {
  title: "Historial — ReQubo",
};

const PAGE_SIZE = 20;

type PageProps = {
  searchParams: Promise<{ decision?: string; page?: string }>;
};

export default async function HistorialPage({ searchParams }: PageProps) {
  const params = await searchParams;
  const decision: ValidationDecision | undefined =
    params.decision === "approved" || params.decision === "rejected" ? params.decision : undefined;
  const page = Math.max(1, Number.parseInt(params.page ?? "1", 10) || 1);
  const history = await getValidationHistory({ decision, page, pageSize: PAGE_SIZE });

  return (
    <div className="mx-auto flex max-w-4xl flex-col gap-5 py-6">
      <PageHeader
        eyebrow="Historial"
        title="Validaciones del equipo"
        description="Cada aprobación o rechazo de las etapas de tus proyectos (HITL): quién lo hizo, cuándo y qué comentó."
      />
      <ValidationHistory history={history} decision={decision} />
    </div>
  );
}
