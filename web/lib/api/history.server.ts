import "server-only";

import { serverGet } from "@/lib/api/server-fetch";

export type ValidationDecision = "approved" | "rejected";

export type ApiValidationHistoryItem = {
  id: string;
  project_id: string;
  project_name: string;
  stage_number: number;
  decision: ValidationDecision;
  changes: string | null;
  validated_by: string;
  validated_at: string;
};

export type ApiValidationHistory = {
  items: ApiValidationHistoryItem[];
  total: number;
  page: number;
  page_size: number;
};

export function getValidationHistory(params: {
  decision?: ValidationDecision;
  page: number;
  pageSize: number;
}): Promise<ApiValidationHistory> {
  const query = new URLSearchParams({
    page: String(params.page),
    page_size: String(params.pageSize),
  });
  if (params.decision) query.set("decision", params.decision);
  return serverGet<ApiValidationHistory>(`/history/validations?${query.toString()}`);
}
