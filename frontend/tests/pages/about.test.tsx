import { screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { about, health } from "../fixtures/api";
import { PENDING, errorReply, mockApi } from "../fixtures/server";
import { renderApp } from "../render";

const routes = { "/api/v1/about": about, "/api/v1/health": health };

describe("Sobre — dados da instância local", () => {
  it("consulta somente /api/v1/about e /api/v1/health", async () => {
    const api = mockApi(routes);
    renderApp("/about");
    await screen.findByRole("region", { name: "Versão e ambiente" });
    expect([...api.calls].sort()).toEqual(["/api/v1/about", "/api/v1/health"]);
  });

  it("apresenta versão, Python, modo somente leitura e estado do servidor", async () => {
    mockApi(routes);
    renderApp("/about");
    const card = await screen.findByRole("region", { name: "Versão e ambiente" });
    expect(within(card).getByText("0.0.0-synthetic")).toBeInTheDocument();
    expect(within(card).getByText("3.x-synthetic")).toBeInTheDocument();
    expect(within(card).getByText(/read_only: true/)).toBeInTheDocument();
    expect(await within(card).findByText("ok")).toBeInTheDocument();
  });

  it("declara experimental_evaluation = not_evaluated", async () => {
    mockApi(routes);
    renderApp("/about");
    const card = await screen.findByRole("region", { name: "Versão e ambiente" });
    expect(within(card).getByText("experimental_evaluation: not_evaluated")).toBeInTheDocument();
  });

  it("lista os esquemas suportados", async () => {
    mockApi(routes);
    renderApp("/about");
    const schemas = await screen.findByRole("table", { name: /Esquemas suportados/ });
    expect(within(schemas).getByRole("row", { name: /manifest/ })).toHaveTextContent("1, 2, 3");
    expect(within(schemas).getByRole("row", { name: /report/ })).toHaveTextContent("1");
  });

  it("apresenta os limites com unidades e as notas do servidor", async () => {
    mockApi(routes);
    renderApp("/about");
    const limits = await screen.findByRole("region", { name: "Limites" });
    expect(within(limits).getByText(/1,0 KiB/)).toBeInTheDocument();
    expect(within(limits).getByText(/1\.024 bytes/)).toBeInTheDocument();
    expect(within(limits).getAllByText("synthetic")).toHaveLength(2);
    expect(within(limits).getByText("200")).toBeInTheDocument();
  });

  it("lista limitações conhecidas e advertências", async () => {
    mockApi(routes);
    renderApp("/about");
    const limitations = await screen.findByRole("region", { name: "Limitações conhecidas" });
    expect(within(limitations).getByRole("listitem")).toHaveTextContent("synthetic limitation");
    const warnings = screen.getByRole("region", { name: "Advertências" });
    expect(within(warnings).getByRole("listitem")).toHaveTextContent("synthetic warning");
  });
});

describe("Sobre — estados", () => {
  it("carregamento", async () => {
    mockApi({ "/api/v1/about": PENDING, "/api/v1/health": PENDING });
    renderApp("/about");
    expect(await screen.findByText("Carregando informações da instância…")).toBeInTheDocument();
  });

  it("erro tipado do servidor", async () => {
    mockApi({ "/api/v1/about": errorReply(500, "internal_error", "Falha interna sintética."), "/api/v1/health": health });
    renderApp("/about");
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent("Falha interna sintética.");
    expect(alert).toHaveTextContent("internal_error · HTTP 500");
  });

  it("resposta inválida não é apresentada", async () => {
    mockApi({ "/api/v1/about": { ...about, read_only: false }, "/api/v1/health": health });
    renderApp("/about");
    expect(await screen.findByText("Resposta fora do contrato")).toBeInTheDocument();
    expect(screen.queryByRole("region", { name: "Limites" })).toBeNull();
  });
});
