"use client";

import { useState, type ReactNode } from "react";
import {
  Bot,
  Download,
  FlaskConical,
  ListChecks,
  Loader2,
  RefreshCw,
  Sparkles,
  UserRound,
} from "lucide-react";

import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { PageHeader } from "@/components/ui/page-header";
import { moscowBadgeVariant } from "@/lib/moscow";
import { ApiError } from "@/lib/api/client";
import {
  generateTechnicalSpec,
  storyTitle,
  technicalSpecExportHref,
  type ApiEpicSpec,
  type ApiStorySpec,
  type ApiTechnicalSpec,
} from "@/lib/api/insights";
import { plural } from "@/lib/utils";

const methodBadgeClass: Record<string, string> = {
  GET: "bg-info-bg text-info-fg",
  POST: "bg-success-bg text-success-fg",
  PUT: "bg-warning-bg text-warning-fg",
  PATCH: "bg-warning-bg text-warning-fg",
  DELETE: "bg-danger-bg text-danger-fg",
};

function errorText(err: unknown, fallback: string) {
  return err instanceof ApiError ? err.message : fallback;
}

function SpecSection({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="flex flex-col gap-1.5">
      <h4 className="text-[11px] font-semibold uppercase tracking-[0.12em] text-muted-foreground">
        {title}
      </h4>
      {children}
    </section>
  );
}

function TextList({ items, empty }: { items: string[]; empty: string }) {
  if (items.length === 0) return <p className="text-[13px] text-muted-foreground">{empty}</p>;
  return (
    <ul className="flex list-disc flex-col gap-1 pl-5 text-[13px] text-foreground/85">
      {items.map((item, index) => (
        <li key={index}>{item}</li>
      ))}
    </ul>
  );
}

function StorySpecItem({ item }: { item: ApiStorySpec }) {
  const { story } = item;
  const isIa = story.story_type === "IA";
  return (
    <li className="flex flex-col gap-3 px-4 py-4 sm:px-5">
      <div>
        <div className="mb-1.5 flex flex-wrap items-center gap-1.5">
          <Badge variant="outline" className="tabular-nums">
            P{story.priority ?? "—"}
          </Badge>
          <Badge variant={isIa ? "ia" : "tradicional"}>
            {isIa ? <Bot /> : <UserRound />}
            {story.story_type ?? "Tradicional"}
          </Badge>
          {story.story_points !== null && <Badge variant="info">{story.story_points} SP</Badge>}
          {story.needs_spike && (
            <Badge variant="danger">
              <FlaskConical />
              Spike
            </Badge>
          )}
          {story.moscow && (
            <Badge variant={moscowBadgeVariant[story.moscow]}>{story.moscow}</Badge>
          )}
        </div>
        <p className="text-sm font-medium text-foreground">
          {storyTitle(story)}, para {story.benefit || "—"}
        </p>
        {item.technical_notes && (
          <p className="mt-1 text-[13px] text-muted-foreground">{item.technical_notes}</p>
        )}
      </div>
      <div className="grid gap-4 sm:grid-cols-2">
        <SpecSection title="Tareas">
          {item.tasks.length === 0 ? (
            <p className="text-[13px] text-muted-foreground">Sin tareas.</p>
          ) : (
            <ol className="flex list-decimal flex-col gap-1 pl-5 text-[13px] text-foreground/85">
              {item.tasks.map((task, index) => (
                <li key={index}>{task}</li>
              ))}
            </ol>
          )}
        </SpecSection>
        <SpecSection title="Pruebas">
          <TextList items={item.tests} empty="Sin pruebas." />
        </SpecSection>
      </div>
    </li>
  );
}

function EpicSpecCard({
  epic,
  isGenerating,
  disabled,
  onRegenerate,
}: {
  epic: ApiEpicSpec;
  isGenerating: boolean;
  disabled: boolean;
  onRegenerate: () => void;
}) {
  return (
    <Card className="overflow-hidden">
      <div className="flex flex-col gap-3 border-b border-border bg-secondary/35 px-4 py-3.5 sm:flex-row sm:items-center sm:px-5">
        <div className="min-w-0 flex-1">
          <h3 className="font-display text-lg leading-snug text-foreground">{epic.epic_title}</h3>
          <p className="mt-0.5 text-xs text-muted-foreground">
            {plural(epic.stories.length, "historia")} · {epic.story_points} SP
          </p>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={onRegenerate}
          disabled={disabled}
          className="print:hidden"
        >
          {isGenerating ? <Loader2 className="animate-spin" /> : <RefreshCw />}
          {epic.generated ? "Regenerar" : "Generar"}
        </Button>
      </div>

      {!epic.generated ? (
        <p className="px-4 py-6 text-sm text-muted-foreground sm:px-5">
          La especificación de esta épica aún no se ha generado.
        </p>
      ) : (
        <>
          <div className="flex flex-col gap-5 px-4 py-5 sm:px-5">
            <p className="text-sm leading-relaxed text-foreground">{epic.overview}</p>
            <div className="grid gap-5 md:grid-cols-2">
              <SpecSection title="Componentes">
                <TextList items={epic.components} empty="Sin componentes." />
              </SpecSection>
              <SpecSection title="Modelo de datos">
                <TextList items={epic.data_model} empty="Sin entidades." />
              </SpecSection>
            </div>
            <SpecSection title="Endpoints">
              {epic.api_endpoints.length === 0 ? (
                <p className="text-[13px] text-muted-foreground">Sin endpoints.</p>
              ) : (
                <ul className="flex flex-col gap-1.5">
                  {epic.api_endpoints.map((endpoint, index) => (
                    <li key={index} className="flex flex-wrap items-baseline gap-x-2 text-[13px]">
                      <span
                        className={`rounded px-1.5 py-0.5 font-mono text-[11px] font-semibold ${
                          methodBadgeClass[endpoint.method] ?? "bg-secondary"
                        }`}
                      >
                        {endpoint.method}
                      </span>
                      <code className="font-mono text-foreground">{endpoint.path}</code>
                      <span className="text-muted-foreground">{endpoint.description}</span>
                    </li>
                  ))}
                </ul>
              )}
            </SpecSection>
            <SpecSection title="Riesgos y supuestos">
              <TextList items={epic.risks} empty="Sin riesgos identificados." />
            </SpecSection>
          </div>
          <ul className="divide-y divide-border/70 border-t border-border">
            {epic.stories.map((item) => (
              <StorySpecItem key={item.story.id} item={item} />
            ))}
          </ul>
        </>
      )}
    </Card>
  );
}

function TechnicalSpecView({ initialSpec }: { initialSpec: ApiTechnicalSpec }) {
  const [spec, setSpec] = useState(initialSpec);
  // "all" = todas las épicas; un id = solo esa épica.
  const [generating, setGenerating] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const generatedCount = spec.epics.filter((epic) => epic.generated).length;

  async function handleGenerate(epicId?: string) {
    setError(null);
    setGenerating(epicId ?? "all");
    try {
      setSpec(await generateTechnicalSpec(spec.project_id, epicId));
    } catch (err) {
      setError(errorText(err, "No pudimos generar la especificación."));
    } finally {
      setGenerating(null);
    }
  }

  return (
    <div className="mx-auto flex max-w-4xl flex-col gap-5 py-6">
      <PageHeader
        eyebrow="Spec técnica"
        title="Especificación para desarrollo"
        description="El agente de IA traduce cada épica del backlog final en componentes, modelo de datos, endpoints, tareas y pruebas por historia. Descárgala en Markdown para el equipo o para un agente de código."
        actions={
          <div className="flex flex-col gap-2 sm:flex-row print:hidden">
            {generatedCount > 0 && (
              <Button asChild variant="outline">
                <a href={technicalSpecExportHref(spec.project_id)} download>
                  <Download />
                  Descargar Markdown
                </a>
              </Button>
            )}
            <Button onClick={() => handleGenerate()} disabled={generating !== null}>
              {generating === "all" ? <Loader2 className="animate-spin" /> : <Sparkles />}
              {generatedCount > 0 ? "Regenerar todo" : "Generar con IA"}
            </Button>
          </div>
        }
      >
        <Badge variant={generatedCount === spec.epics.length ? "success" : "default"}>
          <ListChecks />
          {generatedCount} de {plural(spec.epics.length, "épica")} con spec
        </Badge>
      </PageHeader>

      {error && <Alert>{error}</Alert>}
      {generating === "all" && (
        <Alert variant="info">
          Generando la spec de {plural(spec.epics.length, "épica")}. Puede tardar unos minutos.
        </Alert>
      )}

      {spec.epics.map((epic) => (
        <EpicSpecCard
          key={epic.epic_id}
          epic={epic}
          isGenerating={generating === epic.epic_id}
          disabled={generating !== null}
          onRegenerate={() => handleGenerate(epic.epic_id)}
        />
      ))}
    </div>
  );
}

export { TechnicalSpecView };
