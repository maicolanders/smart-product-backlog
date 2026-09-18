import {
  ListTree,
  Sparkles,
  SlidersHorizontal,
  Activity,
  Download,
} from "lucide-react";

const features = [
  {
    icon: ListTree,
    title: "Vista jerárquica por épicas",
    description:
      "Explora cada épica y las historias de usuario que le pertenecen, organizadas de forma clara y navegable.",
  },
  {
    icon: Sparkles,
    title: "IA vs. tradicional, a simple vista",
    description:
      "Identifica visualmente qué historias se implementan con componentes de IA y cuáles con desarrollo tradicional.",
  },
  {
    icon: SlidersHorizontal,
    title: "Ordena y filtra",
    description:
      "Consulta estimación y prioridad de cada HU, y ordena o filtra el backlog por cualquiera de los dos criterios.",
  },
  {
    icon: Activity,
    title: "Avance del pipeline en vivo",
    description:
      "Sigue en qué etapa está tu backlog, cuáles ya se completaron y el estado de validación HITL de cada una.",
  },
  {
    icon: Download,
    title: "Exporta a donde trabajas",
    description:
      "Descarga el backlog en CSV o JSON, o envíalo directamente a herramientas como Jira o Trello.",
  },
];

function DashboardSection() {
  return (
    <section id="dashboard" className="border-t border-border">
      <div className="mx-auto max-w-6xl px-6 py-20 sm:py-28">
        <div className="max-w-2xl">
          <span className="text-[11px] font-semibold uppercase tracking-[0.18em] text-muted-foreground">
            El dashboard
          </span>
          <h2 className="mt-4 font-display text-3xl text-foreground sm:text-4xl">
            Todo tu backlog, organizado y auditable.
          </h2>
          <p className="mt-4 text-muted-foreground">
            El resultado del pipeline se presenta en un dashboard pensado
            para que el equipo de producto tome decisiones rápido, sin
            perder trazabilidad.
          </p>
        </div>

        <div className="mt-14 grid gap-x-8 gap-y-10 sm:grid-cols-2 lg:grid-cols-3">
          {features.map(({ icon: Icon, title, description }) => (
            <div key={title}>
              <span className="flex size-11 items-center justify-center rounded-lg bg-secondary">
                <Icon className="size-5 text-primary" />
              </span>
              <h3 className="mt-4 font-display text-lg text-foreground">
                {title}
              </h3>
              <p className="mt-1.5 text-sm leading-relaxed text-muted-foreground">
                {description}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

export { DashboardSection };
