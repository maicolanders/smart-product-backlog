import type { Metadata } from "next";

import { ConfiguracionTabs } from "@/components/configuracion/configuracion-tabs";

export const metadata: Metadata = {
  title: "Configuración — ReQubo",
};

export default function ConfiguracionPage() {
  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-6 py-10">
      <div>
        <span className="text-[11px] font-semibold uppercase tracking-[0.18em] text-muted-foreground">
          Configuración
        </span>
        <h1 className="mt-3 font-display text-3xl text-foreground sm:text-4xl">
          Equipos y agentes de IA
        </h1>
        <p className="mt-3 max-w-xl text-muted-foreground">
          Crea equipos con roles de scrum para asignarlos a tus proyectos, y configura
          el proveedor de IA que analizará tus fuentes de información.
        </p>
      </div>

      <ConfiguracionTabs />
    </div>
  );
}
