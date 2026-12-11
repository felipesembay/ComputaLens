import { DEFAULT_LIMIT, isSessionId, normalizeSearch } from "@/lib/guards";

import { ApiError, buildApiUrl, requestJson } from "./client";
import type { About, Health, Overview, SessionDetail, SessionPage, SessionQuery } from "./types";
import { isAbout, isHealth, isOverview, isSessionDetail, isSessionPage } from "./validate";

/** Somente as rotas existentes do I5a; `resources/series` e `report/markdown` não existem e não são consumidas. */

export function getHealth(signal?: AbortSignal): Promise<Health> {
  return requestJson("/api/v1/health", { signal, validate: isHealth });
}

export function getAbout(signal?: AbortSignal): Promise<About> {
  return requestJson("/api/v1/about", { signal, validate: isAbout });
}

export function getOverview(signal?: AbortSignal): Promise<Overview> {
  return requestJson("/api/v1/overview", { signal, validate: isOverview });
}

export async function getSessions(query: SessionQuery, signal?: AbortSignal): Promise<SessionPage> {
  const search = normalizeSearch(query.search);
  if (!search.valid) {
    throw new ApiError("invalid_request", "Busca aceita somente 0-9, a-f e hífen (até 36 caracteres).", { code: "invalid_parameter" });
  }
  return requestJson("/api/v1/sessions", {
    signal,
    validate: isSessionPage,
    query: {
      state: query.state,
      report_status: query.reportStatus,
      search: search.value || null,
      limit: query.limit === DEFAULT_LIMIT ? null : query.limit,
      offset: query.offset === 0 ? null : query.offset,
    },
  });
}

function sessionPath(sessionId: string, suffix = ""): string {
  if (!isSessionId(sessionId)) {
    throw new ApiError("invalid_request", "Identificador de sessão inválido (UUID v4 canônico).", { code: "invalid_session_id" });
  }
  return `/api/v1/sessions/${sessionId}${suffix}`;
}

export async function getSessionDetail(sessionId: string, signal?: AbortSignal): Promise<SessionDetail> {
  const detail = await requestJson(sessionPath(sessionId), { signal, validate: isSessionDetail });
  if (detail.session_id !== sessionId) {
    throw new ApiError("invalid_response", "Resposta do servidor local pertence a outra sessão.", { status: 200 });
  }
  return detail;
}

/** URL same-origin da mídia, para `<video src>`; nenhuma requisição é feita aqui. */
export function mediaUrl(sessionId: string): string {
  return buildApiUrl(sessionPath(sessionId, "/media"));
}
