import { ApiError } from "@/lib/api/client";

export type ScrumRole =
  | "developer"
  | "scrum_master"
  | "product_owner"
  | "stakeholder"
  | "other";

export const scrumRoleLabels: Record<ScrumRole, string> = {
  developer: "Developer",
  scrum_master: "Scrum Master",
  product_owner: "Product Owner",
  stakeholder: "Stakeholder",
  other: "Otro",
};

export type ApiTeam = {
  id: string;
  name: string;
  description: string | null;
  created_at: string;
};

export type ApiTeamMember = {
  id: string;
  user_id: string;
  first_name: string;
  last_name: string;
  email: string;
  role: ScrumRole;
  joined_at: string;
};

export type ApiTeamDetail = ApiTeam & {
  members: ApiTeamMember[];
};

type ErrorBody = { detail?: string | { msg?: string }[] };

function errorMessage(body: ErrorBody | null): string {
  if (!body?.detail) return "Ocurrió un error inesperado. Intenta de nuevo.";
  if (typeof body.detail === "string") return body.detail;
  return body.detail[0]?.msg ?? "Los datos ingresados no son válidos.";
}

export type CreateTeamPayload = {
  name: string;
  description?: string;
  creator_role?: ScrumRole;
};

export async function createTeam(payload: CreateTeamPayload): Promise<ApiTeam> {
  const response = await fetch("/api/teams", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(errorMessage(data), response.status);
  return data as ApiTeam;
}

export async function listMyTeams(): Promise<ApiTeam[]> {
  const response = await fetch("/api/teams", { cache: "no-store" });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(errorMessage(data), response.status);
  return data as ApiTeam[];
}

export async function getTeamDetail(teamId: string): Promise<ApiTeamDetail> {
  const response = await fetch(`/api/teams/${teamId}`, { cache: "no-store" });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(errorMessage(data), response.status);
  return data as ApiTeamDetail;
}

export type AddTeamMemberPayload = {
  email: string;
  role: ScrumRole;
};

export async function addTeamMember(
  teamId: string,
  payload: AddTeamMemberPayload
): Promise<ApiTeamMember> {
  const response = await fetch(`/api/teams/${teamId}/members`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(errorMessage(data), response.status);
  return data as ApiTeamMember;
}
