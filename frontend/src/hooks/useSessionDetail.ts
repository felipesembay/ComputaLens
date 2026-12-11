import { getSessionDetail } from "@/api/endpoints";
import type { SessionDetail } from "@/api/types";

import { useQuery, type QueryState } from "./useQuery";

/** Detalhe de uma sessão (`/api/v1/sessions/{id}`); identificador fora do padrão é recusado sem requisição. */
export function useSessionDetail(sessionId: string): QueryState<SessionDetail> {
  return useQuery((signal) => getSessionDetail(sessionId, signal), [sessionId]);
}
