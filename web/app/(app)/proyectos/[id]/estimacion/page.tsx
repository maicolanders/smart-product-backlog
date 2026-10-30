import type { Metadata } from "next";

import { EstimationReview } from "@/components/estimation/estimation-review";

import { requireStageReached } from "@/lib/api/pipeline.server";

export const metadata: Metadata = {
  title: "Estimación de esfuerzo — ReQubo",
};

type PageProps = {
  params: Promise<{ id: string }>;
};

export default async function EstimationPage({ params }: PageProps) {
  const { id } = await params;
  await requireStageReached(id, 3);
  return <EstimationReview projectId={id} />;
}
