import * as React from "react";
import { Slot } from "@radix-ui/react-slot";
import { cva, type VariantProps } from "class-variance-authority";

import { cn } from "@/lib/utils";

const buttonVariants = cva(
  "inline-flex items-center justify-center gap-2 whitespace-nowrap text-sm font-medium cursor-pointer transition-[color,background-color,border-color,box-shadow,transform] active:scale-[0.97] duration-200 disabled:pointer-events-none disabled:opacity-50 [&_svg]:pointer-events-none [&_svg]:shrink-0 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background",
  {
    variants: {
      variant: {
        default:
          "bg-gradient-primary text-primary-foreground rounded-full shadow-card hover:-translate-y-px hover:shadow-hover hover:brightness-110",
        secondary:
          "bg-secondary text-secondary-foreground rounded-full hover:bg-border hover:-translate-y-px",
        outline:
          "border border-border-strong bg-card text-foreground rounded-full shadow-card hover:-translate-y-px hover:border-foreground/25 hover:bg-secondary hover:shadow-hover",
        destructive:
          "border border-danger-fg/25 bg-card text-danger-fg rounded-full hover:-translate-y-px hover:bg-danger-bg",
        ghost:
          "bg-transparent text-foreground rounded-full hover:bg-secondary",
        link: "text-foreground underline-offset-4 hover:underline p-0 h-auto",
      },
      size: {
        default: "h-10 px-5 [&_svg]:size-4",
        sm: "h-8 px-3.5 text-[13px] [&_svg]:size-3.5",
        lg: "h-11 px-7 text-[15px] [&_svg]:size-4",
        icon: "h-9 w-9 rounded-full [&_svg]:size-4",
        "icon-sm": "h-8 w-8 rounded-full [&_svg]:size-3.5",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "default",
    },
  }
);

function Button({
  className,
  variant,
  size,
  asChild = false,
  ...props
}: React.ComponentProps<"button"> &
  VariantProps<typeof buttonVariants> & { asChild?: boolean }) {
  const Comp = asChild ? Slot : "button";

  return (
    <Comp
      data-slot="button"
      className={cn(buttonVariants({ variant, size, className }))}
      {...props}
    />
  );
}

export { Button, buttonVariants };
