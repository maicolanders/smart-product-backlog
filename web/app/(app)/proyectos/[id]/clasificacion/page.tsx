import type { Metadata } from "next";

import { ClassificationReview } from "@/components/classification/classification-review";

import { requireStageReached } from "@/lib/api/pipeline.server";

export const metadata: Metadata = {
  title: "Clasificación de historias — ReQubo",
};

type PageProps = {
  params: Promise<{ id: string }>;
};

export default async function ClassificationPage({ params }: PageProps) {
  const { id } = await params;
  await requireStageReached(id, 2);
  return <ClassificationReview projectId={id} />;
}
