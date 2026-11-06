import type { Metadata } from "next";

import { NewProjectForm } from "@/components/proyectos/nuevo-proyecto-form";
import { getProjectTemplates } from "@/lib/api/templates.server";

export const metadata: Metadata = {
  title: "Nuevo proyecto — ReQubo",
};

type PageProps = {
  searchParams: Promise<{ plantilla?: string; proyecto?: string }>;
};

export default async function NuevoProyectoPage({ searchParams }: PageProps) {
  const { plantilla, proyecto } = await searchParams;
  // La plantilla solo aplica al crear el proyecto, no al retomar uno existente.
  const template =
    plantilla && !proyecto
      ? ((await getProjectTemplates()).find((t) => t.key === plantilla) ?? null)
      : null;
  // La key reinicia el formulario al aplicar o quitar una plantilla.
  return <NewProjectForm key={template?.key ?? "sin-plantilla"} template={template} />;
}
