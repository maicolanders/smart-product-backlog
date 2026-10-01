import type { Metadata } from "next";

import { BacklogReview } from "@/components/backlog/backlog-review";

export const metadata: Metadata = {
  title: "Revisión del backlog — ReQubo",
};

type PageProps = {
  params: Promise<{ id: string }>;
};

export default async function BacklogReviewPage({ params }: PageProps) {
  const { id } = await params;
  return <BacklogReview projectId={id} />;
}
