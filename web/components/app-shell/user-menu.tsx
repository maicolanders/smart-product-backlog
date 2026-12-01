"use client";

import Image from "next/image";
import { useRouter } from "next/navigation";
import { UserRound, Settings, LogOut } from "lucide-react";

import { cn } from "@/lib/utils";
import type { AppUser } from "@/lib/types";
import { logoutUser } from "@/lib/api/auth";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";

function initials(user: AppUser) {
  return `${user.firstName[0] ?? ""}${user.lastName[0] ?? ""}`.toUpperCase();
}

function UserAvatar({ user, className }: { user: AppUser; className?: string }) {
  if (user.avatarUrl) {
    return (
      <Image
        src={user.avatarUrl}
        alt={`${user.firstName} ${user.lastName}`}
        width={36}
        height={36}
        className={cn("size-9 shrink-0 rounded-full object-cover", className)}
      />
    );
  }

  return (
    <span
      className={cn(
        "flex size-9 shrink-0 items-center justify-center rounded-full bg-gradient-primary text-sm font-medium text-primary-foreground ring-2 ring-background shadow-card",
        className
      )}
    >
      {initials(user)}
    </span>
  );
}

function UserMenu({ user }: { user: AppUser }) {
  const router = useRouter();

  async function handleLogout() {
    await logoutUser();
    router.push("/login");
    router.refresh();
  }

  return (
    <DropdownMenu>
      <DropdownMenuTrigger className="flex items-center gap-3 rounded-full py-1 pl-1 pr-1 outline-none transition-colors hover:bg-secondary focus-visible:ring-2 focus-visible:ring-ring sm:pr-3">
        <UserAvatar user={user} />
        <span className="hidden text-left leading-tight sm:block">
          <span className="block text-xs text-muted-foreground">Hola,</span>
          <span className="block text-sm font-medium text-foreground">
            {user.firstName}
          </span>
        </span>
      </DropdownMenuTrigger>

      <DropdownMenuContent>
        <DropdownMenuLabel>
          <span className="block text-sm font-medium text-foreground">
            {user.firstName} {user.lastName}
          </span>
          <span className="block truncate text-xs text-muted-foreground">
            {user.email}
          </span>
        </DropdownMenuLabel>
        <DropdownMenuSeparator />
        <DropdownMenuItem>
          <UserRound />
          Mi perfil
        </DropdownMenuItem>
        <DropdownMenuItem>
          <Settings />
          Configuración
        </DropdownMenuItem>
        <DropdownMenuSeparator />
        <DropdownMenuItem variant="destructive" onClick={handleLogout}>
          <LogOut />
          Cerrar sesión
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}

export { UserMenu, UserAvatar };
