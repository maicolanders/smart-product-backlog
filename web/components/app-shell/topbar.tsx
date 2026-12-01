import { Bell } from "lucide-react";

import type { ApiUser } from "@/lib/api/types";
import { Button } from "@/components/ui/button";
import { MobileNav } from "@/components/app-shell/mobile-nav";
import { UserMenu } from "@/components/app-shell/user-menu";
import { CommandPalette } from "@/components/app-shell/command-palette";
import { ThemeToggle } from "@/components/app-shell/theme-toggle";

function Topbar({ user }: { user: ApiUser }) {
  return (
    <header className="glass sticky top-0 z-30 flex items-center justify-between gap-3 border-b border-border/60 px-4 py-3 sm:px-8 print:hidden">
      <MobileNav />
      <CommandPalette />
      <div className="ml-auto flex items-center gap-2 sm:gap-3">
        <ThemeToggle />
        <Button
          variant="ghost"
          size="icon"
          aria-label="Notificaciones"
          className="relative bg-secondary/60"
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
