import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";

import { cn } from "@/lib/utils";

const badgeVariants = cva(
  "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium [&_svg]:size-3 [&_svg]:shrink-0 w-fit whitespace-nowrap transition-colors",
  {
    variants: {
      variant: {
        default: "bg-secondary text-secondary-foreground border-transparent",
        outline: "bg-transparent text-foreground border-border",
        success: "bg-success-bg text-success-fg border-transparent",
        warning: "bg-warning-bg text-warning-fg border-transparent",
        danger: "bg-danger-bg text-danger-fg border-transparent",
        info: "bg-info-bg text-info-fg border-transparent",
        ia: "bg-accent-ia-bg text-accent-ia-fg border-transparent",
        tradicional: "bg-accent-trad-bg text-accent-trad-fg border-transparent",
        eyebrow:
          "bg-transparent text-muted-foreground border-transparent uppercase tracking-[0.18em] text-[11px] px-0 py-0 font-semibold",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  }
);

function Badge({
  className,
  variant,
  ...props
}: React.ComponentProps<"span"> & VariantProps<typeof badgeVariants>) {
  return (
    <span
      data-slot="badge"
      className={cn(badgeVariants({ variant, className }))}
      {...props}
    />
  );
}

export { Badge, badgeVariants };
