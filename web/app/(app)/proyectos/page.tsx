import type { Metadata } from "next";

import { ProyectosList } from "@/components/proyectos/proyectos-list";

export const metadata: Metadata = {
  title: "Mis proyectos — ReQubo",
};

export default function ProyectosPage() {
  return <ProyectosList />;
}
