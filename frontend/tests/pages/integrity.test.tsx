import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import {
  FALLBACK_REASON,
  SESSION_BROKEN,
  SESSION_COMPLETE,
  SESSION_FALLBACK,
  catalogPage,
  detailReportWithoutSections,
  sessionRoutes,
} from "../fixtures/pages";
import { errorReply, mockApi } from "../fixtures/server";
import { renderApp } from "../render";

const verdicts = () => screen.findByRole("region", { name: "Vereditos técnicos" });
const check = (container: HTMLElement, name: string) => within(container).getByRole("heading", { name }).closest("div")!;

describe("Integridade — escolha da sessão", () => {
  it("lista as sessões do catálogo em select nativo e abre a escolhida", async () => {
    const user = userEvent.setup();
    const api = mockApi(sessionRoutes());
    renderApp("/integrity");
    const picker = await screen.findByLabelText("Sessão");
    expect(picker.tagName).toBe("SELECT");
    expect(api.calls).toEqual(["/api/v1/sessions?limit=200"]);
    const options = within(picker).getAllByRole("option").map((option) => option.getAttribute("value"));
    expect(options).toContain(SESSION_COMPLETE);
    expect(options).not.toContain("entrada-sintetica");
    expect(options).not.toContain(SESSION_BROKEN);
    await user.selectOptions(picker, SESSION_COMPLETE);
    await user.click(screen.getByRole("button", { name: "Abrir" }));
    expect(await verdicts()).toBeInTheDocument();
    expect(api.calls.at(-1)).toBe(`/api/v1/sessions/${SESSION_COMPLETE}`);
  });

  it("informa quando há mais sessões do que as listadas", async () => {
    mockApi(sessionRoutes(undefined, catalogPage({ has_more: true, total: 260, limit: 200 })));
    renderApp("/integrity");
    await screen.findByLabelText("Sessão");
    expect(screen.getByText(/primeiras 200 de 260 entradas/)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Abrir o catálogo de sessões" })).toHaveAttribute("href", "/files");
  });

  it("catálogo vazio", async () => {
    mockApi({ "/api/v1/sessions": catalogPage({ items: [], total: 0 }) });
    renderApp("/integrity");
    expect(await screen.findByRole("heading", { name: "Nenhuma sessão disponível" })).toBeInTheDocument();
  });

  it("erro ao listar as sessões", async () => {
    mockApi({ "/api/v1/sessions": errorReply(503, "artifact_unreadable", "Raiz de sessões ilegível.") });
    renderApp("/integrity");
    expect(await screen.findByRole("alert")).toHaveTextContent("artifact_unreadable · HTTP 503");
  });
});

describe("Integridade — resultados consolidados", () => {
  it("declara que integridade técnica não equivale a critério CA nem a avaliação experimental", async () => {
    mockApi(sessionRoutes());
    renderApp(`/integrity/${SESSION_COMPLETE}`);
    await verdicts();
    expect(screen.getByText(/não equivale a critérios CA-\* nem a avaliação experimental/)).toBeInTheDocument();
  });

  it("vereditos aprovados, reprovados, inconclusivos e indisponíveis distintos", async () => {
    mockApi(sessionRoutes());
    renderApp(`/integrity/${SESSION_COMPLETE}`);
    const card = await verdicts();
    expect(check(card, "Integridade")).toHaveTextContent("Passou");
    expect(check(card, "Completude")).toHaveTextContent("Inconclusivo");
    expect(check(card, "Completude")).toHaveTextContent("motivo sintético de completude");
    expect(check(card, "Completude")).toHaveTextContent("nota sintética de completude");
    expect(check(card, "Conformidade")).toHaveTextContent("Falhou");
    expect(check(card, "Reprodutibilidade")).toHaveTextContent("Indisponível");
    expect(check(card, "Reprodutibilidade")).toHaveTextContent("sem análise anterior sintética");
  });

  it("valor nulo aparece como indisponível e zero aparece como zero", async () => {
    mockApi(sessionRoutes());
    renderApp(`/integrity/${SESSION_COMPLETE}`);
    const card = await verdicts();
    const completeness = check(card, "Completude");
    const shortfall = within(completeness).getByText("shortfall_seconds").nextElementSibling!;
    expect(shortfall).toHaveTextContent("Indisponível");
    const packets = screen.getByRole("region", { name: "Pacotes e decodificação" });
    const ptsMissing = within(packets).getByText("pts_missing").nextElementSibling!;
    expect(ptsMissing).toHaveTextContent(/^0$/);
  });

  it("itens de conformidade em tabela", async () => {
    mockApi(sessionRoutes());
    renderApp(`/integrity/${SESSION_COMPLETE}`);
    const table = await screen.findByRole("table", { name: /Conformidade por item/ });
    const resolution = within(table).getByRole("row", { name: /resolution/ });
    expect(resolution).toHaveTextContent(/Falhou.*640x360.*320x180.*resolução sintética divergente/);
    expect(within(table).getByRole("row", { name: /duration/ })).toHaveTextContent("Indisponível");
  });

  it("separa pacotes (demux) de decodificação", async () => {
    mockApi(sessionRoutes());
    renderApp(`/integrity/${SESSION_COMPLETE}`);
    await verdicts();
    const panel = screen.getByRole("region", { name: "Pacotes e decodificação" });
    expect(within(panel).getByRole("heading", { name: "Pacotes (demux)" })).toBeInTheDocument();
    expect(within(panel).getByRole("heading", { name: "Decodificação" })).toBeInTheDocument();
  });

  it("estatísticas e histograma de intervalos já consolidados, em tabelas", async () => {
    mockApi(sessionRoutes());
    renderApp(`/integrity/${SESSION_COMPLETE}`);
    const stats = await screen.findByRole("table", { name: /Intervalos entre quadros/ });
    expect(within(stats).getByRole("row", { name: /p50/ })).toHaveTextContent("33,33");
    expect(within(stats).getByRole("row", { name: /max/ })).toHaveTextContent("66,71");
    const histogram = screen.getByRole("table", { name: /Histograma de intervalos/ });
    expect(within(histogram).getByRole("row", { name: /0,5T a 1,5T/ })).toHaveTextContent("295");
    expect(within(histogram).getByRole("row", { name: /≥ 2,5T/ })).toHaveTextContent("Indisponível");
    expect(within(within(histogram).getByRole("row", { name: /< 0,5T/ })).getByRole("cell")).toHaveTextContent(/^0$/);
  });

  it("não consulta outros endpoints nem séries temporais", async () => {
    const api = mockApi(sessionRoutes());
    renderApp(`/integrity/${SESSION_COMPLETE}`);
    await verdicts();
    expect(api.calls).toEqual([`/api/v1/sessions/${SESSION_COMPLETE}`]);
  });

  it("navegação entre as visões da sessão marca Integridade", async () => {
    mockApi(sessionRoutes());
    renderApp(`/integrity/${SESSION_COMPLETE}`);
    await verdicts();
    const views = screen.getByRole("navigation", { name: "Visões da sessão" });
    expect(within(views).getByRole("link", { name: "Integridade" })).toHaveAttribute("aria-current", "page");
    expect(screen.getByRole("link", { name: "Escolher outra sessão" })).toHaveAttribute("href", "/integrity");
  });
});

describe("Integridade — indisponibilidade", () => {
  it("sem relatório consistente: motivo do servidor, sem vereditos", async () => {
    mockApi(sessionRoutes());
    renderApp(`/integrity/${SESSION_FALLBACK}`);
    const notice = await screen.findByRole("region", { name: "Relatório consolidado indisponível" });
    expect(notice).toHaveTextContent(FALLBACK_REASON);
    expect(screen.queryByRole("region", { name: "Vereditos técnicos" })).toBeNull();
  });

  it("relatório sem seção de qualidade", async () => {
    mockApi({ [`/api/v1/sessions/${SESSION_COMPLETE}`]: detailReportWithoutSections });
    renderApp(`/integrity/${SESSION_COMPLETE}`);
    expect(await screen.findByRole("region", { name: "Análise de qualidade indisponível" })).toBeInTheDocument();
  });

  it("manifesto inválido", async () => {
    mockApi(sessionRoutes());
    renderApp(`/integrity/${SESSION_BROKEN}`);
    expect(await screen.findByRole("region", { name: "Manifesto inválido ou ilegível" })).toBeInTheDocument();
  });

  it("identificador inválido não consulta a API", async () => {
    const api = mockApi(sessionRoutes());
    renderApp("/integrity/invalido");
    expect(await screen.findByRole("alert")).toHaveTextContent("Identificador de sessão inválido");
    await waitFor(() => expect(api.calls).toEqual([]));
  });
});
