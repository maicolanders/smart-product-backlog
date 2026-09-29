import "server-only";

import { cookies } from "next/headers";

import type { ApiUser } from "@/lib/api/types";
import { API_INTERNAL_URL, SESSION_COOKIE } from "@/lib/auth/cookie";

export async function getSessionUser(): Promise<ApiUser | null> {
  const cookieStore = await cookies();
  const token = cookieStore.get(SESSION_COOKIE)?.value;
  if (!token) return null;

  try {
    const response = await fetch(`${API_INTERNAL_URL}/api/v1/auth/me`, {
      headers: { Authorization: `Bearer ${token}` },
      cache: "no-store",
    });
    if (!response.ok) return null;
    return (await response.json()) as ApiUser;
  } catch {
    return null;
  }
}
