// Presentación de las categorías MoSCoW, compartida por cliente y servidor.

export const MOSCOW_ORDER = ["Must", "Should", "Could", "Won't"] as const;

export const moscowBadgeVariant = {
  Must: "danger",
  Should: "warning",
  Could: "info",
  "Won't": "default",
} as const;

export const moscowBarClass: Record<(typeof MOSCOW_ORDER)[number], string> = {
  Must: "bg-danger-fg",
  Should: "bg-warning-fg",
  Could: "bg-info-fg",
  "Won't": "bg-muted-foreground/50",
};
