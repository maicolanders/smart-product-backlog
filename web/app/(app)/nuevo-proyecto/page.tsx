import type { Metadata } from "next";

import { NewProjectForm } from "@/components/proyectos/nuevo-proyecto-form";

export const metadata: Metadata = {
  title: "Nuevo proyecto — ReQubo",
};

export default function NuevoProyectoPage() {
  return <NewProjectForm />;
}
