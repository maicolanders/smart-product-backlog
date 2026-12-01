import { NextResponse } from "next/server";

import { API_INTERNAL_URL } from "@/lib/auth/cookie";
import { getSessionToken } from "@/lib/auth/require-token";

export async function GET(request: Request) {
  const token = await getSessionToken();
  if (!token) return NextResponse.json({ detail: "No autenticado" }, { status: 401 });

  const backendResponse = await fetch(
    `${API_INTERNAL_URL}/api/v1/dashboard/scrum-metrics/export${new URL(request.url).search}`,
    { headers: { Authorization: `Bearer ${token}` }, cache: "no-store" }
  );
  const disposition = backendResponse.headers.get("Content-Disposition");
  if (backendResponse.ok && disposition) {
    return new NextResponse(backendResponse.body, {
      headers: {
        "Content-Type": backendResponse.headers.get("Content-Type") ?? "application/octet-stream",
        "Content-Disposition": disposition,
      },
    });
  }
  return NextResponse.json(await backendResponse.json().catch(() => null), {
    status: backendResponse.status,
  });
}
