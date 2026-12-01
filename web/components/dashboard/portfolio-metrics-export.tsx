"use client";

import { useMemo, useState } from "react";
import { FileSpreadsheet, FileText } from "lucide-react";

import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import type { ApiDashboard } from "@/lib/api/insights";
import { FINAL_STAGE } from "@/lib/pipeline-stages";

type Project = ApiDashboard["projects"][number];

function exportHref(projectIds: string[], format: "csv" | "pdf") {
  const query = new URLSearchParams({ format });
  projectIds.forEach((projectId) => query.append("project_ids", projectId));
  return `/api/dashboard/scrum-metrics/export?${query.toString()}`;
}

function PortfolioMetricsExport({ projects }: { projects: Project[] }) {
  const available = useMemo(
    () => projects.filter((project) => project.current_stage > FINAL_STAGE),
    [projects]
  );
  const [selected, setSelected] = useState<string[]>(() => available.map((project) => project.id));
  const allSelected = selected.length === available.length;
  const canExport = selected.length > 0;

  if (available.length === 0) return null;

  function toggle(projectId: string) {
    setSelected((current) =>
      current.includes(projectId)
        ? current.filter((id) => id !== projectId)
        : [...current, projectId]
    );
  }

  return (
    <Dialog>
      <DialogTrigger asChild>
        <Button variant="outline">
          <FileSpreadsheet />
          Exportar métricas
        </Button>
      </DialogTrigger>
      <DialogContent className="max-w-lg">
        <DialogTitle>Exportar métricas de sprints</DialogTitle>
        <DialogDescription>
          Selecciona los proyectos que quieres incluir. El archivo reúne todos sus sprints.
        </DialogDescription>
        <div className="mt-5 flex items-center justify-between gap-3">
          <p className="text-sm text-muted-foreground">
            {selected.length} de {available.length} proyectos seleccionados
          </p>
          <Button
            type="button"
            variant="ghost"
            size="sm"
            onClick={() => setSelected(allSelected ? [] : available.map((project) => project.id))}
          >
            {allSelected ? "Limpiar selección" : "Seleccionar todos"}
          </Button>
        </div>
        <fieldset className="mt-2 max-h-60 space-y-2 overflow-y-auto rounded-md border border-border p-3">
          <legend className="sr-only">Proyectos para exportar</legend>
          {available.map((project) => (
            <label key={project.id} className="flex cursor-pointer items-start gap-3 rounded-sm p-2 hover:bg-secondary">
              <input
                type="checkbox"
                checked={selected.includes(project.id)}
                onChange={() => toggle(project.id)}
                className="mt-1 size-4 accent-primary"
              />
              <span className="min-w-0">
                <span className="block text-sm font-medium text-foreground">{project.name}</span>
                <span className="block text-xs text-muted-foreground">
                  {project.stories} HU · {project.story_points} SP
                </span>
              </span>
            </label>
          ))}
        </fieldset>
        <div className="mt-5 flex flex-wrap justify-end gap-2">
          {canExport ? (
            <Button asChild variant="outline">
              <a href={exportHref(selected, "csv")} download>
                <FileSpreadsheet />
                Descargar CSV
              </a>
            </Button>
          ) : (
            <Button variant="outline" disabled>
              <FileSpreadsheet />
              Descargar CSV
            </Button>
          )}
          {canExport ? (
            <Button asChild>
              <a href={exportHref(selected, "pdf")} download>
                <FileText />
                Descargar PDF
              </a>
            </Button>
          ) : (
            <Button disabled>
              <FileText />
              Descargar PDF
            </Button>
          )}
        </div>
      </DialogContent>
    </Dialog>
  );
}

export { PortfolioMetricsExport };
