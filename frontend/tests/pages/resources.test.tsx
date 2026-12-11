import { screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import {
  FALLBACK_REASON,
  SESSION_COMPLETE,
  SESSION_FALLBACK,
  detailReportWithoutSections,
  sessionRoutes,
} from "../fixtures/pages";
import { mockApi } from "../fixtures/server";
import { renderApp } from "../render";

const group = (name: string) => screen.findByRole("region", { name });
const metricRow = (container: HTMLElement, metric: string) => within(container).getByRole("row", { name: new RegExp(metric.replace(/\./g, "\\.")) });

describe("Recursos — estatísticas consolidadas", () => {
  it("consulta somente o detalhe da sessão (sem séries temporais)", async () => {
    const api = mockApi(sessionRoutes());
    renderApp(`/resources/${SESSION_COMPLETE}`);
    await group("Máquina (global)");
    expect(api.calls).toEqual([`/api/v1/sessions/${SESSION_COMPLETE}`]);
    expect(api.calls.some((call) => call.includes("series"))).toBe(false);
  });

  it("separa máquina, árvore ComputaLens e crescimento do vídeo", async () => {
    mockApi(sessionRoutes());
    renderApp(`/resources/${SESSION_COMPLETE}`);
    const host = await group("Máquina (global)");
    const tree = screen.getByRole("region", { name: "Árvore ComputaLens" });
    const video = screen.getByRole("region", { name: "Crescimento do vídeo" });
    expect(host).toHaveTextContent("cpu.global.percent_total");
    expect(host).not.toHaveTextContent("mem.tree.rss_bytes");
    expect(tree).toHaveTextContent("mem.tree.rss_bytes");
    expect(tree).not.toHaveTextContent("cpu.global.percent_total");
    expect(within(video).getByRole("heading", { name: "Nenhuma métrica registrada neste grupo" })).toBeInTheDocument();
    expect(host).toHaveTextContent(/inclui outros processos/);
  });

  it("unidade, amostras, disponibilidade e estatísticas preservadas", async () => {
    mockApi(sessionRoutes());
    renderApp(`/resources/${SESSION_COMPLETE}`);
    const host = await group("Máquina (global)");
    const cpu = metricRow(host, "cpu.global.percent_total");
    expect(cpu).toHaveTextContent("% da capacidade total da máquina");
    expect(cpu).toHaveTextContent("12,5");
    expect(cpu).toHaveTextContent("41,5");
    expect(cpu).toHaveTextContent("100,0%");
    expect(cpu).toHaveTextContent("90,0%");
  });

  it("métrica sem amostras válidas: estatísticas indisponíveis com motivo, nunca zero", async () => {
    mockApi(sessionRoutes());
    renderApp(`/resources/${SESSION_COMPLETE}`);
    const host = await group("Máquina (global)");
    const gpu = metricRow(host, "gpu0.temp_c");
    expect(within(gpu).getAllByText("Indisponível").length).toBeGreaterThanOrEqual(5);
    expect(gpu).toHaveTextContent("gpu sintética indisponível: 9");
  });

  it("zero medido aparece como zero", async () => {
    mockApi(sessionRoutes());
    renderApp(`/resources/${SESSION_COMPLETE}`);
    const host = await group("Máquina (global)");
    const cpu = metricRow(host, "cpu.global.percent_total");
    const minCell = within(cpu).getAllByRole("cell")[5]!;
    expect(minCell).toHaveTextContent(/^0$/);
  });

  it("amostragem, host e GPU", async () => {
    mockApi(sessionRoutes());
    renderApp(`/resources/${SESSION_COMPLETE}`);
    const sampling = await group("Amostragem");
    expect(within(sampling).getByText("written_samples").nextElementSibling).toHaveTextContent("9");
    expect(within(sampling).getByText("temporal_coverage").nextElementSibling).toHaveTextContent("90,0%");
    expect(within(sampling).getByText("error").nextElementSibling).toHaveTextContent("Indisponível");
    expect(sampling).toHaveTextContent("gpu_sintetica");
    expect(screen.getByRole("region", { name: "Máquina e GPU" })).toHaveTextContent("campo_a, campo_b");
  });

  it("amostra final separada das estatísticas", async () => {
    mockApi(sessionRoutes());
    renderApp(`/resources/${SESSION_COMPLETE}`);
    const final = await group("Amostra final (fora das estatísticas)");
    expect(final).toHaveTextContent("video.size_bytes");
    expect(final).toHaveTextContent("codigo_sintetico");
    expect(final).toHaveTextContent("gpu sintética indisponível");
  });

  it("armazenamento configurado e observado", async () => {
    mockApi(sessionRoutes());
    renderApp(`/resources/${SESSION_COMPLETE}`);
    const storage = await group("Armazenamento");
    expect(within(storage).getByRole("heading", { name: "Configurado" })).toBeInTheDocument();
    expect(within(storage).getByRole("heading", { name: "Observado" })).toBeInTheDocument();
    expect(storage).toHaveTextContent("2,0 GiB");
    expect(within(storage).getByText("exceeded").nextElementSibling).toHaveTextContent("Não");
  });

  it("não há gráficos de séries temporais", async () => {
    mockApi(sessionRoutes());
    renderApp(`/resources/${SESSION_COMPLETE}`);
    await group("Máquina (global)");
    expect(document.querySelector("svg.recharts-surface, canvas")).toBeNull();
  });
});

describe("Recursos — indisponibilidade", () => {
  it("sem relatório consistente", async () => {
    mockApi(sessionRoutes());
    renderApp(`/resources/${SESSION_FALLBACK}`);
    const notice = await screen.findByRole("region", { name: "Relatório consolidado indisponível" });
    expect(notice).toHaveTextContent(FALLBACK_REASON);
    expect(screen.queryByRole("region", { name: "Máquina (global)" })).toBeNull();
  });

  it("relatório sem seções de recursos e armazenamento", async () => {
    mockApi({ [`/api/v1/sessions/${SESSION_COMPLETE}`]: detailReportWithoutSections });
    renderApp(`/resources/${SESSION_COMPLETE}`);
    expect(await screen.findByRole("region", { name: "Recursos indisponíveis no relatório" })).toBeInTheDocument();
    expect(screen.getByRole("region", { name: "Armazenamento indisponível no relatório" })).toBeInTheDocument();
  });

  it("escolha de sessão sem identificador", async () => {
    mockApi(sessionRoutes());
    renderApp("/resources");
    expect(await screen.findByLabelText("Sessão")).toBeInTheDocument();
  });
});
