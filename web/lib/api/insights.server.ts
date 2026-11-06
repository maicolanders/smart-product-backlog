import "server-only";

import type { ApiDashboard, ApiProjectReport, ApiTechnicalSpec } from "@/lib/api/insights";
import { serverGet } from "@/lib/api/server-fetch";

export function getProjectReport(
  projectId: string,
  velocity: number,
  sprintWeeks: number
): Promise<ApiProjectReport> {
  return serverGet<ApiProjectReport>(
    `/projects/${projectId}/report?velocity=${velocity}&sprint_weeks=${sprintWeeks}`
  );
}

export function getTechnicalSpec(projectId: string): Promise<ApiTechnicalSpec> {
  return serverGet<ApiTechnicalSpec>(`/projects/${projectId}/spec`);
}

export function getDashboard(): Promise<ApiDashboard> {
  return serverGet<ApiDashboard>("/dashboard");
}
