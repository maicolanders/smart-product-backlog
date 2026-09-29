"use client";

import { useId, useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowRight, AlertCircle } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { PasswordInput } from "@/components/auth/password-input";
import { loginUser } from "@/lib/api/auth";
import { ApiError } from "@/lib/api/client";
import { saveSession } from "@/lib/auth/session";

export type LoginValues = {
  email: string;
  password: string;
};

function LoginForm({
  onSuccess,
}: {
  onSuccess?: (values: LoginValues) => void;
}) {
  const router = useRouter();
  const emailId = useId();
  const passwordId = useId();
  const [values, setValues] = useState<LoginValues>({ email: "", password: "" });
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setSubmitting(true);

    try {
      const { access_token, user } = await loginUser(values);
      saveSession(access_token, user);
      onSuccess?.(values);
      router.push("/nuevo-proyecto");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "No pudimos iniciar sesión.");
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-5">
      {error && (
        <div className="flex items-start gap-2 rounded-md bg-destructive/10 px-3.5 py-3 text-sm text-destructive">
          <AlertCircle className="mt-0.5 size-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <div className="flex flex-col gap-2">
        <Label htmlFor={emailId}>Correo electrónico</Label>
        <Input
          id={emailId}
          name="email"
          type="email"
          autoComplete="email"
          required
          placeholder="tu@empresa.com"
          value={values.email}
          onChange={(e) => setValues((v) => ({ ...v, email: e.target.value }))}
        />
      </div>

      <div className="flex flex-col gap-2">
        <div className="flex items-center justify-between">
          <Label htmlFor={passwordId}>Contraseña</Label>
          <a href="#" className="text-xs text-muted-foreground hover:text-foreground">
            ¿Olvidaste tu contraseña?
          </a>
        </div>
        <PasswordInput
          id={passwordId}
          autoComplete="current-password"
          required
          placeholder="••••••••"
          minLength={8}
          value={values.password}
          onChange={(e) => setValues((v) => ({ ...v, password: e.target.value }))}
        />
      </div>

      <Button type="submit" size="lg" className="mt-2" disabled={submitting}>
        {submitting ? "Ingresando..." : "Iniciar sesión"}
        {!submitting && <ArrowRight />}
      </Button>
    </form>
  );
}

export { LoginForm };
