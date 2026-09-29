"use client";

import { useId, useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowRight, AlertCircle } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { PasswordInput } from "@/components/auth/password-input";
import { loginUser, registerUser } from "@/lib/api/auth";
import { ApiError } from "@/lib/api/client";
import { saveSession } from "@/lib/auth/session";

export type RegisterValues = {
  firstName: string;
  lastName: string;
  email: string;
  password: string;
};

const EMPTY_VALUES: RegisterValues = {
  firstName: "",
  lastName: "",
  email: "",
  password: "",
};

function RegisterForm({
  onSuccess,
}: {
  onSuccess?: (values: RegisterValues) => void;
}) {
  const router = useRouter();
  const firstNameId = useId();
  const lastNameId = useId();
  const emailId = useId();
  const passwordId = useId();
  const [values, setValues] = useState<RegisterValues>(EMPTY_VALUES);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  function update<K extends keyof RegisterValues>(key: K, value: RegisterValues[K]) {
    setValues((v) => ({ ...v, [key]: value }));
  }

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setSubmitting(true);

    try {
      await registerUser(values);
      // La cuenta queda creada; iniciamos sesión de inmediato para no
      // pedirle al usuario que vuelva a escribir sus credenciales.
      const { access_token, user } = await loginUser({
        email: values.email,
        password: values.password,
      });
      saveSession(access_token, user);
      onSuccess?.(values);
      router.push("/nuevo-proyecto");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "No pudimos crear tu cuenta.");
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

      <div className="grid gap-5 sm:grid-cols-2">
        <div className="flex flex-col gap-2">
          <Label htmlFor={firstNameId}>Nombre</Label>
          <Input
            id={firstNameId}
            name="firstName"
            autoComplete="given-name"
            required
            placeholder="Juan"
            value={values.firstName}
            onChange={(e) => update("firstName", e.target.value)}
          />
        </div>
        <div className="flex flex-col gap-2">
          <Label htmlFor={lastNameId}>Apellido</Label>
          <Input
            id={lastNameId}
            name="lastName"
            autoComplete="family-name"
            required
            placeholder="Sánchez"
            value={values.lastName}
            onChange={(e) => update("lastName", e.target.value)}
          />
        </div>
      </div>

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
          onChange={(e) => update("email", e.target.value)}
        />
      </div>

      <div className="flex flex-col gap-2">
        <Label htmlFor={passwordId}>Contraseña</Label>
        <PasswordInput
          id={passwordId}
          autoComplete="new-password"
          required
          minLength={8}
          placeholder="Mínimo 8 caracteres"
          value={values.password}
          onChange={(e) => update("password", e.target.value)}
        />
      </div>

      <Button type="submit" size="lg" className="mt-2" disabled={submitting}>
        {submitting ? "Creando cuenta..." : "Crear cuenta"}
        {!submitting && <ArrowRight />}
      </Button>
    </form>
  );
}

export { RegisterForm };
