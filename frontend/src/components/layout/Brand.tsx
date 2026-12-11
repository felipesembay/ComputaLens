import { Radar } from "lucide-react";
import { Link } from "react-router-dom";

import { APP_NAME, APP_TAGLINE } from "@/lib/navigation";
import { cn } from "@/lib/utils";

export interface BrandProps {
  /** Somente o símbolo (cabeçalho em telas estreitas); o nome continua disponível como rótulo acessível. */
  compact?: boolean;
  className?: string;
  onNavigate?: () => void;
}

/** Identidade visual: símbolo, nome e subtítulo; o link volta à visão geral. */
export function Brand({ compact = false, className, onNavigate }: BrandProps) {
  return (
    <Link
      to="/"
      onClick={onNavigate}
      aria-label={compact ? `${APP_NAME} — ${APP_TAGLINE}: ir para a visão geral` : undefined}
      className={cn("flex min-w-0 items-center gap-2.5 rounded-md focus-visible:outline-2 focus-visible:outline-ring", className)}
    >
      <span className="flex size-8 shrink-0 items-center justify-center rounded-md bg-primary-solid text-primary-foreground">
        <Radar aria-hidden="true" className="size-4.5" />
      </span>
      {compact ? null : (
        <span className="flex min-w-0 flex-col leading-tight">
          <span className="truncate text-sm font-semibold">{APP_NAME}</span>
          <span className="truncate text-xs text-muted-foreground">{APP_TAGLINE}</span>
          <span className="sr-only">: ir para a visão geral</span>
        </span>
      )}
    </Link>
  );
}
