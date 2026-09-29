"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertCircle,
  ArrowRight,
  ChevronLeft,
  ChevronRight,
  FolderOpen,
  Loader2,
  Plus,
  Search,
  Users,
  X,
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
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
      setIsLoading(true);
    }, 300);
    return () => clearTimeout(timeout);
  }, [searchInput]);

  useEffect(() => {
    let cancelled = false;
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
    <div className="mx-auto flex max-w-5xl flex-col gap-6 py-10">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <span className="text-[11px] font-semibold uppercase tracking-[0.18em] text-muted-foreground">
            Proyectos
          </span>
          <h1 className="mt-3 font-display text-3xl text-foreground sm:text-4xl">
            Mis proyectos
          </h1>
          <p className="mt-3 max-w-xl text-muted-foreground">
            Retoma un proyecto existente o inicia uno nuevo para empezar a construir tu
            backlog.
          </p>
        </div>
        <Button asChild size="lg" className="shrink-0">
          <Link href="/nuevo-proyecto">
            <Plus />
            Nuevo proyecto
          </Link>
        </Button>
      </div>

      <Card className="p-6 sm:p-8">
        <div className="relative max-w-sm">
          <Search className="pointer-events-none absolute left-3.5 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            placeholder="Buscar por nombre o descripción..."
            value={searchInput}
            onChange={(e) => setSearchInput(e.target.value)}
            className="pl-10"
          />
          {searchInput && (
            <button
              type="button"
              onClick={() => setSearchInput("")}
              aria-label="Limpiar búsqueda"
              className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
            >
              <X className="size-4" />
            </button>
          )}
        </div>

        {error && (
          <div className="mt-5 flex items-start gap-2 rounded-md bg-destructive/10 px-3.5 py-3 text-sm text-destructive">
            <AlertCircle className="mt-0.5 size-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <div className="mt-6">
          {isLoading ? (
            <div className="flex items-center gap-2 py-10 text-sm text-muted-foreground">
              <Loader2 className="size-4 animate-spin" />
              Cargando proyectos...
            </div>
          ) : items.length === 0 ? (
            <div className="flex flex-col items-center gap-3 py-14 text-center">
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
            <div className="overflow-x-auto">
              <table className="w-full min-w-[720px] border-collapse text-sm">
                <thead>
                  <tr className="border-b border-border text-left text-xs uppercase tracking-wide text-muted-foreground">
                    <th className="px-3 py-3 font-medium">Proyecto</th>
                    <th className="px-3 py-3 font-medium">Tipo</th>
                    <th className="px-3 py-3 font-medium">Mi rol</th>
                    <th className="px-3 py-3 font-medium">Equipo</th>
                    <th className="px-3 py-3 font-medium">Fuentes</th>
                    <th className="px-3 py-3 font-medium">Creado</th>
                    <th className="px-3 py-3 font-medium">
                      <span className="sr-only">Acciones</span>
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {items.map((project) => (
                    <tr
                      key={project.id}
                      className="border-b border-border/60 last:border-0 hover:bg-secondary/30"
                    >
                      <td className="px-3 py-3.5">
                        <Link
                          href={`/nuevo-proyecto?proyecto=${project.id}`}
                          className="block"
                        >
                          <span className="block font-medium text-foreground">
                            {project.name}
                          </span>
                          {project.description && (
                            <span className="mt-0.5 block max-w-xs truncate text-xs text-muted-foreground">
                              {project.description}
                            </span>
                          )}
                        </Link>
                      </td>
                      <td className="px-3 py-3.5">
                        {project.project_type ? (
                          <Badge variant="outline">
                            {projectTypeLabels[project.project_type] ??
                              project.project_type}
                          </Badge>
                        ) : (
                          <span className="text-xs text-muted-foreground">—</span>
                        )}
                      </td>
                      <td className="px-3 py-3.5">
                        <Badge>{projectRoleLabels[project.my_role] ?? project.my_role}</Badge>
                      </td>
                      <td className="px-3 py-3.5 text-muted-foreground">
                        <span className="inline-flex items-center gap-1.5">
                          <Users className="size-3.5" />
                          {project.member_count}
                        </span>
                      </td>
                      <td className="px-3 py-3.5 text-muted-foreground">
                        {project.source_count}
                      </td>
                      <td className="px-3 py-3.5 whitespace-nowrap text-muted-foreground">
                        {formatDate(project.created_at)}
                      </td>
                      <td className="px-3 py-3.5 text-right">
                        <Button asChild variant="ghost" size="sm">
                          <Link href={`/nuevo-proyecto?proyecto=${project.id}`}>
                            Abrir
                            <ArrowRight />
                          </Link>
                        </Button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {!isLoading && total > 0 && (
          <div className="mt-6 flex flex-col items-center justify-between gap-3 border-t border-border pt-4 sm:flex-row">
            <p className="text-xs text-muted-foreground">
              Mostrando {rangeStart}–{rangeEnd} de {total} proyecto
              {total === 1 ? "" : "s"}
            </p>
            <div className="flex items-center gap-2">
              <Button
                variant="outline"
                size="sm"
                disabled={page <= 1}
                onClick={() => {
                  setIsLoading(true);
                  setPage((p) => Math.max(1, p - 1));
                }}
              >
                <ChevronLeft />
                Anterior
              </Button>
              <span className="px-2 text-xs text-muted-foreground">
                Página {page} de {totalPages}
              </span>
              <Button
                variant="outline"
                size="sm"
                disabled={page >= totalPages}
                onClick={() => {
                  setIsLoading(true);
                  setPage((p) => Math.min(totalPages, p + 1));
                }}
              >
                Siguiente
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
