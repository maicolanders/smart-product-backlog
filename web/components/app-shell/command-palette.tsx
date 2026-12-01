"use client";

import { useEffect, useMemo, useRef, useState, type KeyboardEvent } from "react";
import { useRouter } from "next/navigation";
import { CornerDownLeft, Folder, Loader2, Moon, Search, Sun, type LucideIcon } from "lucide-react";
import * as DialogPrimitive from "@radix-ui/react-dialog";

import { cn } from "@/lib/utils";
import { listMyProjects, type ApiProjectListItem } from "@/lib/api/projects";
import { navItems } from "@/components/app-shell/sidebar";
import { useTheme } from "@/components/app-shell/theme-toggle";

type Command = {
  id: string;
  group: "Ir a" | "Proyectos" | "Preferencias";
  label: string;
  hint?: string;
  icon: LucideIcon;
  run: () => void;
};

function normalize(text: string) {
  return text.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();
}

// Paleta de comandos (⌘K / Ctrl+K): navegación, búsqueda de proyectos y tema.
function CommandPalette() {
  const router = useRouter();
  const { theme, toggle } = useTheme();
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [active, setActive] = useState(0);
  const [projects, setProjects] = useState<ApiProjectListItem[]>([]);
  const [loading, setLoading] = useState(false);
  const listRef = useRef<HTMLUListElement>(null);

  useEffect(() => {
    function onKey(event: globalThis.KeyboardEvent) {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        setOpen((value) => !value);
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  // Busca proyectos en el backend (con debounce) mientras la paleta está abierta.
  useEffect(() => {
    if (!open) return;
    let cancelled = false;
    const timeout = setTimeout(() => {
      setLoading(true);
      listMyProjects({ search: query.trim() || undefined, pageSize: 6 })
        .then((response) => !cancelled && setProjects(response.items))
        .catch(() => !cancelled && setProjects([]))
        .finally(() => !cancelled && setLoading(false));
    }, 200);
    return () => {
      cancelled = true;
      clearTimeout(timeout);
    };
  }, [open, query]);

  const commands = useMemo<Command[]>(() => {
    const go = (href: string) => () => {
      setOpen(false);
      router.push(href);
    };
    const term = normalize(query.trim());
    const nav: Command[] = navItems
      .filter((item) => !term || normalize(item.label).includes(term))
      .map((item) => ({
        id: item.href,
        group: "Ir a",
        label: item.label,
        icon: item.icon,
        run: go(item.href),
      }));
    const found: Command[] = projects.map((project) => ({
      id: project.id,
      group: "Proyectos",
      label: project.name,
      hint: project.description ?? undefined,
      icon: Folder,
      run: go(`/proyectos/${project.id}`),
    }));
    const themeLabel = theme === "dark" ? "Cambiar a modo claro" : "Cambiar a modo oscuro";
    const prefs: Command[] =
      !term || normalize(`${themeLabel} tema`).includes(term)
        ? [
            {
              id: "theme",
              group: "Preferencias",
              label: themeLabel,
              icon: theme === "dark" ? Sun : Moon,
              run: () => {
                toggle();
                setOpen(false);
              },
            },
          ]
        : [];
    return [...nav, ...found, ...prefs];
  }, [query, projects, theme, router, toggle]);

  const current = Math.min(active, Math.max(0, commands.length - 1));

  useEffect(() => {
    listRef.current
      ?.querySelector(`[data-index="${current}"]`)
      ?.scrollIntoView({ block: "nearest" });
  }, [current]);

  function onKeyDown(event: KeyboardEvent<HTMLInputElement>) {
    if (event.key === "ArrowDown") {
      event.preventDefault();
      setActive((current + 1) % Math.max(1, commands.length));
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      setActive((current - 1 + commands.length) % Math.max(1, commands.length));
    } else if (event.key === "Enter") {
      event.preventDefault();
      commands[current]?.run();
    }
  }

  function onOpenChange(value: boolean) {
    setOpen(value);
    if (!value) {
      setQuery("");
      setActive(0);
    }
  }

  return (
    <DialogPrimitive.Root open={open} onOpenChange={onOpenChange}>
      <DialogPrimitive.Trigger
        className="group flex h-9 min-w-0 cursor-pointer items-center gap-2 rounded-full border border-border bg-card/70 px-3 text-sm text-muted-foreground shadow-card outline-none transition-all hover:border-border-strong hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring sm:w-64"
        aria-label="Buscar o ir a… (Ctrl+K)"
      >
        <Search className="size-4 shrink-0 transition-transform group-hover:scale-110" />
        <span className="hidden flex-1 truncate text-left sm:block">Buscar o ir a…</span>
        <kbd className="hidden rounded-md border border-border bg-secondary px-1.5 py-0.5 font-sans text-[10px] font-medium sm:block">
          Ctrl K
        </kbd>
      </DialogPrimitive.Trigger>
      <DialogPrimitive.Portal>
        <DialogPrimitive.Overlay className="fixed inset-0 z-50 bg-foreground/25 backdrop-blur-sm data-[state=open]:animate-in data-[state=open]:fade-in-0 data-[state=closed]:animate-out data-[state=closed]:fade-out-0" />
        <DialogPrimitive.Content
          className="fixed left-1/2 top-[12vh] z-50 flex max-h-[70vh] w-[calc(100vw-2rem)] max-w-xl -translate-x-1/2 flex-col overflow-hidden rounded-lg border border-card-border bg-popover shadow-float outline-none data-[state=open]:animate-in data-[state=open]:fade-in-0 data-[state=open]:zoom-in-95 data-[state=open]:slide-in-from-top-2 data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=closed]:zoom-out-95"
          aria-describedby={undefined}
        >
          <DialogPrimitive.Title className="sr-only">Paleta de comandos</DialogPrimitive.Title>
          <div className="flex items-center gap-3 border-b border-border px-4">
            <Search className="size-4 shrink-0 text-muted-foreground" />
            <input
              autoFocus
              value={query}
              onChange={(event) => {
                setQuery(event.target.value);
                setActive(0);
              }}
              onKeyDown={onKeyDown}
              placeholder="Escribe una sección o el nombre de un proyecto…"
              aria-label="Buscar"
              aria-controls="command-list"
              aria-activedescendant={commands[current] ? `cmd-${current}` : undefined}
              className="h-12 min-w-0 flex-1 bg-transparent text-[15px] text-foreground outline-none placeholder:text-muted-foreground/70"
            />
            {loading && <Loader2 className="size-4 shrink-0 animate-spin text-muted-foreground" />}
          </div>
          <ul id="command-list" ref={listRef} role="listbox" className="overflow-y-auto p-2">
            {commands.length === 0 && (
              <li className="px-3 py-8 text-center text-sm text-muted-foreground">
                Sin resultados para &ldquo;{query}&rdquo;.
              </li>
            )}
            {commands.map((command, index) => (
              <li key={`${command.group}-${command.id}`} role="presentation">
                {(index === 0 || commands[index - 1].group !== command.group) && (
                  <p className="px-3 pb-1 pt-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-muted-foreground">
                    {command.group}
                  </p>
                )}
                <button
                  type="button"
                  id={`cmd-${index}`}
                  role="option"
                  aria-selected={index === current}
                  data-index={index}
                  onMouseMove={() => setActive(index)}
                  onClick={command.run}
                  className={cn(
                    "flex w-full cursor-pointer items-center gap-3 rounded-md px-3 py-2 text-left text-sm transition-colors",
                    index === current ? "bg-secondary text-foreground" : "text-muted-foreground"
                  )}
                >
                  <span
                    className={cn(
                      "flex size-7 shrink-0 items-center justify-center rounded-md border border-border bg-card transition-colors",
                      index === current && "border-brand/30 bg-brand-soft text-brand"
                    )}
                  >
                    <command.icon className="size-3.5" />
                  </span>
                  <span className="min-w-0 flex-1">
                    <span className="block truncate text-foreground">{command.label}</span>
                    {command.hint && (
                      <span className="block truncate text-xs text-muted-foreground">{command.hint}</span>
                    )}
                  </span>
                  {index === current && <CornerDownLeft className="size-3.5 shrink-0" />}
                </button>
              </li>
            ))}
          </ul>
          <div className="flex items-center gap-4 border-t border-border bg-secondary/40 px-4 py-2 text-[11px] text-muted-foreground">
            <span>↑↓ navegar</span>
            <span>↵ abrir</span>
            <span>Esc cerrar</span>
          </div>
        </DialogPrimitive.Content>
      </DialogPrimitive.Portal>
    </DialogPrimitive.Root>
  );
}

export { CommandPalette };
