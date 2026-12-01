import { cn } from "@/lib/utils";

function StepBadge({
  number,
  className,
}: {
  number: number;
  className?: string;
}) {
  return (
    <span
      className={cn(
        "flex size-7 shrink-0 items-center justify-center rounded-full bg-gradient-primary text-sm shadow-card font-medium text-primary-foreground",
        className
      )}
    >
      {number}
    </span>
  );
}

export { StepBadge };
