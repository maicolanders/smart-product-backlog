"use client";

import { useState } from "react";
import { Users, Bot } from "lucide-react";

import { cn } from "@/lib/utils";
import { EquiposSection } from "@/components/configuracion/equipos-section";
import { AgentesIaSection } from "@/components/configuracion/agentes-ia-section";

const tabs = [
  { id: "equipos", label: "Equipos", icon: Users },
  { id: "agentes", label: "Agentes de IA", icon: Bot },
] as const;

type TabId = (typeof tabs)[number]["id"];

function ConfiguracionTabs() {
  const [activeTab, setActiveTab] = useState<TabId>("equipos");

  return (
    <div className="flex flex-col gap-6">
      <div className="flex gap-2 border-b border-border">
        {tabs.map((tab) => {
          const active = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              type="button"
              onClick={() => setActiveTab(tab.id)}
              className={cn(
                "flex items-center gap-2 border-b-2 px-4 py-3 text-sm font-medium transition-colors",
                active
                  ? "border-primary text-foreground"
                  : "border-transparent text-muted-foreground hover:text-foreground"
              )}
            >
              <tab.icon className="size-4" />
              {tab.label}
            </button>
          );
        })}
      </div>

      {activeTab === "equipos" ? <EquiposSection /> : <AgentesIaSection />}
    </div>
  );
}

export { ConfiguracionTabs };
