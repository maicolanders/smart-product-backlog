import type { Metadata } from "next";

import { PageHeader } from "@/components/ui/page-header";
import { ConfiguracionTabs } from "@/components/configuracion/configuracion-tabs";

export const metadata: Metadata = {
  title: "Configuración — ReQubo",
};

export default function ConfiguracionPage() {
  return (
    <div className="mx-auto flex max-w-4xl flex-col gap-5 py-6">
      <PageHeader
        eyebrow="Configuración"
        title="Equipos y agentes de IA"
        description="Crea equipos con roles de scrum para asignarlos a tus proyectos, y configura el proveedor de IA que analizará tus fuentes de información."
      />

      <ConfiguracionTabs />
    </div>
  );
}
