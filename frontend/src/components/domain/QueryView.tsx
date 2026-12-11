import { RefreshCw } from "lucide-react";
import type { ReactNode } from "react";

import { Button } from "@/components/ui/button";
import type { QueryState } from "@/hooks/useQuery";
import { cn } from "@/lib/utils";

import { ErrorState } from "./ErrorState";
import { LoadingState } from "./LoadingState";

export interface QueryViewProps<T> {
  query: QueryState<T>;
  loadingLabel: string;
  rows?: number;
  /**
   * Mantém os dados anteriores (esmaecidos, `aria-busy`) durante uma nova leitura, para não perder o foco de
   * controles como a paginação. Só deve ser usado quando a nova leitura descreve o mesmo recurso.
   */
  keepPrevious?: boolean;
  children: (data: T) => ReactNode;
}

/** Estados consistentes de leitura (UX-04): carregamento, erro com nova tentativa explícita e dados. */
export function QueryView<T>({ query, loadingLabel, rows, keepPrevious = false, children }: QueryViewProps<T>) {
  if (query.status === "error") {
    // Parâmetro recusado localmente: repetir a mesma leitura não muda o resultado.
    const retry = query.error?.kind === "invalid_request" ? undefined : query.reload;
    return <ErrorState error={query.error} onRetry={retry} />;
  }
  if (keepPrevious && query.data !== undefined) {
    // Mesma estrutura com e sem nova leitura em curso: a árvore não é remontada e o foco é preservado.
    const busy = query.status === "loading";
    return (
      <div aria-busy={busy || undefined} className={cn("flex flex-col gap-4 transition-opacity", busy && "opacity-60")}>
        {busy ? (
          <span role="status" aria-live="polite" className="sr-only">
            {loadingLabel}
          </span>
        ) : null}
        {children(query.data)}
      </div>
    );
  }
  if (query.status === "success" && query.data !== undefined) return <>{children(query.data)}</>;
  return <LoadingState label={loadingLabel} rows={rows} />;
}

/** Nova leitura explícita, sem polling em segundo plano. */
export function RefreshButton({ onClick, disabled = false }: { onClick: () => void; disabled?: boolean }) {
  return (
    <Button variant="outline" size="sm" onClick={onClick} disabled={disabled}>
      <RefreshCw aria-hidden="true" />
      Atualizar
    </Button>
  );
}
