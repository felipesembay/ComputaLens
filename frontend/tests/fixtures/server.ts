import { vi } from "vitest";

import { jsonResponse } from "./api";

/**
 * Duplo de `fetch` para os testes das páginas (sem rede): responde por caminho `/api/v1/...` com payloads
 * sintéticos, registra cada chamada (caminho + consulta) e o `AbortSignal` recebido e respeita o cancelamento.
 * Caminhos não registrados recebem `404 not_found` no envelope de erro do contrato.
 */

/** Resposta que só termina quando a requisição é cancelada (estado de carregamento e cancelamento). */
export const PENDING = Symbol("pending");

export type RouteReply = unknown | typeof PENDING | ((url: URL) => Response | Promise<Response>);

export interface ApiMock {
  /** Caminho + consulta de cada chamada, na ordem. */
  calls: string[];
  /** Sinal de cada chamada, na ordem. */
  signals: AbortSignal[];
  /** Métodos HTTP usados. */
  methods: string[];
}

const abortError = () => new DOMException("Aborted", "AbortError");

export function mockApi(routes: Record<string, RouteReply>): ApiMock {
  const mock: ApiMock = { calls: [], signals: [], methods: [] };
  vi.stubGlobal(
    "fetch",
    vi.fn((input: RequestInfo | URL, init?: RequestInit) => {
      const url = new URL(String(input), "http://127.0.0.1");
      const signal = init?.signal ?? undefined;
      mock.calls.push(url.pathname + url.search);
      mock.methods.push(init?.method ?? "GET");
      if (signal) mock.signals.push(signal);
      if (signal?.aborted) return Promise.reject(abortError());
      const reply = routes[url.pathname];
      if (reply === undefined) {
        return Promise.resolve(jsonResponse({ error: { code: "not_found", message: "Recurso inexistente." } }, 404));
      }
      if (reply === PENDING) {
        return new Promise<Response>((_, reject) => signal?.addEventListener("abort", () => reject(abortError())));
      }
      if (typeof reply === "function") {
        return Promise.resolve((reply as (url: URL) => Response | Promise<Response>)(url));
      }
      return Promise.resolve(jsonResponse(reply));
    }),
  );
  return mock;
}

/** Resposta de erro no envelope do contrato (`{error: {code, message}}`). */
export function errorReply(status: number, code: string, message: string): () => Response {
  return () => jsonResponse({ error: { code, message } }, status);
}
