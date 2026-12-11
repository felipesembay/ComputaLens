import { RefreshCw, TriangleAlert } from "lucide-react";

import { ApiError, sanitizeMessage } from "@/api/client";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

export interface ErrorStateProps {
  error: ApiError | null;
  title?: string;
  onRetry?: () => void;
  className?: string;
}

const TITLES: Record<ApiError["kind"], string> = {
  http: "O servidor local recusou a solicitação",
  network: "Servidor local indisponível",
  aborted: "Solicitação cancelada",
  invalid_response: "Resposta fora do contrato",
  invalid_request: "Parâmetro inválido",
};

/** Erro por seção: código estável do contrato, status HTTP e mensagem sanitizada; nunca pilhas ou caminhos internos. */
export function ErrorState({ error, title, onRetry, className }: ErrorStateProps) {
  const heading = title ?? (error ? TITLES[error.kind] : "Falha ao carregar");
  const message = sanitizeMessage(error?.message) || "Não foi possível concluir a leitura.";
  const details = [error?.code, error?.status ? `HTTP ${error.status}` : null].filter(Boolean).join(" · ");
  return (
    <div role="alert" className={cn("flex flex-col gap-3 rounded-lg border border-danger/40 bg-danger-subtle px-4 py-4 text-danger-text", className)}>
      <div className="flex items-start gap-2">
        <TriangleAlert aria-hidden="true" className="mt-0.5 size-4 shrink-0" />
        <div className="flex min-w-0 flex-col gap-1">
          <p className="text-sm font-semibold">{heading}</p>
          <p className="text-sm break-words">{message}</p>
          {details ? <p className="font-mono text-xs break-all">{details}</p> : null}
        </div>
      </div>
      {onRetry ? (
        <div>
          <Button variant="outline" size="sm" onClick={onRetry}>
            <RefreshCw aria-hidden="true" />
            Tentar novamente
          </Button>
        </div>
      ) : null}
    </div>
  );
}
