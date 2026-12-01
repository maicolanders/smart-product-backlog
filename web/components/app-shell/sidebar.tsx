"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Plus,
  Folder,
  History,
  LayoutDashboard,
  LayoutTemplate,
  Settings,
} from "lucide-react";

import { cn } from "@/lib/utils";
import { Logo } from "@/components/logo";

export const navItems = [
  { href: "/nuevo-proyecto", label: "Nuevo proyecto", icon: Plus },
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/proyectos", label: "Mis proyectos", icon: Folder },
  { href: "/historial", label: "Historial", icon: History },
  { href: "/plantillas", label: "Plantillas", icon: LayoutTemplate },
  { href: "/configuracion", label: "Configuración", icon: Settings },
];

function SidebarNavContent({ onNavigate }: { onNavigate?: () => void }) {
  const pathname = usePathname();

  return (
    <div className="flex h-full flex-col px-5 py-6">
      <Link href="/nuevo-proyecto" className="px-2" onClick={onNavigate}>
        <Logo tagline />
      </Link>

      <nav className="mt-10 flex flex-col gap-1">
        {navItems.map((item) => {
          const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
          return (
            <Link
              key={item.href}
              href={item.href}
              onClick={onNavigate}
              aria-current={active ? "page" : undefined}
              className={cn(
                "group relative flex items-center gap-3 rounded-full px-4 py-2.5 text-sm transition-all duration-200",
                active
                  ? "bg-gradient-primary text-primary-foreground font-medium shadow-card"
                  : "text-muted-foreground hover:translate-x-0.5 hover:bg-secondary hover:text-foreground"
              )}
            >
              <item.icon
                className={cn(
                  "size-4 shrink-0 transition-transform duration-200",
                  !active && "group-hover:scale-110"
                )}
              />
              {item.label}
              {active && (
                <span className="ml-auto size-1.5 rounded-full bg-brand animate-in zoom-in-0" />
              )}
            </Link>
          );
        })}
      </nav>

      <div className="relative mt-auto overflow-hidden rounded-lg border border-border bg-secondary/50 p-5">
        <span className="pointer-events-none absolute -right-8 -top-8 size-24 rounded-full bg-brand/10 blur-2xl" />
        <p className="font-display text-[15px] italic leading-snug text-foreground">
          &ldquo;Mejores sistemas comienzan con mejores preguntas.&rdquo;
        </p>
        <p className="mt-4 text-[10px] font-semibold uppercase tracking-[0.16em] text-muted-foreground">
          Requisitos hoy,
          <br />
          soluciones mañana
        </p>
      </div>
    </div>
  );
}

function Sidebar() {
  return (
    <aside className="sticky top-0 hidden h-screen w-[280px] shrink-0 overflow-y-auto border-r border-border bg-background/60 lg:block print:hidden">
      <SidebarNavContent />
    </aside>
  );
}

export { Sidebar, SidebarNavContent };
