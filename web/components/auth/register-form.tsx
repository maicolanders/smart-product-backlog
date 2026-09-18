"use client";

import { useId, useState } from "react";
import { ArrowRight } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { PasswordInput } from "@/components/auth/password-input";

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
  onSubmit,
}: {
  onSubmit?: (values: RegisterValues) => void;
}) {
  const firstNameId = useId();
  const lastNameId = useId();
  const emailId = useId();
  const passwordId = useId();
  const [values, setValues] = useState<RegisterValues>(EMPTY_VALUES);

  function update<K extends keyof RegisterValues>(key: K, value: RegisterValues[K]) {
    setValues((v) => ({ ...v, [key]: value }));
  }

  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onSubmit?.(values);
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-5">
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

      <Button type="submit" size="lg" className="mt-2">
        Crear cuenta
        <ArrowRight />
      </Button>
    </form>
  );
}

export { RegisterForm };
