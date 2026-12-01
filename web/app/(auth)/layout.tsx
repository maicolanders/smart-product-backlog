import Link from "next/link";
import type { ReactNode } from "react";

import { Logo } from "@/components/logo";
import { ThemeToggle } from "@/components/app-shell/theme-toggle";

export default function AuthLayout({ children }: { children: ReactNode }) {
  return (
    <div className="relative flex min-h-screen flex-col items-center justify-center overflow-hidden px-6 py-16">
      <span className="pointer-events-none absolute -left-32 -top-32 size-[28rem] rounded-full bg-brand/10 blur-3xl" />
      <span className="pointer-events-none absolute -bottom-40 -right-24 size-[32rem] rounded-full bg-accent-audio-fg/10 blur-3xl" />
      <div className="absolute right-4 top-4">
        <ThemeToggle />
      </div>
      <Link href="/" className="relative mb-10 transition-transform hover:scale-[1.02]">
        <Logo />
      </Link>
      <div className="relative flex w-full animate-fade-up justify-center">{children}</div>
    </div>
  );
}
