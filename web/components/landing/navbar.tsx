import Link from "next/link";

import { Button } from "@/components/ui/button";
import { Logo } from "@/components/landing/logo";

const links = [
  { href: "#pipeline", label: "Cómo funciona" },
  { href: "#dashboard", label: "Dashboard" },
  { href: "#hitl", label: "Validación humana" },
];

function Navbar() {
  return (
    <header className="sticky top-0 z-50 border-b border-border/70 bg-background/85 backdrop-blur supports-[backdrop-filter]:bg-background/70">
      <div className="mx-auto flex h-[4.5rem] max-w-6xl items-center justify-between px-6">
        <Link href="#top" aria-label="ReQubo — inicio">
          <Logo />
        </Link>

        <nav className="hidden md:flex items-center gap-8">
          {links.map((link) => (
            <a
              key={link.href}
              href={link.href}
              className="text-sm text-muted-foreground hover:text-foreground transition-colors"
            >
              {link.label}
            </a>
          ))}
        </nav>

        <div className="flex items-center gap-2">
          <Button variant="ghost" size="sm" asChild className="hidden sm:inline-flex">
            <Link href="/login">Iniciar sesión</Link>
          </Button>
          <Button size="sm" asChild>
            <a href="#cta">Solicitar acceso</a>
          </Button>
        </div>
      </div>
    </header>
  );
}

export { Navbar };
