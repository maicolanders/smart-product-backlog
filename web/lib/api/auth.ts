import { apiFetch } from "@/lib/api/client";
import type { ApiTokenResponse, ApiUser } from "@/lib/api/types";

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

export function registerUser(payload: RegisterPayload): Promise<ApiUser> {
  return apiFetch<ApiUser>("/api/v1/auth/register", {
    method: "POST",
    body: JSON.stringify({
      first_name: payload.firstName,
      last_name: payload.lastName,
      email: payload.email,
      password: payload.password,
    }),
  });
}

export function loginUser(payload: LoginPayload): Promise<ApiTokenResponse> {
  return apiFetch<ApiTokenResponse>("/api/v1/auth/login", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
