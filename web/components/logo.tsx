import { cn } from "@/lib/utils";

function LogoMark({ className }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 32 32"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={cn("text-primary", className)}
      aria-hidden="true"
    >
      <path d="M16 2 L28 16 L16 30 L10 24 L18 16 L10 8 Z" fill="currentColor" />
      <path d="M4 16 L10 8 L10 24 Z" fill="currentColor" opacity="0.55" />
    </svg>
  );
}

function Logo({
  className,
  tagline = false,
}: {
  className?: string;
  tagline?: boolean;
}) {
  return (
    <div className={cn("flex items-center gap-2.5", className)}>
      <LogoMark className="size-7 shrink-0" />
      <div className="flex flex-col leading-none">
        <span className="font-display text-xl text-foreground">ReQubo</span>
        {tagline && (
          <span className="text-xs text-muted-foreground leading-snug mt-1">
            Ideas que se convierten
            <br />
            en software
          </span>
        )}
      </div>
    </div>
  );
}

export { Logo, LogoMark };
