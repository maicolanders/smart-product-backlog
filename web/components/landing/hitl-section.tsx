import { Lock, History, GitBranch } from "lucide-react";

const pillars = [
  {
    icon: Lock,
    title: "Bloqueo obligatorio",
    description:
      "Ninguna etapa avanza a la siguiente sin una aprobación explícita del responsable. La IA propone, tu equipo decide.",
  },
  {
    icon: History,
    title: "Auditoría completa",
    description:
      "Queda registrado quién validó, cuándo y qué cambios hizo sobre lo que generó la IA — para cada HU, en cada etapa.",
  },
  {
    icon: GitBranch,
    title: "Trazable a la fuente",
    description:
      "Toda historia de usuario conserva la referencia al fragmento de transcripción o documento del que salió.",
  },
];

function HitlSection() {
  return (
    <section id="hitl" className="border-t border-border bg-primary">
      <div className="mx-auto max-w-6xl px-6 py-20 sm:py-28">
        <div className="max-w-2xl">
          <span className="text-[11px] font-semibold uppercase tracking-[0.18em] text-primary-foreground/60">
            Humano en el ciclo
          </span>
          <h2 className="mt-4 font-display text-3xl text-primary-foreground sm:text-4xl">
            La IA propone. Tu equipo aprueba.
          </h2>
          <p className="mt-4 text-primary-foreground/75">
            Las salidas de la IA son siempre propuestas, nunca decisiones
            finales. Cada etapa del pipeline exige validación humana antes
            de continuar — es un punto de control, no una sugerencia.
          </p>
        </div>

        <div className="mt-14 grid gap-10 sm:grid-cols-3">
          {pillars.map(({ icon: Icon, title, description }) => (
            <div key={title}>
              <span className="flex size-11 items-center justify-center rounded-lg bg-primary-foreground/10">
                <Icon className="size-5 text-primary-foreground" />
              </span>
              <h3 className="mt-4 font-display text-lg text-primary-foreground">
                {title}
              </h3>
              <p className="mt-1.5 text-sm leading-relaxed text-primary-foreground/70">
                {description}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

export { HitlSection };
