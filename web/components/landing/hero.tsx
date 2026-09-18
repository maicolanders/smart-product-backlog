import { ArrowRight, ShieldCheck, Link2, Download } from "lucide-react";

import { Button } from "@/components/ui/button";
import { BacklogPreview } from "@/components/landing/backlog-preview";

const trustPoints = [
  { icon: ShieldCheck, label: "Validación humana en cada etapa" },
  { icon: Link2, label: "Trazable a la fuente original" },
  { icon: Download, label: "Exportable a Jira y Trello" },
];

function Hero() {
  return (
    <section id="top" className="relative overflow-hidden">
      <div className="mx-auto grid max-w-6xl gap-14 px-6 py-20 sm:py-28 lg:grid-cols-[1.1fr_1fr] lg:items-center">
        <div>
          <span className="text-[11px] font-semibold uppercase tracking-[0.18em] text-muted-foreground">
            Ingeniería de software aumentada con IA
          </span>

          <h1 className="mt-5 font-display text-4xl leading-[1.1] text-foreground sm:text-5xl lg:text-[3.25rem]">
            De la reunión con tus stakeholders a un backlog priorizado.
          </h1>

          <p className="mt-6 max-w-xl text-base leading-relaxed text-muted-foreground sm:text-lg">
            ReQubo escucha tus grabaciones y documentos, y construye
            progresivamente tu <strong className="text-foreground font-medium">Smart Product Backlog</strong>:
            historias de usuario generadas, clasificadas como IA o
            tradicionales, estimadas y priorizadas — con tu equipo validando
            cada paso antes de avanzar.
          </p>

          <div className="mt-8 flex flex-wrap items-center gap-3">
            <Button size="lg" asChild>
              <a href="#cta">
                Solicitar acceso
                <ArrowRight />
              </a>
            </Button>
            <Button size="lg" variant="outline" asChild>
              <a href="#pipeline">Ver cómo funciona</a>
            </Button>
          </div>

          <dl className="mt-10 flex flex-col gap-3 sm:flex-row sm:flex-wrap sm:gap-x-6 sm:gap-y-3">
            {trustPoints.map(({ icon: Icon, label }) => (
              <div key={label} className="flex items-center gap-2">
                <Icon className="size-4 text-primary" />
                <dt className="sr-only">Garantía</dt>
                <dd className="text-sm text-muted-foreground">{label}</dd>
              </div>
            ))}
          </dl>
        </div>

        <div className="relative">
          <div
            aria-hidden="true"
            className="absolute -inset-x-6 -inset-y-10 -z-10 rounded-[2.5rem] bg-gradient-to-br from-accent-images-bg via-transparent to-accent-audio-bg opacity-60 blur-2xl"
          />
          <BacklogPreview />
          <p className="mt-4 text-center text-xs text-muted-foreground">
            Vista simplificada del dashboard — ejemplo ilustrativo
          </p>
        </div>
      </div>
    </section>
  );
}

export { Hero };
