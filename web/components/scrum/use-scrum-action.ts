"use client";

import { useState, useTransition } from "react";
import { useRouter } from "next/navigation";

import { ApiError } from "@/lib/api/client";

// Ejecuta una mutación del módulo Scrum, expone su error y refresca los
// Server Components de la página al terminar.
export function useScrumAction() {
  const router = useRouter();
  const [pending, startTransition] = useTransition();
  const [error, setError] = useState<string | null>(null);

  function run(action: () => Promise<unknown>, onDone?: () => void) {
    setError(null);
    startTransition(async () => {
      try {
        await action();
        onDone?.();
        router.refresh();
      } catch (err) {
        setError(err instanceof ApiError ? err.message : "Ocurrió un error inesperado.");
      }
    });
  }

  return { run, pending, error, setError };
}
