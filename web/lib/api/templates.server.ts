import "server-only";

import { serverGet } from "@/lib/api/server-fetch";
import type { PrioritizationMethod } from "@/lib/api/prioritization";

export type ApiProjectTemplate = {
  key: string;
  name: string;
  summary: string;
  project_type: string;
  prioritization_method: PrioritizationMethod;
  prioritization_method_label: string;
  // Texto inicial de la descripción; el usuario lo completa.
  description: string;
  suggested_sources: string[];
};

export function getProjectTemplates(): Promise<ApiProjectTemplate[]> {
  return serverGet<ApiProjectTemplate[]>("/projects/templates");
}
