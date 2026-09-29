import { NextResponse } from "next/server";
import { cookies } from "next/headers";

import { API_INTERNAL_URL, SESSION_COOKIE } from "@/lib/auth/cookie";
import type { ApiTokenResponse } from "@/lib/api/types";

export async function POST(request: Request) {
  const body = await request.json();

  const backendResponse = await fetch(`${API_INTERNAL_URL}/api/v1/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  const data = await backendResponse.json();

  if (!backendResponse.ok) {
    return NextResponse.json(data, { status: backendResponse.status });
  }

  const { access_token, user } = data as ApiTokenResponse;

  const cookieStore = await cookies();
  cookieStore.set(SESSION_COOKIE, access_token, {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax",
    path: "/",
    maxAge: 60 * 60, // debe coincidir con JWT_EXPIRE_MINUTES del backend
  });

  return NextResponse.json({ user });
}
