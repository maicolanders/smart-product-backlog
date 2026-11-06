"use client";

import { Printer } from "lucide-react";

import { Button } from "@/components/ui/button";

// El navegador permite guardar el reporte como PDF desde el diálogo de impresión.
function PrintButton() {
  return (
    <Button variant="outline" onClick={() => window.print()} className="print:hidden">
      <Printer />
      Imprimir / PDF
    </Button>
  );
}

export { PrintButton };
