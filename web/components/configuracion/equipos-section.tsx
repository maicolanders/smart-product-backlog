"use client";

import { useEffect, useId, useState } from "react";
import { AlertCircle, Loader2, Plus, UserPlus, Users2 } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { ApiError } from "@/lib/api/client";
import {
  addTeamMember,
  createTeam,
  getTeamDetail,
  listMyTeams,
  scrumRoleLabels,
  type ApiTeam,
  type ApiTeamDetail,
  type ScrumRole,
} from "@/lib/api/teams";

const scrumRoleOptions = Object.entries(scrumRoleLabels) as [ScrumRole, string][];

function EquiposSection() {
  const nameId = useId();
  const descriptionId = useId();

  const [teams, setTeams] = useState<ApiTeam[]>([]);
  const [isLoadingTeams, setIsLoadingTeams] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [creatorRole, setCreatorRole] = useState<ScrumRole>("developer");
  const [isCreating, setIsCreating] = useState(false);
  const [createError, setCreateError] = useState<string | null>(null);

  const [selectedTeamId, setSelectedTeamId] = useState<string | null>(null);
  const [teamDetail, setTeamDetail] = useState<ApiTeamDetail | null>(null);
  const [isLoadingDetail, setIsLoadingDetail] = useState(false);

  const [memberEmail, setMemberEmail] = useState("");
  const [memberRole, setMemberRole] = useState<ScrumRole>("developer");
  const [isAddingMember, setIsAddingMember] = useState(false);
  const [addMemberError, setAddMemberError] = useState<string | null>(null);

  function refreshTeams() {
    return listMyTeams()
      .then(setTeams)
      .catch(() => setLoadError("No pudimos cargar tus equipos."))
      .finally(() => setIsLoadingTeams(false));
  }

  useEffect(() => {
    refreshTeams();
  }, []);

  useEffect(() => {
    if (!selectedTeamId) return;
    getTeamDetail(selectedTeamId)
      .then(setTeamDetail)
      .catch(() => setLoadError("No pudimos cargar el detalle del equipo."))
      .finally(() => setIsLoadingDetail(false));
  }, [selectedTeamId]);

  async function handleCreateTeam(event: React.FormEvent) {
    event.preventDefault();
    if (!name.trim()) return;
    setCreateError(null);
    setIsCreating(true);
    try {
      const team = await createTeam({
        name: name.trim(),
        description: description.trim() || undefined,
        creator_role: creatorRole,
      });
      setName("");
      setDescription("");
      setCreatorRole("developer");
      await refreshTeams();
      setSelectedTeamId(team.id);
      setTeamDetail(null);
      setIsLoadingDetail(true);
    } catch (err) {
      setCreateError(err instanceof ApiError ? err.message : "No pudimos crear el equipo.");
    } finally {
      setIsCreating(false);
    }
  }

  async function handleAddMember(event: React.FormEvent) {
    event.preventDefault();
    if (!selectedTeamId || !memberEmail.trim()) return;
    setAddMemberError(null);
    setIsAddingMember(true);
    try {
      await addTeamMember(selectedTeamId, {
        email: memberEmail.trim(),
        role: memberRole,
      });
      setMemberEmail("");
      setMemberRole("developer");
      const detail = await getTeamDetail(selectedTeamId);
      setTeamDetail(detail);
    } catch (err) {
      setAddMemberError(
        err instanceof ApiError ? err.message : "No pudimos agregar al integrante."
      );
    } finally {
      setIsAddingMember(false);
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <Card className="p-6 sm:p-8">
        <div className="flex items-center gap-3">
          <span className="flex size-9 items-center justify-center rounded-md bg-accent-docs-bg">
            <Plus className="size-4 text-accent-docs-fg" />
          </span>
          <h2 className="font-display text-xl text-foreground">Crear equipo</h2>
        </div>

        <form onSubmit={handleCreateTeam} className="mt-6 grid gap-5 sm:grid-cols-2">
          <div className="flex flex-col gap-2">
            <Label htmlFor={nameId}>Nombre del equipo</Label>
            <Input
              id={nameId}
              placeholder="Ej. Equipo Alpha"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
          </div>
          <div className="flex flex-col gap-2">
            <Label htmlFor="creator-role">Tu rol en este equipo</Label>
            <select
              id="creator-role"
              value={creatorRole}
              onChange={(e) => setCreatorRole(e.target.value as ScrumRole)}
              className="h-11 rounded-sm border border-input bg-card px-3.5 text-[15px] text-foreground outline-none transition-colors focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/20"
            >
              {scrumRoleOptions.map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </div>
          <div className="flex flex-col gap-2 sm:col-span-2">
            <Label htmlFor={descriptionId}>Descripción (opcional)</Label>
            <Input
              id={descriptionId}
              placeholder="Ej. Squad principal del producto"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
            />
          </div>

          {createError && (
            <div className="flex items-start gap-2 rounded-md bg-destructive/10 px-3.5 py-3 text-sm text-destructive sm:col-span-2">
              <AlertCircle className="mt-0.5 size-4 shrink-0" />
              <span>{createError}</span>
            </div>
          )}

          <div className="sm:col-span-2">
            <Button type="submit" disabled={!name.trim() || isCreating}>
              {isCreating ? <Loader2 className="animate-spin" /> : <Plus />}
              Crear equipo
            </Button>
          </div>
        </form>
      </Card>

      <Card className="p-6 sm:p-8">
        <div className="flex items-center gap-3">
          <span className="flex size-9 items-center justify-center rounded-md bg-accent-images-bg">
            <Users2 className="size-4 text-accent-images-fg" />
          </span>
          <h2 className="font-display text-xl text-foreground">Mis equipos</h2>
        </div>

        {loadError && (
          <div className="mt-5 flex items-start gap-2 rounded-md bg-destructive/10 px-3.5 py-3 text-sm text-destructive">
            <AlertCircle className="mt-0.5 size-4 shrink-0" />
            <span>{loadError}</span>
          </div>
        )}

        {isLoadingTeams ? (
          <p className="mt-5 text-sm text-muted-foreground">Cargando equipos...</p>
        ) : teams.length === 0 ? (
          <p className="mt-5 text-sm text-muted-foreground">
            Todavía no has creado ningún equipo.
          </p>
        ) : (
          <ul className="mt-5 flex flex-col gap-2">
            {teams.map((team) => {
              const selected = selectedTeamId === team.id;
              return (
                <li key={team.id}>
                  <button
                    type="button"
                    onClick={() => {
                      if (selected) {
                        setSelectedTeamId(null);
                        return;
                      }
                      setSelectedTeamId(team.id);
                      setTeamDetail(null);
                      setIsLoadingDetail(true);
                    }}
                    className={
                      "flex w-full items-center justify-between gap-3 rounded-md border px-3.5 py-3 text-left transition-colors " +
                      (selected
                        ? "border-primary border-dashed bg-secondary/40"
                        : "border-border hover:border-primary/40")
                    }
                  >
                    <span>
                      <span className="block text-sm font-medium text-foreground">
                        {team.name}
                      </span>
                      {team.description && (
                        <span className="mt-0.5 block text-xs text-muted-foreground">
                          {team.description}
                        </span>
                      )}
                    </span>
                  </button>

                  {selected && (
                    <div className="mt-3 rounded-md border border-border p-4">
                      {isLoadingDetail ? (
                        <p className="text-sm text-muted-foreground">Cargando integrantes...</p>
                      ) : teamDetail ? (
                        <>
                          <ul className="flex flex-col gap-2">
                            {teamDetail.members.map((member) => (
                              <li
                                key={member.id}
                                className="flex items-center justify-between gap-3 rounded-md bg-background/60 px-3.5 py-2.5"
                              >
                                <span className="min-w-0 flex-1 truncate text-sm text-foreground">
                                  {member.first_name} {member.last_name}
                                  <span className="ml-2 text-xs text-muted-foreground">
                                    {member.email}
                                  </span>
                                </span>
                                <Badge variant="outline">{scrumRoleLabels[member.role]}</Badge>
                              </li>
                            ))}
                          </ul>

                          <form
                            onSubmit={handleAddMember}
                            className="mt-4 flex flex-col gap-3 border-t border-border pt-4 sm:flex-row sm:items-end"
                          >
                            <div className="flex flex-1 flex-col gap-2">
                              <Label htmlFor="member-email">Agregar por correo</Label>
                              <Input
                                id="member-email"
                                type="email"
                                placeholder="nombre@empresa.com"
                                value={memberEmail}
                                onChange={(e) => setMemberEmail(e.target.value)}
                              />
                            </div>
                            <div className="flex flex-col gap-2">
                              <Label htmlFor="member-role">Rol</Label>
                              <select
                                id="member-role"
                                value={memberRole}
                                onChange={(e) => setMemberRole(e.target.value as ScrumRole)}
                                className="h-11 rounded-sm border border-input bg-card px-3.5 text-[15px] text-foreground outline-none transition-colors focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/20"
                              >
                                {scrumRoleOptions.map(([value, label]) => (
                                  <option key={value} value={value}>
                                    {label}
                                  </option>
                                ))}
                              </select>
                            </div>
                            <Button
                              type="submit"
                              variant="outline"
                              disabled={!memberEmail.trim() || isAddingMember}
                            >
                              {isAddingMember ? (
                                <Loader2 className="animate-spin" />
                              ) : (
                                <UserPlus />
                              )}
                              Agregar
                            </Button>
                          </form>

                          {addMemberError && (
                            <div className="mt-3 flex items-start gap-2 rounded-md bg-destructive/10 px-3.5 py-3 text-sm text-destructive">
                              <AlertCircle className="mt-0.5 size-4 shrink-0" />
                              <span>{addMemberError}</span>
                            </div>
                          )}
                        </>
                      ) : null}
                    </div>
                  )}
                </li>
              );
            })}
          </ul>
        )}
      </Card>
    </div>
  );
}

export { EquiposSection };
