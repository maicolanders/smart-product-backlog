"use client";

import { Mic, Tags, Ruler, ListOrdered, LayoutDashboard } from "lucide-react";

import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from "@/components/ui/accordion";

const stages = [
  {
    number: "01",
    name: "Generación de HU",
    icon: Mic,
    entrada: "Audio de la reunión con stakeholders y/o documentos (PDF, DOCX, TXT).",
    salida:
      "Transcripción, épicas e HU derivadas en formato estándar: rol, necesidad, beneficio y criterios de aceptación.",
    hitl: "Aprobar, editar o descartar cada HU y confirmar su agrupación en épicas.",
  },
  {
    number: "02",
    name: "Clasificación",
    icon: Tags,
    entrada: "El conjunto de historias de usuario generado en la etapa anterior.",
    salida:
      "Cada HU etiquetada como HU-IA (implementable con LLM, clasificación, predicción, visión, etc.) o HU-Tradicional, con la justificación de la etiqueta.",
    hitl: "Confirmar o corregir el tipo asignado a cada historia de usuario.",
  },
  {
    number: "03",
    name: "Estimación",
    icon: Ruler,
    entrada: "Historias de usuario ya clasificadas.",
    salida:
      "Estimación de esfuerzo por HU, con un método diferenciado según el tipo: las HU-IA incorporan disponibilidad de datos, complejidad del modelo o prompt, necesidad de validación y riesgo.",
    hitl: "Revisar y ajustar cada estimación antes de continuar.",
  },
  {
    number: "04",
    name: "Priorización",
    icon: ListOrdered,
    entrada: "Historias de usuario estimadas.",
    salida:
      "Orden de prioridad calculado con un método configurable (MoSCoW, WSJF o valor/esfuerzo), con posibilidad de ajuste manual.",
    hitl: "Confirmar o reordenar la prioridad propuesta.",
  },
  {
    number: "05",
    name: "Smart Product Backlog",
    icon: LayoutDashboard,
    entrada: "Historias de usuario clasificadas, estimadas y priorizadas.",
    salida:
      "Backlog consolidado y exportable, visualizado en un dashboard organizado por épicas.",
    hitl: "Aprobación final del backlog completo antes de exportarlo.",
  },
];

function PipelineSection() {
  return (
    <section id="pipeline" className="border-t border-border bg-secondary/40">
      <div className="mx-auto max-w-4xl px-6 py-20 sm:py-28">
        <div className="text-center">
          <span className="text-[11px] font-semibold uppercase tracking-[0.18em] text-muted-foreground">
            El pipeline
          </span>
          <h2 className="mt-4 font-display text-3xl text-foreground sm:text-4xl">
            Cinco etapas, cada una validada por tu equipo.
          </h2>
          <p className="mx-auto mt-4 max-w-2xl text-muted-foreground">
            Cada etapa toma como entrada el resultado ya validado de la
            anterior. El pipeline nunca avanza sin una aprobación humana
            explícita.
          </p>
        </div>

        <div className="mt-12 rounded-lg border border-card-border bg-card px-6 sm:px-8">
          <Accordion type="single" defaultValue="01" collapsible>
            {stages.map((stage) => (
              <AccordionItem key={stage.number} value={stage.number}>
                <AccordionTrigger>
                  <span className="flex items-center gap-4">
                    <span className="flex size-9 shrink-0 items-center justify-center rounded-full bg-primary text-sm font-medium text-primary-foreground">
                      {stage.number}
                    </span>
                    <span className="flex items-center gap-2.5">
                      <stage.icon className="size-4 text-muted-foreground" />
                      <span className="font-display text-lg">{stage.name}</span>
                    </span>
                  </span>
                </AccordionTrigger>
                <AccordionContent>
                  <div className="grid gap-4 pl-12 sm:grid-cols-3">
                    <div>
                      <p className="text-[11px] font-semibold uppercase tracking-wide text-muted-foreground">
                        Entrada
                      </p>
                      <p className="mt-1.5 text-sm text-foreground/90">{stage.entrada}</p>
                    </div>
                    <div>
                      <p className="text-[11px] font-semibold uppercase tracking-wide text-muted-foreground">
                        Salida
                      </p>
                      <p className="mt-1.5 text-sm text-foreground/90">{stage.salida}</p>
                    </div>
                    <div>
                      <p className="text-[11px] font-semibold uppercase tracking-wide text-primary">
                        Validación HITL
                      </p>
                      <p className="mt-1.5 text-sm text-foreground/90">{stage.hitl}</p>
                    </div>
                  </div>
                </AccordionContent>
              </AccordionItem>
            ))}
          </Accordion>
        </div>
      </div>
    </section>
  );
}

export { PipelineSection };
