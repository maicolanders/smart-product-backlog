import type { Metadata } from "next";

import { SmartBacklogReview } from "@/components/smart-backlog/smart-backlog-review";

import { requireStageReached } from "@/lib/api/pipeline.server";

export const metadata: Metadata = {
  title: "Smart Product Backlog — ReQubo",
};

type PageProps = {
  params: Promise<{ id: string }>;
};

export default async function SmartBacklogPage({ params }: PageProps) {
  const { id } = await params;
  await requireStageReached(id, 5);
  return <SmartBacklogReview projectId={id} />;
}
