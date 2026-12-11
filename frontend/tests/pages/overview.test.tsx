import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { health } from "../fixtures/api";
import { overviewComplete, overviewEmpty } from "../fixtures/pages";
import { PENDING, errorReply, mockApi } from "../fixtures/server";
import { renderApp } from "../render";

const routes = (overview: unknown = overviewComplete) => ({ "/api/v1/overview": overview, "/api/v1/health": health });

const table = (name: RegExp | string) => screen.getByRole("table", { name });
const row = (container: HTMLElement, name: RegExp | string) => within(container).getByRole("row", { name });

describe("Visão geral — dados completos", () => {
  it("consulta somente /api/v1/overview e /api/v1/health, com GET", async () => {
    const api = mockApi(routes());
    renderApp("/");
    await screen.findByRole("table", { name: /Estados das sessões/ });
    expect([...api.calls].sort()).toEqual(["/api/v1/health", "/api/v1/overview"]);
    expect(new Set(api.methods)).toEqual(new Set(["GET"]));
  });

  it("apresenta os indicadores do catálogo exatamente como fornecidos", async () => {
    mockApi(routes());
    renderApp("/");
    const kpis = await screen.findByRole("region", { name: "Catálogo" });
    const value = (label: string) => within(kpis).getByText(label).closest("div")!;
    expect(value("Entradas no catálogo")).toHaveTextContent("47");
    expect(value("Manifestos válidos")).toHaveTextContent("43");
    expect(value("Entradas inválidas")).toHaveTextContent("4");
    expect(value("Relatórios consistentes considerados")).toHaveTextContent("19");
    expect(value("Inconsistências registradas")).toHaveTextContent("11");
  });

  it("lista os estados com atalhos para o catálogo filtrado", async () => {
    mockApi(routes());
    renderApp("/");
    const states = await screen.findByRole("table", { name: /Estados das sessões/ });
    const completed = row(states, /Concluída/);
    expect(completed).toHaveTextContent("31");
    expect(within(completed).getByRole("link", { name: /Concluída/ })).toHaveAttribute("href", "/files?state=completed");
    expect(within(row(states, /Inválida/)).getByRole("link")).toHaveAttribute("href", "/files?state=invalid");
  });

  it("diferencia relatórios disponíveis, indisponíveis, inválidos e desconhecidos", async () => {
    mockApi(routes());
    renderApp("/");
    const reports = await screen.findByRole("table", { name: /Relatórios técnicos/ });
    expect(row(reports, /Consistente/)).toHaveTextContent(/Disponível.*20/);
    expect(row(reports, /^Ausente/)).toHaveTextContent(/Indisponível.*17/);
    expect(row(reports, /Markdown ausente/)).toHaveTextContent(/Indisponível.*3/);
    expect(row(reports, /Divergente/)).toHaveTextContent(/Inválido ou divergente.*2/);
    expect(row(reports, /Manifesto inválido/)).toHaveTextContent(/Desconhecido.*4/);
    expect(within(row(reports, /Consistente/)).getByRole("link")).toHaveAttribute("href", "/files?report_status=consistent");
  });

  it("vereditos técnicos por verificação, com a nota do servidor e sem rótulo de critério CA", async () => {
    mockApi(routes());
    renderApp("/");
    const verdicts = await screen.findByRole("table", { name: /Vereditos técnicos/ });
    expect(row(verdicts, /Integridade/)).toHaveTextContent(/13.*0.*6.*0/);
    expect(row(verdicts, /Reprodutibilidade/)).toHaveTextContent(/0.*0.*0.*19/);
    for (const header of ["Passou", "Falhou", "Inconclusivo", "Indisponível"]) {
      expect(within(verdicts).getByRole("columnheader", { name: header })).toBeInTheDocument();
    }
    expect(within(verdicts).queryByText(/CA-/)).toBeNull();
    expect(screen.getByText("Nota sintética do servidor sobre vereditos técnicos.")).toBeInTheDocument();
    expect(screen.getByText(/não equivalem? a critérios CA-\*/)).toBeInTheDocument();
  });

  it("chave ausente na resposta aparece como indisponível, nunca como zero", async () => {
    const { failed: _omitted, ...byState } = overviewComplete.by_state;
    mockApi(routes({ ...overviewComplete, by_state: byState }));
    renderApp("/");
    const states = await screen.findByRole("table", { name: /Estados das sessões/ });
    const failed = row(states, /Falhou/);
    expect(failed).toHaveTextContent("Indisponível");
    expect(failed).not.toHaveTextContent(/\b0\b/);
  });

  it("mostra versão e estado do servidor local a partir de /api/v1/health", async () => {
    mockApi(routes());
    renderApp("/");
    const server = await screen.findByRole("region", { name: "Servidor local" });
    expect(await within(server).findByText("0.0.0-synthetic")).toBeInTheDocument();
  });

  it("alerta quando o catálogo foi truncado pelo servidor", async () => {
    mockApi(routes({ ...overviewComplete, catalog_truncated: true }));
    renderApp("/");
    expect(await screen.findByText(/Catálogo truncado/)).toBeInTheDocument();
    expect(screen.getByText(/primeiras 2\.000 entradas/)).toBeInTheDocument();
  });
});

describe("Visão geral — estados", () => {
  it("carregamento anunciado enquanto a resposta não chega", async () => {
    mockApi({ "/api/v1/overview": PENDING, "/api/v1/health": PENDING });
    renderApp("/");
    const label = await screen.findByText("Carregando visão geral…");
    expect(label.closest('[role="status"]')).toHaveAttribute("aria-live", "polite");
    expect(screen.queryByRole("table")).toBeNull();
  });

  it("catálogo vazio mostra estado vazio sem inventar dados", async () => {
    mockApi(routes(overviewEmpty));
    renderApp("/");
    expect(await screen.findByRole("heading", { name: "Nenhuma sessão no catálogo" })).toBeInTheDocument();
    expect(screen.queryByRole("table", { name: /Estados das sessões/ })).toBeNull();
  });

  it("servidor indisponível mostra erro e permite nova leitura explícita", async () => {
    const user = userEvent.setup();
    const api = mockApi({ "/api/v1/overview": errorReply(503, "artifact_unreadable", "Raiz de sessões indisponível."), "/api/v1/health": health });
    renderApp("/");
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent("Raiz de sessões indisponível.");
    expect(alert).toHaveTextContent("artifact_unreadable · HTTP 503");
    await user.click(within(alert).getByRole("button", { name: "Tentar novamente" }));
    await waitFor(() => expect(api.calls.filter((call) => call === "/api/v1/overview")).toHaveLength(2));
  });

  it("resposta fora do contrato não é exibida", async () => {
    mockApi(routes({ ...overviewComplete, experimental_evaluation: "evaluated" }));
    renderApp("/");
    expect(await screen.findByText("Resposta fora do contrato")).toBeInTheDocument();
    expect(screen.queryByText("47")).toBeNull();
  });

  it("botão Atualizar refaz a leitura sem polling", async () => {
    const user = userEvent.setup();
    const api = mockApi(routes());
    renderApp("/");
    await screen.findByRole("table", { name: /Estados das sessões/ });
    expect(api.calls.filter((call) => call === "/api/v1/overview")).toHaveLength(1);
    await user.click(screen.getByRole("button", { name: "Atualizar" }));
    await waitFor(() => expect(api.calls.filter((call) => call === "/api/v1/overview")).toHaveLength(2));
  });

  it("cancela a leitura pendente ao sair da página", async () => {
    const user = userEvent.setup();
    const api = mockApi({ "/api/v1/overview": PENDING, "/api/v1/health": PENDING, "/api/v1/about": PENDING });
    renderApp("/");
    await screen.findByText("Carregando visão geral…");
    const nav = screen.getByRole("navigation", { name: "Navegação principal" });
    await user.click(within(nav).getByRole("link", { name: "Sobre" }));
    await waitFor(() => expect(api.signals.slice(0, 2).every((signal) => signal.aborted)).toBe(true));
  });
});

describe("Visão geral — tabela", () => {
  it("usa tabelas semânticas com cabeçalhos de coluna", async () => {
    mockApi(routes());
    renderApp("/");
    const states = await screen.findByRole("table", { name: /Estados das sessões/ });
    expect(within(states).getAllByRole("columnheader").length).toBeGreaterThanOrEqual(2);
    expect(table(/Relatórios técnicos/)).toBeInTheDocument();
  });
});
