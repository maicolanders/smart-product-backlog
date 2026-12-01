import { cn } from "@/lib/utils";

// Bloque de carga con brillo animado; da la forma del contenido que llega.
function Skeleton({ className, ...props }: React.ComponentProps<"div">) {
  return (
    <div aria-hidden="true" className={cn("skeleton rounded-md", className)} {...props} />
  );
}

// Esqueleto genérico de página: encabezado, fila de KPIs y un bloque de contenido.
function PageSkeleton({ tiles = 4 }: { tiles?: number }) {
  return (
    <div className="mx-auto flex max-w-5xl flex-col gap-6 py-6" role="status" aria-label="Cargando">
      <div className="flex flex-col gap-3">
        <Skeleton className="h-3 w-24" />
        <Skeleton className="h-9 w-72 max-w-full" />
        <Skeleton className="h-4 w-96 max-w-full" />
      </div>
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {Array.from({ length: tiles }, (_, i) => (
          <Skeleton key={i} className="h-[88px] rounded-lg" />
        ))}
      </div>
      <Skeleton className="h-64 rounded-lg" />
      <span className="sr-only">Cargando…</span>
    </div>
  );
}

export { PageSkeleton, Skeleton };
