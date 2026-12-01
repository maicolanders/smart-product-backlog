import { NextResponse } from "next/server";

import { API_INTERNAL_URL } from "@/lib/auth/cookie";
import { getSessionToken } from "@/lib/auth/require-token";

// Proxy autenticado de todo el módulo Scrum (sprints, ceremonias, métricas).
type RouteContext = { params: Promise<{ projectId: string; path?: string[] }> };

async function proxy(request: Request, { params }: RouteContext) {
  const token = await getSessionToken();
  if (!token) {
    return NextResponse.json({ detail: "No autenticado" }, { status: 401 });
  }
  const { projectId, path = [] } = await params;
  const suffix = path.map(encodeURIComponent).join("/");
  const search = new URL(request.url).search;
  const hasBody = request.method !== "GET" && request.method !== "DELETE";

  const backendResponse = await fetch(
    `${API_INTERNAL_URL}/api/v1/projects/${encodeURIComponent(projectId)}/scrum${
      suffix ? `/${suffix}` : ""
    }${search}`,
    {
      method: request.method,
      headers: {
        Authorization: `Bearer ${token}`,
        ...(hasBody ? { "Content-Type": "application/json" } : {}),
      },
      body: hasBody ? await request.text() : undefined,
      cache: "no-store",
    }
  );

  if (backendResponse.status === 204) {
    return new NextResponse(null, { status: 204 });
  }
  // Descargas (CSV): se reenvían tal cual, con su nombre de archivo.
  const disposition = backendResponse.headers.get("Content-Disposition");
  if (backendResponse.ok && disposition) {
    return new NextResponse(backendResponse.body, {
      status: 200,
      headers: {
        "Content-Type": backendResponse.headers.get("Content-Type") ?? "application/octet-stream",
        "Content-Disposition": disposition,
      },
    });
  }
  const data = await backendResponse.json().catch(() => null);
  return NextResponse.json(data, { status: backendResponse.status });
}

export { proxy as GET, proxy as POST, proxy as PUT, proxy as PATCH, proxy as DELETE };
