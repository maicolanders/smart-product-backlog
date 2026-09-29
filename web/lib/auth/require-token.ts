import "server-only";

import { cookies } from "next/headers";

import { SESSION_COOKIE } from "@/lib/auth/cookie";

// Uso exclusivo de Route Handlers que hacen de proxy hacia la API: el
// backend es quien valida el token en cada llamada, esto solo lo recupera
// de la cookie httpOnly para reenviarlo como Authorization: Bearer.
export async function getSessionToken(): Promise<string | null> {
  const cookieStore = await cookies();
  return cookieStore.get(SESSION_COOKIE)?.value ?? null;
}
