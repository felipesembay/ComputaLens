import { describe, expect, it, vi } from "vitest";

import { ApiError, buildApiUrl, requestJson, sanitizeMessage } from "@/api/client";

import { errorEnvelope, jsonResponse } from "../fixtures/api";

function mockFetch(implementation: (input: string, init?: RequestInit) => Promise<Response>) {
  const fetchMock = vi.fn(implementation);
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

async function captureError(promise: Promise<unknown>): Promise<ApiError> {
  try {
    await promise;
  } catch (error) {
    expect(error).toBeInstanceOf(ApiError);
    return error as ApiError;
  }
  throw new Error("A promessa deveria ter sido rejeitada.");
}

describe("buildApiUrl — somente caminhos relativos same-origin sob /api/v1/", () => {
  it("monta caminho relativo com query codificada, omitindo valores ausentes", () => {
    expect(buildApiUrl("/api/v1/sessions", { state: "completed", search: undefined, offset: 0, limit: null })).toBe(
      "/api/v1/sessions?state=completed&offset=0",
    );
    expect(buildApiUrl("/api/v1/health")).toBe("/api/v1/health");
    expect(buildApiUrl("/api/v1/sessions", { search: "a b&c" })).toBe("/api/v1/sessions?search=a+b%26c");
  });

  it.each([
    "https://example.invalid/api/v1/health",
    "//example.invalid/api/v1/health",
    "/api/v2/health",
    "api/v1/health",
    "/api/v1/../v2",
    "/api/v1/health/",
    "/api/v1/health?x=1",
    "/api/v1/health#x",
    "/api/v1\\health",
  ])("recusa %s", (path) => {
    expect(() => buildApiUrl(path)).toThrow(TypeError);
  });
});

describe("requestJson", () => {
  it("faz GET same-origin sem cache, sem seguir redirecionamentos e sem referrer", async () => {
    const fetchMock = mockFetch(async () => jsonResponse({ ok: true }));
    await requestJson("/api/v1/health");
    expect(fetchMock).toHaveBeenCalledTimes(1);
    const [url, init] = fetchMock.mock.calls[0]!;
    expect(url).toBe("/api/v1/health");
    expect(init).toMatchObject({
      method: "GET",
      credentials: "same-origin",
      cache: "no-store",
      redirect: "error",
      referrerPolicy: "no-referrer",
    });
    expect(new Headers(init?.headers).get("accept")).toBe("application/json");
  });

  it("devolve o JSON validado", async () => {
    mockFetch(async () => jsonResponse({ value: 1 }));
    const isValue = (input: unknown): input is { value: number } =>
      typeof input === "object" && input !== null && typeof (input as { value?: unknown }).value === "number";
    await expect(requestJson("/api/v1/health", { validate: isValue })).resolves.toEqual({ value: 1 });
  });

  it("interpreta o ErrorEnvelope com código conhecido", async () => {
    mockFetch(async () => jsonResponse(errorEnvelope("session_not_found", "Sessão não encontrada."), 404));
    const error = await captureError(requestJson("/api/v1/sessions/x"));
    expect(error.kind).toBe("http");
    expect(error.status).toBe(404);
    expect(error.code).toBe("session_not_found");
    expect(error.message).toBe("Sessão não encontrada.");
  });

  it.each([400, 403, 409, 500, 503])("mantém o status %s como recusa tipada", async (status) => {
    mockFetch(async () => jsonResponse(errorEnvelope("invalid_parameter", "Recusado."), status));
    const error = await captureError(requestJson("/api/v1/sessions"));
    expect(error.kind).toBe("http");
    expect(error.status).toBe(status);
  });

  it("não aceita códigos de erro fora do contrato", async () => {
    mockFetch(async () => jsonResponse(errorEnvelope("made_up", "texto"), 500));
    const error = await captureError(requestJson("/api/v1/health"));
    expect(error.kind).toBe("http");
    expect(error.code).toBeNull();
    expect(error.message).toBe("O servidor local recusou a solicitação (HTTP 500).");
  });

  it("trata corpo de erro que não é JSON", async () => {
    mockFetch(async () => new Response("<html>", { status: 502, headers: { "content-type": "text/html" } }));
    const error = await captureError(requestJson("/api/v1/health"));
    expect(error).toMatchObject({ kind: "http", status: 502, code: null });
  });

  it("distingue falha de rede de recusa tipada", async () => {
    mockFetch(async () => {
      throw new TypeError("Failed to fetch");
    });
    const error = await captureError(requestJson("/api/v1/health"));
    expect(error).toMatchObject({ kind: "network", status: null, code: null });
    expect(error.message).toBe("Servidor local indisponível. Verifique se o dashboard está em execução.");
  });

  it("classifica cancelamento como aborted", async () => {
    const controller = new AbortController();
    mockFetch(
      (_input, init) =>
        new Promise((_resolve, reject) => {
          init?.signal?.addEventListener("abort", () => reject(new DOMException("aborted", "AbortError")));
        }),
    );
    const pending = requestJson("/api/v1/health", { signal: controller.signal });
    controller.abort();
    const error = await captureError(pending);
    expect(error.kind).toBe("aborted");
  });

  it("não chama fetch quando o sinal já foi cancelado", async () => {
    const fetchMock = mockFetch(async () => jsonResponse({}));
    const controller = new AbortController();
    controller.abort();
    const error = await captureError(requestJson("/api/v1/health", { signal: controller.signal }));
    expect(error.kind).toBe("aborted");
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("recusa resposta 200 sem JSON válido", async () => {
    mockFetch(async () => new Response("{", { status: 200, headers: { "content-type": "application/json" } }));
    expect((await captureError(requestJson("/api/v1/health"))).kind).toBe("invalid_response");
  });

  it("recusa resposta 200 com tipo de conteúdo diferente de JSON", async () => {
    mockFetch(async () => jsonResponse({ ok: true }, 200, "text/html"));
    expect((await captureError(requestJson("/api/v1/health"))).kind).toBe("invalid_response");
  });

  it("recusa resposta que não cumpre o contrato", async () => {
    mockFetch(async () => jsonResponse({ unexpected: true }));
    const never = (_input: unknown): _input is never => false;
    const error = await captureError(requestJson("/api/v1/health", { validate: never }));
    expect(error.kind).toBe("invalid_response");
    expect(error.status).toBe(200);
  });
});

describe("sanitizeMessage", () => {
  it("remove caracteres de controle, compacta espaços e limita o tamanho", () => {
    expect(sanitizeMessage("a\u0000b\n\tc")).toBe("ab c");
    expect(sanitizeMessage("x".repeat(500))).toHaveLength(300);
    expect(sanitizeMessage(42)).toBe("");
    expect(sanitizeMessage("  ")).toBe("");
  });
});
