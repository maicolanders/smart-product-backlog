import { NextResponse } from "next/server";

import { API_INTERNAL_URL } from "@/lib/auth/cookie";
import { getSessionToken } from "@/lib/auth/require-token";

type RouteContext = { params: Promise<{ projectId: string }> };

// Generación con IA: una llamada al agente por épica, puede tardar.
export const maxDuration = 300;

export async function POST(request: Request, { params }: RouteContext) {
  const token = await getSessionToken();
  if (!token) {
    return NextResponse.json({ detail: "No autenticado" }, { status: 401 });
  }
  const { projectId } = await params;
  const epicId = new URL(request.url).searchParams.get("epic_id");
  const query = epicId ? `?epic_id=${encodeURIComponent(epicId)}` : "";

  const backendResponse = await fetch(
    `${API_INTERNAL_URL}/api/v1/projects/${projectId}/spec${query}`,
    {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
    }
  );

  const data = await backendResponse.json();
  return NextResponse.json(data, { status: backendResponse.status });
}
