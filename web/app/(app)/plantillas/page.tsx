import type { Metadata } from "next";

import { TemplateCard } from "@/components/plantillas/template-card";
import { PageHeader } from "@/components/ui/page-header";
import { getProjectTemplates } from "@/lib/api/templates.server";

export const metadata: Metadata = {
  title: "Plantillas — ReQubo",
};

export default async function PlantillasPage() {
  const templates = await getProjectTemplates();

  return (
    <div className="mx-auto flex max-w-5xl flex-col gap-5 py-6">
      <PageHeader
        eyebrow="Plantillas"
        title="Empieza con una plantilla"
        description="Cada plantilla deja listo el tipo de proyecto, el método de priorización y una descripción guía. Podrás ajustarlo todo antes de cargar tus fuentes."
      />
      <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {templates.map((template) => (
          <li key={template.key} className="flex">
            <TemplateCard template={template} />
          </li>
        ))}
      </ul>
    </div>
  );
}
