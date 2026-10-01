import type { Metadata } from "next";

import { ClassificationReview } from "@/components/classification/classification-review";

export const metadata: Metadata = {
  title: "Clasificación de historias — ReQubo",
};

type PageProps = {
  params: Promise<{ id: string }>;
};

export default async function ClassificationPage({ params }: PageProps) {
  const { id } = await params;
  return <ClassificationReview projectId={id} />;
}
