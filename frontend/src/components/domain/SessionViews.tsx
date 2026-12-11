import { ArrowLeft } from "lucide-react";
import type { ReactNode } from "react";
import { Link } from "react-router-dom";

import type { ReportProjection, SessionDetail } from "@/api/types";
import { cn } from "@/lib/utils";

import { StatusBadge } from "./StatusBadge";
import { UnavailableState } from "./UnavailableState";

export type SessionView = "detail" | "integrity" | "resources" | "playback";

const VIEWS: ReadonlyArray<{ key: SessionView; label: string; base: string; path: (id: string) => string }> = [
  { key: "detail", label: "Detalhes", base: "/files", path: (id) => `/sessions/${id}` },
  { key: "integrity", label: "Integridade", base: "/integrity", path: (id) => `/integrity/${id}` },
  { key: "resources", label: "Recursos", base: "/resources", path: (id) => `/resources/${id}` },
  { key: "playback", label: "Reprodução", base: "/playback", path: (id) => `/playback/${id}` },
];

/** Navegação entre as visões administrativas da mesma sessão (abas como links, `aria-current` na atual). */
export function SessionViews({ sessionId, current }: { sessionId: string; current: SessionView }) {
  const base = VIEWS.find((view) => view.key === current)!.base;
  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
      <nav aria-label="Visões da sessão" className="min-w-0 overflow-x-auto">
        <ul className="flex min-w-max gap-1 border-b border-border">
          {VIEWS.map((view) => {
            const active = view.key === current;
            return (
              <li key={view.key}>
                <Link
                  to={view.path(sessionId)}
                  aria-current={active ? "page" : undefined}
                  className={cn(
                    "-mb-px inline-flex h-9 items-center border-b-2 px-3 text-sm font-medium transition-colors",
                    "rounded-t-md focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-ring",
                    active ? "border-primary text-foreground" : "border-transparent text-muted-foreground hover:text-foreground",
                  )}
                >
                  {view.label}
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>
      {current === "detail" ? (
        <BackLink to={base}>Voltar ao catálogo</BackLink>
      ) : (
        <BackLink to={base}>Escolher outra sessão</BackLink>
      )}
    </div>
  );
}

function BackLink({ to, children }: { to: string; children: ReactNode }) {
  return (
    <Link
      to={to}
      className="inline-flex items-center gap-1.5 self-start rounded-sm text-sm text-link hover:underline focus-visible:outline-2 focus-visible:outline-ring sm:self-auto"
    >
      <ArrowLeft aria-hidden="true" className="size-4" />
      {children}
    </Link>
  );
}

/** Sessão com manifesto inválido: somente identificador e motivo do servidor; nenhum outro dado é exibido. */
export function InvalidManifestState({ detail }: { detail: SessionDetail }) {
  return (
    <UnavailableState
      title="Manifesto inválido ou ilegível"
      reason={detail.error}
      note="Somente o identificador e o motivo informado pelo servidor são apresentados; nenhum outro dado da sessão é exibido."
    />
  );
}

/** Relatório consolidado ausente, inválido ou inconsistente: motivo e orientação do servidor, sem métricas. */
export function ReportUnavailableState({ detail }: { detail: SessionDetail }) {
  return (
    <UnavailableState title="Relatório consolidado indisponível" reason={detail.report_unavailable_reason} note={detail.fallback_note}>
      {detail.report_pair ? (
        <p className="flex flex-wrap items-center gap-2 text-sm">
          <span>Estado do par de relatórios:</span>
          <StatusBadge kind="pair" value={detail.report_pair.status} />
        </p>
      ) : null}
    </UnavailableState>
  );
}

/**
 * Encaminha o detalhe de uma sessão: manifesto inválido → aviso; relatório indisponível → aviso (quando exigido);
 * caso contrário, entrega os dados à visão.
 */
export function SessionReport({
  detail,
  children,
}: {
  detail: SessionDetail;
  children: (report: ReportProjection, detail: SessionDetail) => ReactNode;
}) {
  if (detail.status === "invalid") return <InvalidManifestState detail={detail} />;
  if (!detail.report_projection) return <ReportUnavailableState detail={detail} />;
  return <>{children(detail.report_projection, detail)}</>;
}
