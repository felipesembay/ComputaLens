import { useCallback, useMemo } from "react";
import { useSearchParams } from "react-router-dom";

import type { SessionQuery } from "@/api/types";
import { DEFAULT_LIMIT, isPairStatus, isSessionStateFilter, normalizeSearch, parseLimit, parseOffset } from "@/lib/guards";

export type SessionParamIssue = "state" | "report_status" | "search" | "limit" | "offset";

export interface SessionParams {
  /** Valores válidos para a API; parâmetros inválidos da URL voltam ao padrão e não são enviados. */
  values: SessionQuery;
  /** Parâmetros presentes na URL mas recusados localmente. */
  issues: SessionParamIssue[];
  /** Texto de busca como digitado na URL (para manter o campo e explicar a recusa). */
  rawSearch: string;
  setFilters: (changes: Partial<Pick<SessionQuery, "state" | "reportStatus" | "search" | "limit">>) => void;
  setOffset: (offset: number) => void;
}

function serialize(values: SessionQuery): URLSearchParams {
  const params = new URLSearchParams();
  if (values.state) params.set("state", values.state);
  if (values.reportStatus) params.set("report_status", values.reportStatus);
  if (values.search) params.set("search", values.search);
  if (values.limit !== DEFAULT_LIMIT) params.set("limit", String(values.limit));
  if (values.offset !== 0) params.set("offset", String(values.offset));
  return params;
}

/** Filtros e paginação do catálogo sincronizados com a query string (`?state=&report_status=&search=&limit=&offset=`). */
export function useSessionParams(): SessionParams {
  const [searchParams, setSearchParams] = useSearchParams();

  const parsed = useMemo(() => {
    const issues: SessionParamIssue[] = [];
    const rawState = searchParams.get("state");
    const rawStatus = searchParams.get("report_status");
    const rawSearch = searchParams.get("search") ?? "";
    const rawLimit = searchParams.get("limit");
    const rawOffset = searchParams.get("offset");

    const state = isSessionStateFilter(rawState) ? rawState : null;
    if (rawState !== null && state === null) issues.push("state");
    const reportStatus = isPairStatus(rawStatus) ? rawStatus : null;
    if (rawStatus !== null && reportStatus === null) issues.push("report_status");
    const search = normalizeSearch(rawSearch);
    if (!search.valid) issues.push("search");
    const limit = parseLimit(rawLimit);
    if (rawLimit !== null && limit === null) issues.push("limit");
    const offset = parseOffset(rawOffset);
    if (rawOffset !== null && offset === null) issues.push("offset");

    const values: SessionQuery = {
      state,
      reportStatus,
      search: search.valid ? search.value : "",
      limit: limit ?? DEFAULT_LIMIT,
      offset: offset ?? 0,
    };
    return { values, issues, rawSearch };
  }, [searchParams]);

  const setFilters = useCallback<SessionParams["setFilters"]>(
    (changes) => {
      const next: SessionQuery = { ...parsed.values, ...changes, offset: 0 };
      const search = normalizeSearch(next.search);
      setSearchParams(serialize({ ...next, search: search.valid ? search.value : "" }));
    },
    [parsed.values, setSearchParams],
  );

  const setOffset = useCallback(
    (offset: number) => setSearchParams(serialize({ ...parsed.values, offset: Math.max(0, Math.trunc(offset)) })),
    [parsed.values, setSearchParams],
  );

  return { ...parsed, setFilters, setOffset };
}
