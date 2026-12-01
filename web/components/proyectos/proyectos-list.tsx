"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  ChevronLeft,
  ChevronRight,
  FileText,
  Folder,
  FolderOpen,
  Loader2,
  Plus,
  Search,
  Users,
  X,
} from "lucide-react";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { PageHeader } from "@/components/ui/page-header";
import { ProjectStageBadge } from "@/components/proyectos/project-stage-badge";
import { ApiError } from "@/lib/api/client";
import {
  listMyProjects,
  projectRoleLabels,
  projectTypeLabels,
  type ApiProjectListItem,
} from "@/lib/api/projects";

const PAGE_SIZE = 10;

function formatDate(iso: string) {
  return new Date(iso).toLocaleDateString("es-CO", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

function ProjectIcon() {
  return (
    <span className="flex size-9 shrink-0 items-center justify-center rounded-md bg-accent-docs-bg transition-transform duration-300 group-hover:scale-110 group-hover:-rotate-6">
      <Folder className="size-4 text-accent-docs-fg" />
    </span>
  );
}

function ProyectosList() {
  const [items, setItems] = useState<ApiProjectListItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [searchInput, setSearchInput] = useState("");
  const [search, setSearch] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const timeout = setTimeout(() => {
      setSearch(searchInput.trim());
      setPage(1);
    }, 300);
    return () => clearTimeout(timeout);
  }, [searchInput]);

  // El estado de carga se maneja aquí y solo aquí: si el debounce lo
  // activara por su cuenta, una búsqueda que no cambia `search` dejaría el
  // spinner encendido sin que ninguna petición lo apague.
  useEffect(() => {
    let cancelled = false;
    setIsLoading(true);
    setError(null);
    listMyProjects({ search: search || undefined, page, pageSize: PAGE_SIZE })
      .then((response) => {
        if (cancelled) return;
        setItems(response.items);
        setTotal(response.total);
      })
      .catch((err) => {
        if (cancelled) return;
        setError(
          err instanceof ApiError ? err.message : "No pudimos cargar tus proyectos."
        );
      })
      .finally(() => {
        if (!cancelled) setIsLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [search, page]);

  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));
  const rangeStart = total === 0 ? 0 : (page - 1) * PAGE_SIZE + 1;
  const rangeEnd = Math.min(page * PAGE_SIZE, total);

  return (
    <div className="mx-auto flex max-w-5xl flex-col gap-5 py-6">
      <PageHeader
        eyebrow="Proyectos"
        title="Mis proyectos"
        description="Retoma un proyecto existente o inicia uno nuevo para empezar a construir tu backlog."
        actions={
          <Button asChild>
            <Link href="/nuevo-proyecto">
              <Plus />
              Nuevo proyecto
            </Link>
          </Button>
        }
      />

      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="relative w-full sm:max-w-sm">
          <Search className="pointer-events-none absolute left-3.5 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            placeholder="Buscar por nombre o descripción..."
            aria-label="Buscar proyectos"
            value={searchInput}
            onChange={(e) => setSearchInput(e.target.value)}
            className="rounded-full px-10"
          />
          {searchInput && (
            <button
              type="button"
              onClick={() => setSearchInput("")}
              aria-label="Limpiar búsqueda"
              className="absolute right-2.5 top-1/2 flex size-6 -translate-y-1/2 cursor-pointer items-center justify-center rounded-full text-muted-foreground hover:bg-secondary hover:text-foreground"
            >
              <X className="size-3.5" />
            </button>
          )}
        </div>
        {!isLoading && total > 0 && (
          <p className="text-[13px] text-muted-foreground">
            {total} proyecto{total === 1 ? "" : "s"}
            {search && " encontrados"}
          </p>
        )}
      </div>

      {error && <Alert>{error}</Alert>}

      <Card className="overflow-hidden">
        {isLoading ? (
          <div className="flex items-center gap-2 px-5 py-12 text-sm text-muted-foreground">
            <Loader2 className="size-4 animate-spin" />
            Cargando proyectos...
          </div>
        ) : items.length === 0 ? (
          <div className="flex flex-col items-center gap-3 px-5 py-14 text-center">
            <span className="flex size-12 items-center justify-center rounded-full bg-secondary">
              <FolderOpen className="size-5 text-muted-foreground" />
            </span>
            <p className="text-sm text-foreground">
              {search
                ? "No encontramos proyectos que coincidan con tu búsqueda."
                : "Todavía no tienes ningún proyecto."}
            </p>
            {!search && (
              <Button asChild variant="outline" size="sm">
                <Link href="/nuevo-proyecto">
                  <Plus />
                  Crear mi primer proyecto
                </Link>
              </Button>
            )}
          </div>
        ) : (
          <>
            {/* Móvil: lista apilada, cada proyecto es un enlace completo. */}
            <ul className="stagger divide-y divide-border/70 md:hidden">
              {items.map((project) => (
                <li key={project.id}>
                  <Link
                    href={`/proyectos/${project.id}`}
                    className="group flex items-center gap-3 px-4 py-3.5 transition-colors hover:bg-secondary/30"
                  >
                    <ProjectIcon />
                    <div className="min-w-0 flex-1">
                      <span className="block truncate font-medium text-foreground">
                        {project.name}
                      </span>
                      <span className="mt-1 block">
                        <ProjectStageBadge
                          stage={project.current_stage}
                          status={project.stage_status}
                        />
                      </span>
                      <span className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-muted-foreground">
                        <span>{projectRoleLabels[project.my_role] ?? project.my_role}</span>
                        <span className="inline-flex items-center gap-1">
                          <Users className="size-3" />
                          {project.member_count}
                        </span>
                        <span className="inline-flex items-center gap-1">
                          <FileText className="size-3" />
                          {project.source_count}
                        </span>
                        <span>{formatDate(project.created_at)}</span>
                      </span>
                    </div>
                    <ChevronRight className="size-4 shrink-0 text-muted-foreground" />
                  </Link>
                </li>
              ))}
            </ul>

            <table className="hidden w-full border-collapse text-sm md:table">
              <thead>
                <tr className="border-b border-border bg-secondary/40 text-left text-[11px] font-semibold uppercase tracking-[0.08em] text-muted-foreground">
                  <th className="px-5 py-2.5 font-semibold">Proyecto</th>
                  <th className="px-3 py-2.5 font-semibold">Etapa actual</th>
                  <th className="hidden px-3 py-2.5 font-semibold lg:table-cell">Tipo</th>
                  <th className="px-3 py-2.5 font-semibold">Mi rol</th>
                  <th className="px-3 py-2.5 text-right font-semibold">Equipo</th>
                  <th className="px-3 py-2.5 text-right font-semibold">Fuentes</th>
                  <th className="px-3 py-2.5 font-semibold">Creado</th>
                  <th className="px-5 py-2.5">
                    <span className="sr-only">Acciones</span>
                  </th>
                </tr>
              </thead>
              <tbody className="stagger divide-y divide-border/70">
                {items.map((project) => (
                  <tr key={project.id} className="group transition-colors hover:bg-secondary/30">
                    <td className="px-5 py-3">
                      <Link
                        href={`/proyectos/${project.id}`}
                        className="flex items-center gap-3 outline-none"
                      >
                        <ProjectIcon />
                        <span className="min-w-0">
                          <span className="block font-medium text-foreground group-hover:underline group-hover:underline-offset-4">
                            {project.name}
                          </span>
                          {project.description && (
                            <span className="mt-0.5 block max-w-[14rem] truncate text-xs text-muted-foreground">
                              {project.description}
                            </span>
                          )}
                        </span>
                      </Link>
                    </td>
                    <td className="px-3 py-3">
                      <ProjectStageBadge
                        stage={project.current_stage}
                        status={project.stage_status}
                      />
                    </td>
                    <td className="hidden px-3 py-3 lg:table-cell">
                      {project.project_type ? (
                        <Badge variant="outline">
                          {projectTypeLabels[project.project_type] ?? project.project_type}
                        </Badge>
                      ) : (
                        <span className="text-xs text-muted-foreground">—</span>
                      )}
                    </td>
                    <td className="px-3 py-3">
                      <Badge variant={project.my_role === "owner" ? "info" : "default"}>
                        {projectRoleLabels[project.my_role] ?? project.my_role}
                      </Badge>
                    </td>
                    <td className="px-3 py-3 text-right tabular-nums text-muted-foreground">
                      <span className="inline-flex items-center gap-1.5">
                        <Users className="size-3.5" />
                        {project.member_count}
                      </span>
                    </td>
                    <td className="px-3 py-3 text-right tabular-nums text-muted-foreground">
                      <span className="inline-flex items-center gap-1.5">
                        <FileText className="size-3.5" />
                        {project.source_count}
                      </span>
                    </td>
                    <td className="whitespace-nowrap px-3 py-3 text-muted-foreground">
                      {formatDate(project.created_at)}
                    </td>
                    <td className="px-5 py-3 text-right">
                      <Button asChild variant="outline" size="sm">
                        <Link href={`/proyectos/${project.id}`}>
                          Abrir
                          <ArrowRight />
                        </Link>
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}

        {!isLoading && totalPages > 1 && (
          <div className="flex items-center justify-between gap-3 border-t border-border bg-secondary/25 px-5 py-2.5">
            <p className="text-xs text-muted-foreground">
              {rangeStart}–{rangeEnd} de {total}
            </p>
            <div className="flex items-center gap-1.5">
              <Button
                variant="outline"
                size="icon-sm"
                aria-label="Página anterior"
                disabled={page <= 1}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
              >
                <ChevronLeft />
              </Button>
              <span className="px-1.5 text-xs tabular-nums text-muted-foreground">
                {page} / {totalPages}
              </span>
              <Button
                variant="outline"
                size="icon-sm"
                aria-label="Página siguiente"
                disabled={page >= totalPages}
                onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
              >
                <ChevronRight />
              </Button>
            </div>
          </div>
        )}
      </Card>
    </div>
  );
}

export { ProyectosList };
