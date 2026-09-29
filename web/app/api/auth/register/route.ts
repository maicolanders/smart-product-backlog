import { NextResponse } from "next/server";
import { cookies } from "next/headers";

import { API_INTERNAL_URL, SESSION_COOKIE } from "@/lib/auth/cookie";
import type { ApiTokenResponse } from "@/lib/api/types";

export async function POST(request: Request) {
  const body = await request.json();

  const registerResponse = await fetch(`${API_INTERNAL_URL}/api/v1/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  const registerData = await registerResponse.json();

  if (!registerResponse.ok) {
    return NextResponse.json(registerData, { status: registerResponse.status });
  }

  // La cuenta quedó creada; iniciamos sesión de inmediato con las mismas
  // credenciales para no pedirle al usuario que las vuelva a escribir.
  const loginResponse = await fetch(`${API_INTERNAL_URL}/api/v1/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: body.email, password: body.password }),
  });

  const loginData = await loginResponse.json();

  if (!loginResponse.ok) {
    // La cuenta sí se creó; que inicie sesión manualmente desde /login.
    return NextResponse.json(registerData, { status: 201 });
  }

  const { access_token, user } = loginData as ApiTokenResponse;

  const cookieStore = await cookies();
  cookieStore.set(SESSION_COOKIE, access_token, {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax",
    path: "/",
    maxAge: 60 * 60,
  });

  return NextResponse.json({ user }, { status: 201 });
}
