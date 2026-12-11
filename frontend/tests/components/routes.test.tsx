import { screen, within } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { readBackendInterfaceRoutes } from "../contracts/backend";
import { SYNTHETIC_SESSION_ID } from "../fixtures/api";
import { renderApp } from "../render";

const EXPECTED_TITLES: Record<string, string> = {
  "/": "Visão geral",
  "/files": "Sessões",
  "/about": "Sobre",
  "/sessions/{session_id}": "Sessão",
  "/integrity": "Integridade",
  "/integrity/{session_id}": "Integridade",
  "/resources": "Recursos",
  "/resources/{session_id}": "Recursos",
  "/playback": "Reprodução",
  "/playback/{session_id}": "Reprodução",
};

describe("rotas preparadas com espaços reservados mínimos", () => {
  const routes = readBackendInterfaceRoutes();

  it("cobre exatamente as rotas da allowlist do backend (CP-2)", () => {
    expect(Object.keys(EXPECTED_TITLES).sort()).toEqual([...routes].sort());
  });

  // CP-4 (decisão do operador registrada no relatório, CP-4.0a): casos adaptados das páginas definitivas.
  it.each(routes)("%s renderiza título da página definitiva, sem espaço reservado, consultando somente /api/v1/*", async (route) => {
    renderApp(route.replace("{session_id}", SYNTHETIC_SESSION_ID));
    const main = screen.getByRole("main");
    expect(within(main).getByRole("heading", { level: 1, name: EXPECTED_TITLES[route] })).toBeInTheDocument();
    expect(within(main).queryByText("Conteúdo em preparação")).toBeNull();
    // A suíte bloqueia a rede: a página mostra o estado de erro, sem dados inventados.
    expect(await within(main).findAllByRole("alert")).not.toHaveLength(0);
    const urls = vi.mocked(globalThis.fetch).mock.calls.map(([url]) => String(url));
    expect(urls.length).toBeGreaterThan(0);
    for (const url of urls) expect(url).toMatch(/^\/api\/v1\//);
  });

  it("espaços reservados não exibem números ou métricas inventadas", () => {
    renderApp("/resources");
    expect(within(screen.getByRole("main")).queryByText(/\d/)).toBeNull();
  });

  it("rota desconhecida mostra página não encontrada sem chamar a API", () => {
    renderApp("/rota-sintetica-inexistente");
    expect(screen.getByRole("heading", { level: 1, name: "Página não encontrada" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Ir para a visão geral" })).toHaveAttribute("href", "/");
    expect(globalThis.fetch).not.toHaveBeenCalled();
  });
});
