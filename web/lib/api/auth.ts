import { ApiError } from "@/lib/api/client";
import type { ApiUser } from "@/lib/api/types";

export type RegisterPayload = {
  firstName: string;
  lastName: string;
  email: string;
  password: string;
};

export type LoginPayload = {
  email: string;
  password: string;
};

type ErrorBody = { detail?: string | { msg?: string }[] };

function errorMessage(body: ErrorBody | null): string {
  if (!body?.detail) return "Ocurrió un error inesperado. Intenta de nuevo.";
  if (typeof body.detail === "string") return body.detail;
  return body.detail[0]?.msg ?? "Los datos ingresados no son válidos.";
}

// Llama a las rutas internas de Next.js (app/api/auth/*), no al backend
// directamente: son las que setean/limpian la cookie httpOnly de sesión.
async function post<T>(path: string, body: unknown): Promise<T> {
  const response = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    throw new ApiError(errorMessage(data), response.status);
  }
  return data as T;
}

export function registerUser(payload: RegisterPayload): Promise<{ user: ApiUser }> {
  return post("/api/auth/register", {
    first_name: payload.firstName,
    last_name: payload.lastName,
    email: payload.email,
    password: payload.password,
  });
}

export function loginUser(payload: LoginPayload): Promise<{ user: ApiUser }> {
  return post("/api/auth/login", payload);
}

export function logoutUser(): Promise<{ ok: true }> {
  return post("/api/auth/logout", {});
}
