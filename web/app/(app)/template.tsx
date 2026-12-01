import type { ReactNode } from "react";

// Se vuelve a montar en cada navegación: da una entrada suave a cada página.
export default function AppTemplate({ children }: { children: ReactNode }) {
  return <div className="animate-fade-up">{children}</div>;
}
