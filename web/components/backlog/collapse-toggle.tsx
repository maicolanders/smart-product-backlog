import { ChevronDown } from "lucide-react";

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

// Botón para colapsar o desplegar las historias de una épica.
function CollapseToggle({
  isOpen,
  onToggle,
  controls,
}: {
  isOpen: boolean;
  onToggle: () => void;
  controls: string;
}) {
  return (
    <Button
      type="button"
      variant="ghost"
      size="icon-sm"
      onClick={onToggle}
      aria-expanded={isOpen}
      aria-controls={controls}
      aria-label={isOpen ? "Colapsar historias" : "Desplegar historias"}
      className="shrink-0 text-muted-foreground hover:text-foreground"
    >
      <ChevronDown className={cn("transition-transform", !isOpen && "-rotate-90")} />
    </Button>
  );
}

export { CollapseToggle };
