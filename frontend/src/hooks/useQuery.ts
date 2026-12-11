import { useCallback, useEffect, useRef, useState, type DependencyList } from "react";

import { ApiError } from "@/api/client";

export type QueryStatus = "loading" | "success" | "error";

export interface QueryState<T> {
  status: QueryStatus;
  data: T | undefined;
  error: ApiError | null;
  /** Nova leitura explícita (botão "Atualizar"); não há polling em segundo plano. */
  reload: () => void;
}

const UNEXPECTED = "Falha inesperada ao consultar o servidor local.";

/**
 * Leitura assíncrona com cancelamento: cada execução recebe um `AbortSignal`, cancelado quando as dependências
 * mudam, quando `reload` é chamado ou quando o componente é desmontado. Resultados obsoletos são descartados.
 */
export function useQuery<T>(fetcher: (signal: AbortSignal) => Promise<T>, deps: DependencyList): QueryState<T> {
  const [state, setState] = useState<Omit<QueryState<T>, "reload">>({ status: "loading", data: undefined, error: null });
  const [attempt, setAttempt] = useState(0);
  const fetcherRef = useRef(fetcher);
  fetcherRef.current = fetcher;

  useEffect(() => {
    const controller = new AbortController();
    setState((previous) => ({ status: "loading", data: previous.data, error: null }));
    fetcherRef.current(controller.signal).then(
      (data) => {
        if (!controller.signal.aborted) setState({ status: "success", data, error: null });
      },
      (reason: unknown) => {
        if (controller.signal.aborted) return;
        if (reason instanceof ApiError && reason.kind === "aborted") return;
        const error = reason instanceof ApiError ? reason : new ApiError("invalid_response", UNEXPECTED);
        setState({ status: "error", data: undefined, error });
      },
    );
    return () => controller.abort();
  }, [...deps, attempt]);

  const reload = useCallback(() => setAttempt((value) => value + 1), []);
  return { ...state, reload };
}
