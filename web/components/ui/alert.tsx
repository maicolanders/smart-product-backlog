import * as React from "react";
import { AlertCircle, AlertTriangle, CheckCircle2, Info } from "lucide-react";
import { cva, type VariantProps } from "class-variance-authority";

import { cn } from "@/lib/utils";

const alertVariants = cva(
  "flex items-start gap-2.5 rounded-md border px-3.5 py-2.5 text-sm [&>svg]:mt-0.5 [&>svg]:size-4 [&>svg]:shrink-0",
  {
    variants: {
      variant: {
        error: "border-danger-fg/15 bg-danger-bg text-danger-fg",
        warning: "border-warning-fg/15 bg-warning-bg text-warning-fg",
        success: "border-success-fg/15 bg-success-bg text-success-fg",
        info: "border-info-fg/15 bg-info-bg text-info-fg",
      },
    },
    defaultVariants: { variant: "error" },
  }
);

const icons = {
  error: AlertCircle,
  warning: AlertTriangle,
  success: CheckCircle2,
  info: Info,
};

function Alert({
  className,
  variant,
  children,
  ...props
}: React.ComponentProps<"div"> & VariantProps<typeof alertVariants>) {
  const Icon = icons[variant ?? "error"];
  return (
    <div
      role={variant === "error" || !variant ? "alert" : "status"}
      className={cn(alertVariants({ variant, className }))}
      {...props}
    >
      <Icon />
      <div className="min-w-0 flex-1">{children}</div>
    </div>
  );
}

export { Alert };
