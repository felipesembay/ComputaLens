import { describe, expect, it, vi } from "vitest";

import { ApiError } from "@/api/client";
import { getAbout, getHealth, getOverview, getSessionDetail, getSessions, mediaUrl } from "@/api/endpoints";

import {
  SYNTHETIC_SESSION_ID,
  about,
  health,
  jsonResponse,
  overview,
  sessionDetailFallback,
  sessionPage,
} from "../fixtures/api";

function respondWith(body: unknown) {
  const fetchMock = vi.fn(async (_input: string, _init?: RequestInit) => jsonResponse(body));
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

describe("endpoints consomem somente as rotas existentes do I5a", () => {
  it.each([
    ["getHealth", () => getHealth(), health, "/api/v1/health"],
    ["getAbout", () => getAbout(), about, "/api/v1/about"],
    ["getOverview", () => getOverview(), overview, "/api/v1/overview"],
    ["getSessionDetail", () => getSessionDetail(SYNTHETIC_SESSION_ID), sessionDetailFallback, `/api/v1/sessions/${SYNTHETIC_SESSION_ID}`],
  ] as const)("%s", async (_name, call, body, path) => {
    const fetchMock = respondWith(body);
    await expect(call()).resolves.toEqual(body);
    expect(fetchMock.mock.calls[0]![0]).toBe(path);
  });

  it("getSessions envia apenas parâmetros do contrato e omite padrões", async () => {
    const fetchMock = respondWith(sessionPage);
    await getSessions({ state: "completed", reportStatus: null, search: "abc", limit: 50, offset: 0 });
    expect(fetchMock.mock.calls[0]![0]).toBe("/api/v1/sessions?state=completed&search=abc");
    await getSessions({ state: null, reportStatus: "consistent", search: "", limit: 25, offset: 75 });
    expect(fetchMock.mock.calls[1]![0]).toBe("/api/v1/sessions?report_status=consistent&limit=25&offset=75");
  });

  it("getSessionDetail recusa identificador inválido sem chamar a rede", async () => {
    const fetchMock = respondWith(sessionDetailFallback);
    await expect(getSessionDetail("../../etc")).rejects.toMatchObject({ kind: "invalid_request", code: "invalid_session_id" });
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("getSessions recusa busca fora do padrão sem chamar a rede", async () => {
    const fetchMock = respondWith(sessionPage);
    await expect(getSessions({ state: null, reportStatus: null, search: "xyz", limit: 50, offset: 0 })).rejects.toBeInstanceOf(ApiError);
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("mediaUrl aponta para a rota de mídia same-origin e valida o identificador", () => {
    expect(mediaUrl(SYNTHETIC_SESSION_ID)).toBe(`/api/v1/sessions/${SYNTHETIC_SESSION_ID}/media`);
    expect(() => mediaUrl("x")).toThrow(ApiError);
  });
});

describe("validação de contrato nas respostas", () => {
  it.each([
    ["getHealth", () => getHealth(), { ...health, experimental_evaluation: "evaluated" }],
    ["getHealth", () => getHealth(), { ...health, read_only: false }],
    ["getAbout", () => getAbout(), { ...about, schemas: undefined }],
    ["getOverview", () => getOverview(), { ...overview, technical_integrity_only: false }],
    ["getSessions", () => getSessions({ state: null, reportStatus: null, search: "", limit: 50, offset: 0 }), { ...sessionPage, items: null }],
    ["getSessionDetail", () => getSessionDetail(SYNTHETIC_SESSION_ID), { ...sessionDetailFallback, status: "other" }],
  ] as const)("%s recusa payload fora do contrato", async (_name, call, body) => {
    respondWith(body);
    await expect(call()).rejects.toMatchObject({ kind: "invalid_response" });
  });

  it("getSessionDetail recusa resposta de outra sessão", async () => {
    respondWith({ ...sessionDetailFallback, session_id: "00000000-0000-4000-8000-000000000002" });
    await expect(getSessionDetail(SYNTHETIC_SESSION_ID)).rejects.toMatchObject({ kind: "invalid_response" });
  });
});
