import { ApiError } from "@/lib/api/client";

export type ApiUserSearchResult = {
  id: string;
  first_name: string;
  last_name: string;
  email: string;
};

type ErrorBody = { detail?: string | { msg?: string }[] };

function errorMessage(body: ErrorBody | null): string {
  if (!body?.detail) return "Ocurrió un error inesperado. Intenta de nuevo.";
  if (typeof body.detail === "string") return body.detail;
  return body.detail[0]?.msg ?? "Los datos ingresados no son válidos.";
}

export async function searchUserByEmail(email: string): Promise<ApiUserSearchResult> {
  const response = await fetch(`/api/users/search?email=${encodeURIComponent(email)}`, {
    cache: "no-store",
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(errorMessage(data), response.status);
  return data as ApiUserSearchResult;
}
