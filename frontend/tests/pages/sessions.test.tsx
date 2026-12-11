import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import {
  NON_UUID_ENTRY,
  SESSION_BROKEN,
  SESSION_COMPLETE,
  catalogItems,
  catalogPage,
  detailComplete,
} from "../fixtures/pages";
import { PENDING, errorReply, mockApi } from "../fixtures/server";
import { renderApp } from "../render";

const sessionCalls = (calls: string[]) => calls.filter((call) => call.startsWith("/api/v1/sessions"));
const catalogTable = () => screen.findByRole("table", { name: /Sessões do catálogo/ });

describe("Catálogo — listagem", () => {
  it("consulta /api/v1/sessions sem parâmetros padrão e lista as entradas", async () => {
    const api = mockApi({ "/api/v1/sessions": catalogPage() });
    renderApp("/files");
    const table = await catalogTable();
    expect(api.calls).toEqual(["/api/v1/sessions"]);
    expect(within(table).getAllByRole("row")).toHaveLength(catalogItems.length + 1);
    const complete = within(table).getByRole("row", { name: new RegExp(SESSION_COMPLETE) });
    expect(complete).toHaveTextContent("Concluída");
    expect(complete).toHaveTextContent("v3");
    expect(complete).toHaveTextContent("2000-01-01 00:00:00 UTC");
    expect(complete).toHaveTextContent("Consistente");
    expect(within(complete).getByRole("link", { name: SESSION_COMPLETE })).toHaveAttribute("href", `/sessions/${SESSION_COMPLETE}`);
  });

  it("oferece atalhos de integridade, recursos e reprodução por sessão válida", async () => {
    mockApi({ "/api/v1/sessions": catalogPage() });
    renderApp("/files");
    const table = await catalogTable();
    const complete = within(table).getByRole("row", { name: new RegExp(SESSION_COMPLETE) });
    expect(within(complete).getByRole("link", { name: /Integridade da sessão 00000000…/ })).toHaveAttribute("href", `/integrity/${SESSION_COMPLETE}`);
    expect(within(complete).getByRole("link", { name: /Recursos da sessão/ })).toHaveAttribute("href", `/resources/${SESSION_COMPLETE}`);
    expect(within(complete).getByRole("link", { name: /Reprodução da sessão/ })).toHaveAttribute("href", `/playback/${SESSION_COMPLETE}`);
  });

  it("entradas inválidas exibem o motivo; nome fora do padrão não vira link", async () => {
    mockApi({ "/api/v1/sessions": catalogPage() });
    renderApp("/files");
    const table = await catalogTable();
    const broken = within(table).getByRole("row", { name: new RegExp(SESSION_BROKEN) });
    expect(broken).toHaveTextContent("Inválida");
    expect(broken).toHaveTextContent("manifesto sintético ilegível");
    expect(within(broken).getByRole("link", { name: SESSION_BROKEN })).toHaveAttribute("href", `/sessions/${SESSION_BROKEN}`);
    const nonUuid = within(table).getByRole("row", { name: new RegExp(NON_UUID_ENTRY) });
    expect(nonUuid).toHaveTextContent("nome sintético fora do padrão");
    expect(within(nonUuid).queryByRole("link")).toBeNull();
  });

  it("valores ausentes aparecem como indisponíveis", async () => {
    mockApi({ "/api/v1/sessions": catalogPage() });
    renderApp("/files");
    const table = await catalogTable();
    const broken = within(table).getByRole("row", { name: new RegExp(SESSION_BROKEN) });
    expect(within(broken).getAllByText("Indisponível").length).toBeGreaterThan(0);
  });

  it("declara a ordenação do servidor como lexicográfica, não cronológica", async () => {
    mockApi({ "/api/v1/sessions": catalogPage() });
    renderApp("/files");
    await catalogTable();
    expect(screen.getByText(/lexicográfica pelo identificador/)).toHaveTextContent(/não representa ordem cronológica/);
  });

  it("preserva a ordem recebida do servidor", async () => {
    const reversed = [...catalogItems].reverse();
    mockApi({ "/api/v1/sessions": catalogPage({ items: reversed }) });
    renderApp("/files");
    const table = await catalogTable();
    const rows = within(table).getAllByRole("row").slice(1);
    expect(rows.map((row) => row.querySelector("td")?.textContent)).toEqual(reversed.map((entry) => entry.session_id));
  });

  it("anuncia o intervalo exibido e o total", async () => {
    mockApi({ "/api/v1/sessions": catalogPage() });
    renderApp("/files");
    await catalogTable();
    expect(screen.getByText("Exibindo 1–6 de 6 entradas")).toBeInTheDocument();
  });

  it("alerta quando o catálogo foi truncado", async () => {
    mockApi({ "/api/v1/sessions": catalogPage({ catalog_truncated: true }) });
    renderApp("/files");
    await catalogTable();
    expect(screen.getByText(/Catálogo truncado/)).toBeInTheDocument();
  });
});

describe("Catálogo — filtros, busca e paginação", () => {
  it("filtros iniciais vêm da URL e são enviados à API", async () => {
    const api = mockApi({ "/api/v1/sessions": catalogPage() });
    renderApp("/files?state=completed&report_status=consistent&limit=25&offset=25");
    await catalogTable();
    expect(api.calls).toEqual(["/api/v1/sessions?state=completed&report_status=consistent&limit=25&offset=25"]);
    expect(screen.getByLabelText("Estado")).toHaveValue("completed");
    expect(screen.getByLabelText("Relatório")).toHaveValue("consistent");
    expect(screen.getByLabelText("Por página")).toHaveValue("25");
  });

  it("filtro de estado usa select nativo e volta à primeira página", async () => {
    const user = userEvent.setup();
    const api = mockApi({ "/api/v1/sessions": catalogPage() });
    renderApp("/files?offset=50");
    await catalogTable();
    const state = screen.getByLabelText("Estado");
    expect(state.tagName).toBe("SELECT");
    await user.selectOptions(state, "failed");
    await waitFor(() => expect(api.calls.at(-1)).toBe("/api/v1/sessions?state=failed"));
  });

  it("filtro de relatório e tamanho da página", async () => {
    const user = userEvent.setup();
    const api = mockApi({ "/api/v1/sessions": catalogPage() });
    renderApp("/files");
    await catalogTable();
    await user.selectOptions(screen.getByLabelText("Relatório"), "mismatch");
    await waitFor(() => expect(api.calls.at(-1)).toBe("/api/v1/sessions?report_status=mismatch"));
    await user.selectOptions(screen.getByLabelText("Por página"), "100");
    await waitFor(() => expect(api.calls.at(-1)).toBe("/api/v1/sessions?report_status=mismatch&limit=100"));
  });

  it("busca normaliza para minúsculas e só consulta ao enviar", async () => {
    const user = userEvent.setup();
    const api = mockApi({ "/api/v1/sessions": catalogPage() });
    renderApp("/files");
    await catalogTable();
    const field = screen.getByLabelText("Buscar por identificador");
    await user.type(field, "ABC");
    expect(sessionCalls(api.calls)).toHaveLength(1);
    await user.click(screen.getByRole("button", { name: "Buscar" }));
    await waitFor(() => expect(api.calls.at(-1)).toBe("/api/v1/sessions?search=abc"));
  });

  it("busca inválida mostra aviso local e não consulta a API", async () => {
    const user = userEvent.setup();
    const api = mockApi({ "/api/v1/sessions": catalogPage() });
    renderApp("/files");
    await catalogTable();
    const field = screen.getByLabelText("Buscar por identificador");
    await user.type(field, "xyz{Enter}");
    expect(field).toHaveAttribute("aria-invalid", "true");
    expect(field).toHaveAccessibleDescription(/0–9, a–f e hífen/);
    expect(screen.getByText(/Busca inválida/)).toBeInTheDocument();
    expect(sessionCalls(api.calls)).toHaveLength(1);
  });

  it("parâmetros inválidos na URL são ignorados e informados", async () => {
    const api = mockApi({ "/api/v1/sessions": catalogPage() });
    renderApp("/files?state=bogus&limit=999&search=XYZ!");
    await catalogTable();
    expect(api.calls).toEqual(["/api/v1/sessions"]);
    expect(screen.getByText(/Parâmetros da URL ignorados/)).toHaveTextContent(/estado.*busca.*por página/);
  });

  it("limpar filtros remove todos os parâmetros", async () => {
    const user = userEvent.setup();
    const api = mockApi({ "/api/v1/sessions": catalogPage() });
    renderApp("/files?state=completed&search=00");
    await catalogTable();
    await user.click(screen.getByRole("button", { name: "Limpar filtros" }));
    await waitFor(() => expect(api.calls.at(-1)).toBe("/api/v1/sessions"));
    expect(screen.getByLabelText("Buscar por identificador")).toHaveValue("");
  });

  it("paginação usa offset e has_more do servidor", async () => {
    const user = userEvent.setup();
    const api = mockApi({
      "/api/v1/sessions": (url: URL) =>
        new Response(
          JSON.stringify(
            url.searchParams.get("offset") === "50"
              ? catalogPage({ total: 56, offset: 50, has_more: false })
              : catalogPage({ total: 56, offset: 0, has_more: true }),
          ),
          { headers: { "content-type": "application/json" } },
        ),
    });
    renderApp("/files");
    await catalogTable();
    const pagination = screen.getByRole("navigation", { name: "Paginação do catálogo" });
    expect(within(pagination).getByRole("button", { name: "Página anterior" })).toBeDisabled();
    await user.click(within(pagination).getByRole("button", { name: "Próxima página" }));
    await waitFor(() => expect(api.calls.at(-1)).toBe("/api/v1/sessions?offset=50"));
    expect(await screen.findByText("Exibindo 51–56 de 56 entradas")).toBeInTheDocument();
    expect(within(pagination).getByRole("button", { name: "Próxima página" })).toBeDisabled();
    await user.click(within(pagination).getByRole("button", { name: "Página anterior" }));
    await waitFor(() => expect(api.calls.at(-1)).toBe("/api/v1/sessions"));
  });

  it("trocar o filtro cancela a leitura anterior ainda pendente", async () => {
    const user = userEvent.setup();
    let first = true;
    const api = mockApi({
      "/api/v1/sessions": () => {
        if (first) {
          first = false;
          return new Promise<Response>(() => undefined) as unknown as Response;
        }
        return new Response(JSON.stringify(catalogPage()), { headers: { "content-type": "application/json" } });
      },
    });
    renderApp("/files");
    await screen.findByText("Carregando sessões…");
    await user.selectOptions(screen.getByLabelText("Estado"), "completed");
    await catalogTable();
    expect(api.signals[0]?.aborted).toBe(true);
    expect(api.signals.at(-1)?.aborted).toBe(false);
  });
});

describe("Catálogo — estados", () => {
  it("carregamento", async () => {
    mockApi({ "/api/v1/sessions": PENDING });
    renderApp("/files");
    expect(await screen.findByText("Carregando sessões…")).toBeInTheDocument();
  });

  it("catálogo vazio sem filtros", async () => {
    mockApi({ "/api/v1/sessions": catalogPage({ items: [], total: 0 }) });
    renderApp("/files");
    expect(await screen.findByRole("heading", { name: "Nenhuma sessão no catálogo" })).toBeInTheDocument();
  });

  it("nenhum resultado para os filtros oferece limpar filtros", async () => {
    mockApi({ "/api/v1/sessions": catalogPage({ items: [], total: 0 }) });
    renderApp("/files?state=failed");
    expect(await screen.findByRole("heading", { name: "Nenhuma sessão corresponde aos filtros" })).toBeInTheDocument();
  });

  it("página além do total oferece voltar ao início", async () => {
    const user = userEvent.setup();
    const api = mockApi({ "/api/v1/sessions": catalogPage({ items: [], total: 6, offset: 400 }) });
    renderApp("/files?offset=400");
    expect(await screen.findByRole("heading", { name: "Página sem resultados" })).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Voltar à primeira página" }));
    await waitFor(() => expect(api.calls.at(-1)).toBe("/api/v1/sessions"));
  });

  it("recusa tipada do servidor", async () => {
    mockApi({ "/api/v1/sessions": errorReply(400, "invalid_parameter", "Parâmetro de consulta inválido.") });
    renderApp("/files");
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent("Parâmetro de consulta inválido.");
    expect(alert).toHaveTextContent("invalid_parameter · HTTP 400");
  });

  it("resposta inválida", async () => {
    mockApi({ "/api/v1/sessions": { ...catalogPage(), items: [{ session_id: 1 }] } });
    renderApp("/files");
    expect(await screen.findByText("Resposta fora do contrato")).toBeInTheDocument();
  });
});

describe("Catálogo → detalhes", () => {
  it("navega do catálogo para os detalhes da sessão", async () => {
    const user = userEvent.setup();
    mockApi({ "/api/v1/sessions": catalogPage(), [`/api/v1/sessions/${SESSION_COMPLETE}`]: detailComplete });
    renderApp("/files");
    const table = await catalogTable();
    await user.click(within(table).getByRole("link", { name: SESSION_COMPLETE }));
    expect(await screen.findByRole("heading", { level: 1, name: "Sessão" })).toBeInTheDocument();
    expect(await screen.findByRole("region", { name: "Identificação" })).toHaveTextContent(SESSION_COMPLETE);
  });
});
