import Link from "next/link";
import { ArrowRight, FileText, LayoutTemplate } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { projectTypeLabels } from "@/lib/api/projects";
import type { ApiProjectTemplate } from "@/lib/api/templates.server";

function TemplateCard({ template }: { template: ApiProjectTemplate }) {
  return (
    <Card className="flex w-full flex-col p-5">
      <span className="flex size-10 items-center justify-center rounded-md bg-secondary">
        <LayoutTemplate className="size-4 text-primary" />
      </span>
      <h2 className="mt-4 font-display text-lg leading-snug text-foreground">{template.name}</h2>
      <p className="mt-1 text-sm text-muted-foreground">{template.summary}</p>

      <div className="mt-3 flex flex-wrap gap-1.5">
        <Badge variant="outline">
          {projectTypeLabels[template.project_type] ?? template.project_type}
        </Badge>
        <Badge variant="info">{template.prioritization_method_label}</Badge>
      </div>

      <p className="mt-4 text-[11px] font-semibold uppercase tracking-[0.12em] text-muted-foreground">
        Fuentes sugeridas
      </p>
      <ul className="mt-1.5 flex flex-col gap-1">
        {template.suggested_sources.map((source) => (
          <li key={source} className="flex items-start gap-2 text-[13px] text-foreground/85">
            <FileText className="mt-0.5 size-3.5 shrink-0 text-muted-foreground" />
            {source}
          </li>
        ))}
      </ul>

      <div className="mt-auto pt-5">
        <Button asChild className="w-full" variant="outline">
          <Link href={`/nuevo-proyecto?plantilla=${template.key}`}>
            Usar plantilla
            <ArrowRight />
          </Link>
        </Button>
      </div>
    </Card>
  );
}

export { TemplateCard };
