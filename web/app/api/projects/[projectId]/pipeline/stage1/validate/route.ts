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
  const body = await request.json();

  const backendResponse = await fetch(
    `${API_INTERNAL_URL}/api/v1/projects/${projectId}/pipeline/stage1/validate`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(body),
    }
  );

  const data = await backendResponse.json();
  return NextResponse.json(data, { status: backendResponse.status });
}
