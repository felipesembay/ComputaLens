import { CircleSlash, type LucideIcon } from "lucide-react";
import { useId, type ReactNode } from "react";

import { formatText } from "@/lib/format";
import { cn } from "@/lib/utils";

export interface UnavailableStateProps {
  title: string;
  /** Motivo informado pelo servidor (texto já sanitizado pela API; exibido sem interpretação). */
  reason?: string | null;
  /** Orientação adicional (ex.: `fallback_note`). */
  note?: string | null;
  icon?: LucideIcon;
  headingLevel?: "h2" | "h3";
  className?: string;
  children?: ReactNode;
}

/**
 * Indisponibilidade de dados (distinta de erro e de vazio): a informação não existe ou não pode ser apresentada,
 * e nada é preenchido no lugar dela. Região nomeada pelo título.
 */
export function UnavailableState({ title, reason, note, icon: Icon = CircleSlash, headingLevel: Heading = "h2", className, children }: UnavailableStateProps) {
  const id = useId();
  const why = formatText(reason ?? null);
  const hint = formatText(note ?? null);
  return (
    <section aria-labelledby={id} className={cn("flex gap-3 rounded-lg border border-warning/40 bg-warning-subtle px-4 py-4 text-warning-text", className)}>
      <Icon aria-hidden="true" className="mt-0.5 size-4 shrink-0" />
      <div className="flex min-w-0 flex-col gap-1.5">
        <Heading id={id} className="text-sm font-semibold">
          {title}
        </Heading>
        {why ? <p className="text-sm break-words">{why}</p> : null}
        {hint ? <p className="text-sm break-words">{hint}</p> : null}
        {children}
      </div>
    </section>
  );
}
