import { Monitor, Moon, Sun, type LucideIcon } from "lucide-react";

import { useTheme, type ThemePreference } from "@/hooks/useTheme";
import { cn } from "@/lib/utils";

const OPTIONS: ReadonlyArray<{ value: ThemePreference; label: string; icon: LucideIcon }> = [
  { value: "light", label: "Claro", icon: Sun },
  { value: "dark", label: "Escuro", icon: Moon },
  { value: "system", label: "Sistema", icon: Monitor },
];

/** Grupo de botões de opção nativos: setas do teclado alternam o tema; rótulos visíveis a partir de 1280 px (sempre acessíveis). */
export function ThemeSelect() {
  const { preference, setPreference } = useTheme();
  return (
    <div role="radiogroup" aria-label="Tema" className="inline-flex shrink-0 rounded-md border border-input bg-surface p-0.5">
      {OPTIONS.map(({ value, label, icon: Icon }) => (
        <label
          key={value}
          title={label}
          className={cn(
            "inline-flex h-7 cursor-pointer items-center gap-1.5 rounded px-2 text-xs font-medium text-muted-foreground transition-colors",
            "hover:text-foreground has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-ring",
            preference === value && "bg-surface-muted text-foreground",
          )}
        >
          <input
            type="radio"
            name="neuropilot-theme"
            value={value}
            checked={preference === value}
            onChange={() => setPreference(value)}
            className="sr-only"
          />
          <Icon aria-hidden="true" className="size-3.5" />
          <span className="sr-only xl:not-sr-only">{label}</span>
        </label>
      ))}
    </div>
  );
}
