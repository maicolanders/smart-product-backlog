import { NextResponse } from "next/server";

import { API_INTERNAL_URL } from "@/lib/auth/cookie";
import { getSessionToken } from "@/lib/auth/require-token";

type RouteContext = { params: Promise<{ projectId: string; storyId: string }> };

export async function PATCH(request: Request, { params }: RouteContext) {
  const token = await getSessionToken();
  if (!token) {
    return NextResponse.json({ detail: "No autenticado" }, { status: 401 });
  }
  const { projectId, storyId } = await params;
  const body = await request.json();

  const backendResponse = await fetch(
    `${API_INTERNAL_URL}/api/v1/projects/${projectId}/stories/${storyId}`,
    {
      method: "PATCH",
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

export async function DELETE(_request: Request, { params }: RouteContext) {
  const token = await getSessionToken();
  if (!token) {
    return NextResponse.json({ detail: "No autenticado" }, { status: 401 });
  }
  const { projectId, storyId } = await params;

  const backendResponse = await fetch(
    `${API_INTERNAL_URL}/api/v1/projects/${projectId}/stories/${storyId}`,
    {
      method: "DELETE",
      headers: { Authorization: `Bearer ${token}` },
    }
  );

  if (backendResponse.status === 204) {
    return new NextResponse(null, { status: 204 });
  }
  const data = await backendResponse.json();
  return NextResponse.json(data, { status: backendResponse.status });
}
