import type { Metadata } from "next";

import { TechnicalSpecView } from "@/components/spec/technical-spec-view";
import { getTechnicalSpec } from "@/lib/api/insights.server";
import { requireFinalBacklog } from "@/lib/api/pipeline.server";

export const metadata: Metadata = {
  title: "Spec técnica — ReQubo",
};

type PageProps = {
  params: Promise<{ id: string }>;
};

export default async function TechnicalSpecPage({ params }: PageProps) {
  const { id } = await params;
  await requireFinalBacklog(id);
  return <TechnicalSpecView initialSpec={await getTechnicalSpec(id)} />;
}
