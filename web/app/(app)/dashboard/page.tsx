import type { Metadata } from "next";

import { PortfolioDashboard } from "@/components/dashboard/portfolio-dashboard";
import { getDashboard } from "@/lib/api/insights.server";

export const metadata: Metadata = {
  title: "Dashboard — ReQubo",
};

export default async function DashboardPage() {
  return <PortfolioDashboard dashboard={await getDashboard()} />;
}
