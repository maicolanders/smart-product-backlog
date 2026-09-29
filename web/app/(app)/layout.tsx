import type { ReactNode } from "react";

import { AuthGuard } from "@/components/app-shell/auth-guard";
import { Sidebar } from "@/components/app-shell/sidebar";
import { Topbar } from "@/components/app-shell/topbar";

export default function AppLayout({ children }: { children: ReactNode }) {
  return (
    <AuthGuard>
      <div className="flex min-h-screen">
        <Sidebar />
        <div className="flex min-w-0 flex-1 flex-col">
          <Topbar />
          <main className="flex-1 px-6 pb-16 sm:px-10">{children}</main>
        </div>
      </div>
    </AuthGuard>
  );
}
