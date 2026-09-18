"use client";

import { useId, useState } from "react";
import { Mic, FileText, Image as ImageIcon, AlignLeft, UploadCloud, ArrowRight, Sparkles } from "lucide-react";

import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { StepBadge } from "@/components/ui/step-badge";

const sourceTypes = [
  {
    id: "audio",
    label: "Audio",
    description: "Entrevistas, reuniones, notas de voz",
    formats: "MP3 · WAV · M4A",
    icon: Mic,
    bg: "bg-accent-audio-bg",
    fg: "text-accent-audio-fg",
  },
  {
    id: "documentos",
    label: "Documentos",
    description: "Requisitos, propuestas, manuales, etc.",
    formats: "PDF · DOCX · XLSX · TXT",
    icon: FileText,
    bg: "bg-accent-docs-bg",
    fg: "text-accent-docs-fg",
  },
  {
    id: "imagenes",
    label: "Imágenes",
    description: "Diagramas, capturas, bocetos",
    formats: "JPG · PNG · GIF",
    icon: ImageIcon,
    bg: "bg-accent-images-bg",
    fg: "text-accent-images-fg",
  },
  {
    id: "texto",
    label: "Texto adicional",
    description: "Ideas, notas, aclaraciones",
    formats: "Escribe directamente",
    icon: AlignLeft,
    bg: "bg-accent-text-bg",
    fg: "text-accent-text-fg",
  },
] as const;

const DESCRIPTION_MAX = 500;

function NewProjectForm() {
  const descriptionId = useId();
  const [description, setDescription] = useState("");
  const [selectedSource, setSelectedSource] = useState<string>("documentos");
  const [fileCount, setFileCount] = useState(0);

  return (
    <div className="mx-auto flex max-w-3xl flex-col gap-6 py-10">
      <div>
        <span className="text-[11px] font-semibold uppercase tracking-[0.18em] text-muted-foreground">
          Nuevo proyecto
        </span>
        <h1 className="mt-3 font-display text-3xl text-foreground sm:text-4xl">
          Comencemos a conocer tu proyecto
        </h1>
        <p className="mt-3 max-w-xl text-muted-foreground">
          Comparte tus ideas, entrevistas, documentos y notas. Nuestra IA
          analizará la información para ayudarte a identificar y estructurar
          los requisitos de tu sistema.
        </p>
      </div>

      <Card className="p-6 sm:p-8">
        <div className="flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <StepBadge number={1} />
            <h2 className="font-display text-xl text-foreground">
              Información general
            </h2>
          </div>
          <span className="hidden text-xs text-muted-foreground sm:block">
            Todos los campos son opcionales
          </span>
        </div>

        <div className="mt-6 grid gap-5 sm:grid-cols-2">
          <div className="flex flex-col gap-2">
            <Label htmlFor="project-name">Nombre del proyecto</Label>
            <Input id="project-name" placeholder="Ej. Plataforma de gestión..." />
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="project-type">Tipo de proyecto</Label>
            <select
              id="project-type"
              defaultValue=""
              className="h-11 rounded-sm border border-input bg-card px-3.5 text-[15px] text-foreground outline-none transition-colors focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/20"
            >
              <option value="" disabled>
                Selecciona una opción
              </option>
              <option value="web">Aplicación web</option>
              <option value="mobile">Aplicación móvil</option>
              <option value="interno">Sistema interno</option>
              <option value="otro">Otro</option>
            </select>
          </div>
        </div>

        <div className="mt-5 flex flex-col gap-2">
          <Label htmlFor={descriptionId}>Descripción breve</Label>
          <Textarea
            id={descriptionId}
            placeholder="Cuéntanos de qué se trata, cuál es el objetivo y cualquier contexto relevante..."
            maxLength={DESCRIPTION_MAX}
            value={description}
            onChange={(event) => setDescription(event.target.value)}
          />
          <span className="self-end text-xs text-muted-foreground">
            {description.length}/{DESCRIPTION_MAX}
          </span>
        </div>
      </Card>

      <Card className="p-6 sm:p-8">
        <div className="flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <StepBadge number={2} />
            <h2 className="font-display text-xl text-foreground">
              Agrega tus fuentes de información
            </h2>
          </div>
          <a
            href="#"
            className="hidden items-center gap-1.5 text-xs text-muted-foreground hover:text-foreground sm:inline-flex"
          >
            Ver formatos admitidos
            <ArrowRight className="size-3.5" />
          </a>
        </div>
        <p className="mt-1.5 text-sm text-muted-foreground">
          Puedes cargar una o varias fuentes. Cuanta más información,
          mejores resultados.
        </p>

        <div className="mt-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {sourceTypes.map((source) => {
            const selected = selectedSource === source.id;
            return (
              <button
                key={source.id}
                type="button"
                onClick={() => setSelectedSource(source.id)}
                className={cn(
                  "flex flex-col items-start gap-3 rounded-lg border p-4 text-left transition-colors",
                  selected
                    ? "border-primary border-dashed bg-secondary/40"
                    : "border-border hover:border-primary/40"
                )}
              >
                <span
                  className={cn(
                    "flex size-9 items-center justify-center rounded-md",
                    source.bg
                  )}
                >
                  <source.icon className={cn("size-4", source.fg)} />
                </span>
                <span>
                  <span className="block text-sm font-medium text-foreground">
                    {source.label}
                  </span>
                  <span className="mt-0.5 block text-xs text-muted-foreground">
                    {source.description}
                  </span>
                </span>
                <span className="text-[11px] text-muted-foreground/80">
                  {source.formats}
                </span>
              </button>
            );
          })}
        </div>

        <label className="mt-5 flex cursor-pointer flex-col items-center gap-3 rounded-lg border border-dashed border-border px-6 py-10 text-center transition-colors hover:border-primary/40">
          <input
            type="file"
            multiple
            className="sr-only"
            onChange={(event) => setFileCount(event.target.files?.length ?? 0)}
          />
          <UploadCloud className="size-6 text-muted-foreground" />
          <span className="text-sm text-foreground">
            Arrastra y suelta tus archivos aquí
          </span>
          <span className="text-xs text-muted-foreground">
            {fileCount > 0
              ? `${fileCount} archivo${fileCount === 1 ? "" : "s"} seleccionado${fileCount === 1 ? "" : "s"}`
              : "o haz clic para seleccionarlos"}
          </span>
          <Button type="button" size="sm" asChild>
            <span>Seleccionar archivos</span>
          </Button>
        </label>
      </Card>

      <div className="flex flex-col items-end gap-2 pt-2">
        <Button size="lg">
          <Sparkles />
          Analizar fuentes con IA
          <ArrowRight />
        </Button>
        <p className="text-xs text-muted-foreground">
          Serás llevado a una vista para revisar y validar los requisitos
          identificados.
        </p>
      </div>
    </div>
  );
}

export { NewProjectForm };
