import { Logo } from "@/components/landing/logo";

const columns = [
  {
    title: "Producto",
    links: [
      { label: "Cómo funciona", href: "#pipeline" },
      { label: "Dashboard", href: "#dashboard" },
      { label: "Validación humana", href: "#hitl" },
    ],
  },
  {
    title: "Cuenta",
    links: [
      { label: "Iniciar sesión", href: "/login" },
      { label: "Solicitar acceso", href: "#cta" },
    ],
  },
];

function Footer() {
  return (
    <footer className="border-t border-border">
      <div className="mx-auto max-w-6xl px-6 py-14">
        <div className="flex flex-col gap-10 sm:flex-row sm:justify-between">
          <div className="max-w-xs">
            <Logo />
            <p className="mt-3 text-sm italic font-display text-muted-foreground">
              &ldquo;Mejores sistemas comienzan con mejores preguntas.&rdquo;
            </p>
          </div>

          <div className="flex flex-wrap gap-16">
            {columns.map((column) => (
              <div key={column.title}>
                <p className="text-[11px] font-semibold uppercase tracking-[0.18em] text-muted-foreground">
                  {column.title}
                </p>
                <ul className="mt-4 flex flex-col gap-2.5">
                  {column.links.map((link) => (
                    <li key={link.label}>
                      <a
                        href={link.href}
                        className="text-sm text-foreground/80 hover:text-foreground transition-colors"
                      >
                        {link.label}
                      </a>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>

        <div className="mt-12 flex flex-col gap-2 border-t border-border pt-6 text-xs text-muted-foreground sm:flex-row sm:items-center sm:justify-between">
          <p>© {new Date().getFullYear()} ReQubo. Todos los derechos reservados.</p>
          <p className="uppercase tracking-[0.18em]">
            Requisitos hoy, soluciones mañana
          </p>
        </div>
      </div>
    </footer>
  );
}

export { Footer };
