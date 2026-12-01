import type { ReactNode } from "react";

import { Card } from "@/components/ui/card";

function AuthCard({
  title,
  description,
  children,
  footer,
}: {
  title: string;
  description: string;
  children: ReactNode;
  footer: ReactNode;
}) {
  return (
    <Card className="w-full max-w-md bg-card/85 p-7 shadow-float backdrop-blur-xl sm:p-9">
      <h1 className="font-display text-2xl text-foreground sm:text-[1.75rem]">
        {title}
      </h1>
      <p className="mt-2 text-sm text-muted-foreground">{description}</p>

      <div className="mt-7">{children}</div>

      <div className="mt-7 border-t border-border pt-5 text-center text-sm text-muted-foreground">
        {footer}
      </div>
    </Card>
  );
}

export { AuthCard };
