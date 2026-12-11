import { screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import {
  FALLBACK_NOTE,
  FALLBACK_REASON,
  SESSION_BROKEN,
  SESSION_COMPLETE,
  SESSION_FALLBACK,
  SESSION_V1,
  detailComplete,
  sessionRoutes,
} from "../fixtures/pages";
import { PENDING, errorReply, mockApi } from "../fixtures/server";
import { renderApp } from "../render";

const identification = () => screen.findByRole("region", { name: "Identificação" });

describe("Detalhes — sessão completa (manifesto v3, relatório consistente)", () => {
  it("consulta somente o detalhe da sessão", async () => {
    const api = mockApi(sessionRoutes());
    renderApp(`/sessions/${SESSION_COMPLETE}`);
    await identification();
    expect(api.calls).toEqual([`/api/v1/sessions/${SESSION_COMPLETE}`]);
  });

  it("identificação com UUID completo, estado, esquema e criação", async () => {
    mockApi(sessionRoutes());
    renderApp(`/sessions/${SESSION_COMPLETE}`);
    const card = await identification();
    expect(card).toHaveTextContent(SESSION_COMPLETE);
    expect(card).toHaveTextContent("Concluída");
    expect(card).toHaveTextContent("v3");
    expect(card).toHaveTextContent("2000-01-01 00:00:00 UTC");
  });

  it("navegação entre as visões da mesma sessão", async () => {
    mockApi(sessionRoutes());
    renderApp(`/sessions/${SESSION_COMPLETE}`);
    await identification();
    const views = screen.getByRole("navigation", { name: "Visões da sessão" });
    expect(within(views).getByRole("link", { name: "Detalhes" })).toHaveAttribute("aria-current", "page");
    expect(within(views).getByRole("link", { name: "Integridade" })).toHaveAttribute("href", `/integrity/${SESSION_COMPLETE}`);
    expect(within(views).getByRole("link", { name: "Recursos" })).toHaveAttribute("href", `/resources/${SESSION_COMPLETE}`);
    expect(within(views).getByRole("link", { name: "Reprodução" })).toHaveAttribute("href", `/playback/${SESSION_COMPLETE}`);
  });

  it("disponibilidade dos artefatos e estado do par de relatórios", async () => {
    mockApi(sessionRoutes());
    renderApp(`/sessions/${SESSION_COMPLETE}`);
    const artifacts = await screen.findByRole("table", { name: /Disponibilidade dos artefatos/ });
    for (const name of ["manifest", "quality", "resources", "video"]) {
      expect(within(artifacts).getByRole("row", { name: new RegExp(name) })).toHaveTextContent("Presente");
    }
    expect(screen.getByRole("region", { name: "Par de relatórios" })).toHaveTextContent("Consistente");
  });

  it("relatório consolidado: proveniência, informações ausentes, inconsistências e advertências", async () => {
    mockApi(sessionRoutes());
    renderApp(`/sessions/${SESSION_COMPLETE}`);
    const report = await screen.findByRole("region", { name: "Relatório consolidado" });
    expect(report).toHaveTextContent(detailComplete.report_projection!.report_digest);
    const provenance = screen.getByRole("table", { name: /Proveniência/ });
    expect(within(provenance).getByRole("row", { name: /quality\.json/ })).toHaveTextContent("4,0 KiB");
    const missing = screen.getByRole("table", { name: /Informações ausentes/ });
    expect(missing).toHaveTextContent("nenhuma amostra periódica válida (sintético)");
    const inconsistencies = screen.getByRole("table", { name: /Inconsistências/ });
    expect(inconsistencies).toHaveTextContent("inconsistencia_sintetica");
    expect(inconsistencies).toHaveTextContent("manifest.json, quality.json");
    expect(screen.getByRole("region", { name: "Advertências e limitações do relatório" })).toHaveTextContent("advertência sintética do relatório");
    expect(screen.getByText("nota sintética de projeção: campo ignorado")).toBeInTheDocument();
  });

  it("manifesto: configuração, versões, gravação e monitoramento sem caminhos privados", async () => {
    mockApi(sessionRoutes());
    renderApp(`/sessions/${SESSION_COMPLETE}`);
    const manifest = await screen.findByRole("region", { name: "Manifesto" });
    expect(within(manifest).getByRole("heading", { name: "Configuração" })).toBeInTheDocument();
    expect(within(manifest).getByRole("heading", { name: "Versões" })).toBeInTheDocument();
    expect(within(manifest).getByRole("heading", { name: "Gravação" })).toBeInTheDocument();
    expect(within(manifest).getByRole("heading", { name: "Monitoramento" })).toBeInTheDocument();
    expect(manifest).toHaveTextContent("codificador_sintetico");
    expect(manifest).toHaveTextContent("1,0 GiB");
    expect(document.body).not.toHaveTextContent("sessions_root");
  });

  it("experimental_evaluation permanece not_evaluated", async () => {
    mockApi(sessionRoutes());
    renderApp(`/sessions/${SESSION_COMPLETE}`);
    await identification();
    expect(within(screen.getByRole("banner")).getByText("experimental_evaluation: not_evaluated")).toBeInTheDocument();
  });
});

describe("Detalhes — relatório indisponível (fallback)", () => {
  it("mostra o motivo e a orientação do servidor sem fabricar métricas", async () => {
    mockApi(sessionRoutes());
    renderApp(`/sessions/${SESSION_FALLBACK}`);
    const notice = await screen.findByRole("region", { name: "Relatório consolidado indisponível" });
    expect(notice).toHaveTextContent(FALLBACK_REASON);
    expect(notice).toHaveTextContent(FALLBACK_NOTE);
    expect(screen.queryByRole("table", { name: /Proveniência/ })).toBeNull();
    const artifacts = screen.getByRole("table", { name: /Disponibilidade dos artefatos/ });
    expect(within(artifacts).getByRole("row", { name: /resources/ })).toHaveTextContent(/Desconhecido.*erro sintético de leitura/);
    expect(screen.getByRole("region", { name: "Par de relatórios" })).toHaveTextContent(/Ausente.*nenhum relatório sintético/);
  });

  it("monitoramento ausente no manifesto v2 aparece como indisponível", async () => {
    mockApi(sessionRoutes());
    renderApp(`/sessions/${SESSION_FALLBACK}`);
    const manifest = await screen.findByRole("region", { name: "Manifesto" });
    const monitoring = within(manifest).getByRole("heading", { name: "Monitoramento" }).parentElement!;
    expect(monitoring).toHaveTextContent(/Indisponível.*não registrado no manifesto v2/);
  });

  it("manifesto v1 sem gravação", async () => {
    mockApi(sessionRoutes());
    renderApp(`/sessions/${SESSION_V1}`);
    const card = await identification();
    expect(card).toHaveTextContent("v1");
    expect(card).toHaveTextContent("Criada");
    const manifest = screen.getByRole("region", { name: "Manifesto" });
    expect(within(manifest).getByRole("heading", { name: "Gravação" }).parentElement).toHaveTextContent("não registrado no manifesto v1");
  });
});

describe("Detalhes — sessão inválida e erros", () => {
  it("manifesto inválido mostra apenas identificador e motivo", async () => {
    mockApi(sessionRoutes());
    renderApp(`/sessions/${SESSION_BROKEN}`);
    const notice = await screen.findByRole("region", { name: "Manifesto inválido ou ilegível" });
    expect(notice).toHaveTextContent("manifesto sintético ilegível");
    expect(screen.queryByRole("table", { name: /Disponibilidade dos artefatos/ })).toBeNull();
    expect(screen.queryByRole("region", { name: "Manifesto" })).toBeNull();
  });

  it("sessão inexistente: recusa tipada 404", async () => {
    mockApi({});
    renderApp(`/sessions/${SESSION_COMPLETE}`);
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent("not_found · HTTP 404");
  });

  it("sessão inexistente com envelope session_not_found", async () => {
    mockApi({ [`/api/v1/sessions/${SESSION_COMPLETE}`]: errorReply(404, "session_not_found", "Sessão inexistente na raiz autorizada.") });
    renderApp(`/sessions/${SESSION_COMPLETE}`);
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent("Sessão inexistente na raiz autorizada.");
    expect(alert).toHaveTextContent("session_not_found · HTTP 404");
  });

  it("identificador fora do padrão é recusado localmente, sem consulta e sem eco", async () => {
    const api = mockApi(sessionRoutes());
    renderApp("/sessions/NAO-E-UUID");
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent("Identificador de sessão inválido");
    expect(document.body).not.toHaveTextContent("NAO-E-UUID");
    expect(api.calls).toEqual([]);
  });

  it("resposta de outra sessão é recusada", async () => {
    mockApi({ [`/api/v1/sessions/${SESSION_COMPLETE}`]: { ...detailComplete, session_id: SESSION_FALLBACK } });
    renderApp(`/sessions/${SESSION_COMPLETE}`);
    expect(await screen.findByText("Resposta fora do contrato")).toBeInTheDocument();
    expect(screen.queryByRole("region", { name: "Identificação" })).toBeNull();
  });

  it("carregamento", async () => {
    mockApi({ [`/api/v1/sessions/${SESSION_COMPLETE}`]: PENDING });
    renderApp(`/sessions/${SESSION_COMPLETE}`);
    expect(await screen.findByText("Carregando sessão…")).toBeInTheDocument();
  });
});
