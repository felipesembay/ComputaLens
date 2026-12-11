import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { ApiError } from "@/api/client";
import { ChartCard } from "@/components/domain/ChartCard";
import { EmptyState } from "@/components/domain/EmptyState";
import { ErrorBoundary } from "@/components/domain/ErrorBoundary";
import { ErrorState } from "@/components/domain/ErrorState";
import { ExperimentalBanner } from "@/components/domain/ExperimentalBanner";
import { LoadingState } from "@/components/domain/LoadingState";
import { NullableValue } from "@/components/domain/NullableValue";
import { StatusBadge } from "@/components/domain/StatusBadge";
import { formatBytes } from "@/lib/format";

import { expectNoAxeViolations } from "../a11y";

describe("NullableValue — null ≠ 0", () => {
  it.each([null, undefined, Number.NaN])("%s aparece como — e Indisponível", (value) => {
    const { container } = render(<NullableValue value={value} />);
    expect(container).toHaveTextContent("—");
    expect(screen.getByText("Indisponível")).toBeInTheDocument();
    expect(container).not.toHaveTextContent("0");
  });

  it("zero aparece como zero com unidade, sem selo de indisponível", () => {
    render(<NullableValue value={0} format={formatBytes} />);
    expect(screen.getByText("0 B")).toBeInTheDocument();
    expect(screen.queryByText("Indisponível")).not.toBeInTheDocument();
  });

  it("zero sem formatador também é exibido", () => {
    render(<NullableValue value={0} unit="quadros" />);
    expect(screen.getByText("0 quadros")).toBeInTheDocument();
  });

  it("mostra o motivo da ausência como texto acessível", () => {
    render(<NullableValue value={null} reason="coletor sem amostras" />);
    expect(screen.getByText("coletor sem amostras")).toBeInTheDocument();
  });

  it("formatador que rejeita o valor também resulta em indisponível", () => {
    render(<NullableValue value={-1} format={formatBytes} />);
    expect(screen.getByText("Indisponível")).toBeInTheDocument();
  });

  it("texto é exibido sem interpretação de HTML", () => {
    const { container } = render(<NullableValue value={"<img src=x onerror=alert(1)>"} />);
    expect(container.querySelector("img")).toBeNull();
    expect(container).toHaveTextContent("<img src=x onerror=alert(1)>");
  });
});

describe("StatusBadge — texto e ícone, nunca somente cor", () => {
  it.each([
    ["verdict", "passed", "Passou"],
    ["verdict", "failed", "Falhou"],
    ["verdict", "inconclusive", "Inconclusivo"],
    ["verdict", "unavailable", "Indisponível"],
    ["state", "completed", "Concluída"],
    ["state", "recording", "Gravando"],
    ["state", "invalid", "Inválida"],
    ["pair", "consistent", "Consistente"],
    ["pair", "mismatch", "Divergente"],
    ["pair", "missing_json", "JSON ausente"],
    ["availability", "present", "Presente"],
    ["availability", "unsafe", "Inseguro"],
  ] as const)("%s %s → %s", (kind, value, label) => {
    render(<StatusBadge kind={kind} value={value} />);
    expect(screen.getByText(label)).toBeInTheDocument();
  });

  it("valor desconhecido aparece como texto neutro", () => {
    render(<StatusBadge kind="state" value="novo_estado" />);
    expect(screen.getByText("novo_estado")).toBeInTheDocument();
  });

  it("ausência aparece como Indisponível", () => {
    render(<StatusBadge kind="pair" value={null} />);
    expect(screen.getByText("Indisponível")).toBeInTheDocument();
  });

  it("vereditos técnicos nunca são rotulados como critério CA", () => {
    const { container } = render(<StatusBadge kind="verdict" value="passed" />);
    expect(container).not.toHaveTextContent(/CA-/);
  });
});

describe("ExperimentalBanner", () => {
  it("declara somente leitura, loopback e not_evaluated", () => {
    render(<ExperimentalBanner />);
    expect(screen.getByText("Somente leitura · Loopback")).toBeInTheDocument();
    expect(screen.getByText("experimental_evaluation: not_evaluated")).toBeInTheDocument();
  });
});

describe("estados genéricos", () => {
  it("LoadingState anuncia carregamento", async () => {
    const { container } = render(<LoadingState label="Carregando sessões…" />);
    expect(screen.getByRole("status")).toHaveTextContent("Carregando sessões…");
    expect(screen.getByRole("status")).toHaveAttribute("aria-live", "polite");
    await expectNoAxeViolations(container);
  });

  it("EmptyState mostra título, descrição e ação opcional", async () => {
    const { container } = render(
      <EmptyState title="Nenhuma sessão" description="O catálogo está vazio." action={<button type="button">Atualizar</button>} />,
    );
    expect(screen.getByRole("heading", { name: "Nenhuma sessão" })).toBeInTheDocument();
    expect(screen.getByText("O catálogo está vazio.")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Atualizar" })).toBeInTheDocument();
    await expectNoAxeViolations(container);
  });

  it("ErrorState mostra código sanitizado, mensagem e repetição", async () => {
    const onRetry = vi.fn();
    const error = new ApiError("http", "Sessão não encontrada.", { status: 404, code: "session_not_found" });
    const { container } = render(<ErrorState error={error} onRetry={onRetry} />);
    const alert = screen.getByRole("alert");
    expect(alert).toHaveTextContent("session_not_found");
    expect(alert).toHaveTextContent("HTTP 404");
    expect(alert).toHaveTextContent("Sessão não encontrada.");
    await userEvent.click(screen.getByRole("button", { name: "Tentar novamente" }));
    expect(onRetry).toHaveBeenCalledTimes(1);
    await expectNoAxeViolations(container);
  });

  it("ErrorState distingue servidor indisponível", () => {
    render(<ErrorState error={new ApiError("network", "Servidor local indisponível.")} />);
    expect(screen.getByRole("alert")).toHaveTextContent("Servidor local indisponível.");
    expect(screen.queryByRole("button")).not.toBeInTheDocument();
  });

  it("ChartCard exige alternativa tabular e não desenha gráfico", () => {
    const { container } = render(
      <ChartCard title="Distribuição" description="Somente contêiner" table={<table aria-label="Dados"><tbody><tr><td>1</td></tr></tbody></table>} />,
    );
    expect(screen.getByRole("heading", { name: "Distribuição" })).toBeInTheDocument();
    expect(screen.getByRole("table", { name: "Dados" })).toBeInTheDocument();
    expect(container.querySelector("svg.recharts-surface")).toBeNull();
  });
});

describe("ErrorBoundary", () => {
  it("evita tela branca e não expõe detalhes internos", () => {
    vi.spyOn(console, "error").mockImplementation(() => undefined);
    function Broken(): never {
      throw new Error("detalhe interno /home/sintetico");
    }
    render(
      <ErrorBoundary>
        <Broken />
      </ErrorBoundary>,
    );
    expect(screen.getByRole("alert")).toHaveTextContent("A interface encontrou um erro inesperado.");
    expect(document.body).not.toHaveTextContent("/home/sintetico");
  });
});
