import { NextResponse } from "next/server";

import { API_INTERNAL_URL } from "@/lib/auth/cookie";
import { getSessionToken } from "@/lib/auth/require-token";

type RouteContext = { params: Promise<{ projectId: string }> };

export async function POST(request: Request, { params }: RouteContext) {
  const token = await getSessionToken();
  if (!token) {
    return NextResponse.json({ detail: "No autenticado" }, { status: 401 });
  }
  const { projectId } = await params;

  // Reenvía el multipart/form-data tal cual llegó (archivo + campo "type").
  const incomingForm = await request.formData();

  const backendResponse = await fetch(
    `${API_INTERNAL_URL}/api/v1/projects/${projectId}/sources`,
    {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
      body: incomingForm,
    }
  );

  const data = await backendResponse.json();
  return NextResponse.json(data, { status: backendResponse.status });
}

export async function GET(_request: Request, { params }: RouteContext) {
  const token = await getSessionToken();
  if (!token) {
    return NextResponse.json({ detail: "No autenticado" }, { status: 401 });
  }
  const { projectId } = await params;

  const backendResponse = await fetch(
    `${API_INTERNAL_URL}/api/v1/projects/${projectId}/sources`,
    {
      headers: { Authorization: `Bearer ${token}` },
      cache: "no-store",
    }
  );

  const data = await backendResponse.json();
  return NextResponse.json(data, { status: backendResponse.status });
}
