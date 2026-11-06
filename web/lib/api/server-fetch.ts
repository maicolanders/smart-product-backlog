import "server-only";

import { redirect } from "next/navigation";

import { API_INTERNAL_URL } from "@/lib/auth/cookie";
import { getSessionToken } from "@/lib/auth/require-token";

// GET autenticado al backend desde un Server Component.
export async function serverGet<T>(path: string): Promise<T> {
  const token = await getSessionToken();
  if (!token) redirect("/login");

  const response = await fetch(`${API_INTERNAL_URL}/api/v1${path}`, {
    headers: { Authorization: `Bearer ${token}` },
    cache: "no-store",
  });
  if (response.status === 401) redirect("/login");
  if (!response.ok) throw new Error(`Error ${response.status} al consultar ${path}`);
  return (await response.json()) as T;
}
