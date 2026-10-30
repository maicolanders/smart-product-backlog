import type { ApiFactorRubric } from "@/lib/api/estimation";

// Escala común de los factores que valora el agente (etapas 3 y 4).
export const factorValues = [1, 2, 3, 4, 5];

export function formatNumber(value: number) {
  return value.toLocaleString("es", { maximumFractionDigits: 2 });
}

// Qué significa un valor de la escala según las anclas 1 / 3 / 5 del factor.
export function anchorFor(rubric: ApiFactorRubric, value: number | null): string | null {
  if (value === null) return null;
  if (value <= 1) return rubric.low;
  if (value === 2) return `Entre «${rubric.low}» y «${rubric.mid}»`;
  if (value === 3) return rubric.mid;
  if (value === 4) return `Entre «${rubric.mid}» y «${rubric.high}»`;
  return rubric.high;
}
