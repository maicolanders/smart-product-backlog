"use client";

import { useState, type ReactNode } from "react";
import { Check, Loader2, ShieldCheck, X } from "lucide-react";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";

// Barra de validación humana (HITL) de una etapa. Queda fija al pie de la
// pantalla para poder aprobar o rechazar sin recorrer toda la lista.
function HitlValidationBar({
  title,
  description,
  approveLabel,
  approveDisabled = false,
  rejectPlaceholder,
  error,
  isValidating,
  onApprove,
  onReject,
}: {
  title: string;
  description: ReactNode;
  approveLabel: string;
  approveDisabled?: boolean;
  rejectPlaceholder: string;
  error: string | null;
  isValidating: boolean;
  onApprove: () => void;
  // Devuelve true si el rechazo quedó registrado.
  onReject: (notes: string) => Promise<boolean>;
}) {
  const [showNotes, setShowNotes] = useState(false);
  const [notes, setNotes] = useState("");

  async function handleReject() {
    if (await onReject(notes)) {
      setShowNotes(false);
      setNotes("");
    }
  }

  return (
    <div className="sticky bottom-4 z-10 rounded-lg border border-card-border bg-card/90 p-4 shadow-float backdrop-blur-xl animate-in fade-in-0 slide-in-from-bottom-4 duration-500 sm:px-5">
      {showNotes && (
        <div className="mb-3 flex flex-col gap-1.5">
          <Label htmlFor="hitl-reject-notes">¿Qué le falta o sobra? (opcional)</Label>
          <Textarea
            id="hitl-reject-notes"
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            placeholder={rejectPlaceholder}
            className="min-h-20"
            autoFocus
          />
        </div>
      )}
      {error && <Alert className="mb-3">{error}</Alert>}

      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex min-w-0 items-start gap-3">
          <span className="hidden size-9 shrink-0 items-center justify-center rounded-full bg-secondary sm:flex">
            <ShieldCheck className="size-4 text-foreground" />
          </span>
          <div className="min-w-0">
            <h2 className="text-sm font-semibold text-foreground">{title}</h2>
            <p className="mt-0.5 text-[13px] text-muted-foreground">{description}</p>
          </div>
        </div>

        <div className="flex shrink-0 gap-2">
          {showNotes ? (
            <>
              <Button
                variant="ghost"
                className="flex-1 sm:flex-none"
                onClick={() => setShowNotes(false)}
                disabled={isValidating}
              >
                Cancelar
              </Button>
              <Button
                variant="destructive"
                className="flex-1 sm:flex-none"
                onClick={handleReject}
                disabled={isValidating}
              >
                {isValidating ? <Loader2 className="animate-spin" /> : <X />}
                Confirmar rechazo
              </Button>
            </>
          ) : (
            <>
              <Button
                variant="destructive"
                className="flex-1 sm:flex-none"
                onClick={() => setShowNotes(true)}
                disabled={isValidating}
              >
                <X /> Rechazar
              </Button>
              <Button
                className="flex-1 sm:flex-none"
                onClick={onApprove}
                disabled={isValidating || approveDisabled}
              >
                {isValidating ? <Loader2 className="animate-spin" /> : <Check />}
                {approveLabel}
              </Button>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export { HitlValidationBar };
