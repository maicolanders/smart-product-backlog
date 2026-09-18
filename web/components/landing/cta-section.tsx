import Link from "next/link";
import { ArrowRight } from "lucide-react";

import { Button } from "@/components/ui/button";

function CtaSection() {
  return (
    <section id="cta" className="border-t border-border">
      <div className="mx-auto max-w-4xl px-6 py-20 text-center sm:py-28">
        <span className="text-[11px] font-semibold uppercase tracking-[0.18em] text-muted-foreground">
          Empieza hoy
        </span>
        <h2 className="mx-auto mt-4 max-w-2xl font-display text-3xl text-foreground sm:text-4xl">
          Convierte tu próxima reunión en un backlog priorizado.
        </h2>
        <p className="mx-auto mt-4 max-w-xl text-muted-foreground">
          Sube una grabación o un documento y deja que ReQubo genere la
          primera versión de tu Smart Product Backlog — listo para que tu
          equipo lo valide.
        </p>
        <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
          <Button size="lg" asChild>
            <Link href="/login">
              Empezar ahora
              <ArrowRight />
            </Link>
          </Button>
          <Button size="lg" variant="outline" asChild>
            <a href="#pipeline">Repasar el pipeline</a>
          </Button>
        </div>
      </div>
    </section>
  );
}

export { CtaSection };
