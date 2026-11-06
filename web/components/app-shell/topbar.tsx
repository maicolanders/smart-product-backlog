import { Bell } from "lucide-react";

import type { ApiUser } from "@/lib/api/types";
import { Button } from "@/components/ui/button";
import { MobileNav } from "@/components/app-shell/mobile-nav";
import { UserMenu } from "@/components/app-shell/user-menu";

function Topbar({ user }: { user: ApiUser }) {
  return (
    <header className="flex items-center justify-between gap-3 px-4 py-3 sm:px-8 print:hidden">
      <MobileNav />
      <div className="ml-auto flex items-center gap-3">
        <Button
          variant="ghost"
          size="icon"
          aria-label="Notificaciones"
          className="bg-secondary/60"
        >
          <Bell className="size-4" />
        </Button>
        <UserMenu
          user={{
            firstName: user.first_name,
            lastName: user.last_name,
            email: user.email,
          }}
        />
      </div>
    </header>
  );
}

export { Topbar };
