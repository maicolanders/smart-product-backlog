import type { Metadata } from "next";

import { PrioritizationReview } from "@/components/prioritization/prioritization-review";

import { requireStageReached } from "@/lib/api/pipeline.server";

export const metadata: Metadata = {
  title: "Priorización del backlog — ReQubo",
};

type PageProps = {
  params: Promise<{ id: string }>;
};

export default async function PrioritizationPage({ params }: PageProps) {
  const { id } = await params;
  await requireStageReached(id, 4);
  return <PrioritizationReview projectId={id} />;
}
