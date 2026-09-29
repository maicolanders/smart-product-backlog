export const SESSION_COOKIE = "spb_session";

// server-only: URL con la que el servidor de Next.js llama al backend
// directamente (dentro de la red de Docker es http://api:8000; fuera de
// Docker, http://localhost:8000). Nunca se expone al navegador —
// distinto de NEXT_PUBLIC_API_URL.
export const API_INTERNAL_URL = process.env.API_INTERNAL_URL ?? "http://localhost:8000";
