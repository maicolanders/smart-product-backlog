import { CheckCircle2, Loader2 } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { FINAL_STAGE, PROJECT_STAGES } from "@/lib/pipeline-stages";

// Etapa en curso del pipeline de un proyecto y en qué punto está.
function ProjectStageBadge({ stage, status }: { stage: number; status: string }) {
  if (stage > FINAL_STAGE) {
    return (
      <Badge variant="success">
        <CheckCircle2 />
        Backlog final aprobado
      </Badge>
    );
  }

  const label = PROJECT_STAGES.find((s) => s.number === stage)?.label ?? `Etapa ${stage}`;
  if (status === "running") {
    return (
      <Badge variant="info">
        <Loader2 className="animate-spin" />
        {stage} · {label}
      </Badge>
    );
  }
  if (status === "pending_validation") {
    return <Badge variant="warning">{stage} · {label} · por validar</Badge>;
  }
  // Etapa 1 pendiente: la IA aún no generó el backlog.
  if (stage === 1) return <Badge variant="outline">Cargando fuentes</Badge>;
  return <Badge>{stage} · {label}</Badge>;
}

export { ProjectStageBadge };
