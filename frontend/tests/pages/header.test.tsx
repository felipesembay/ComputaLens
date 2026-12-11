import { act, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { renderApp } from "../render";

describe("Cabeçalho — rótulos amigáveis (UX-01)", () => {
  it("mostra Ambiente local, Somente leitura e Não avaliado", () => {
    renderApp("/about");
    const banner = screen.getByRole("banner");
    for (const label of ["Ambiente local", "Somente leitura", "Não avaliado"]) {
      expect(within(banner).getByText(label)).toBeVisible();
    }
  });

  it("valores técnicos originais permanecem acessíveis como informação complementar", () => {
    renderApp("/about");
    const banner = screen.getByRole("banner");
    expect(within(banner).getByRole("button", { name: /Não avaliado.*experimental_evaluation: not_evaluated/ })).toBeInTheDocument();
    expect(within(banner).getByRole("button", { name: /Somente leitura.*read_only: true/ })).toBeInTheDocument();
    expect(within(banner).getByRole("button", { name: /Ambiente local.*loopback/ })).toBeInTheDocument();
  });

  it("dica com o valor técnico abre pelo foco do teclado", async () => {
    renderApp("/about");
    const trigger = within(screen.getByRole("banner")).getByRole("button", { name: /Não avaliado/ });
    act(() => trigger.focus());
    expect(await screen.findByRole("tooltip")).toHaveTextContent("experimental_evaluation: not_evaluated");
  });

  it("Não avaliado nunca usa a cor de aprovação", () => {
    renderApp("/about");
    const trigger = within(screen.getByRole("banner")).getByRole("button", { name: /Não avaliado/ });
    expect(trigger.className).not.toMatch(/success/);
  });

  it("os rótulos não consultam a API", () => {
    renderApp("/rota-sintetica-inexistente");
    expect(globalThis.fetch).not.toHaveBeenCalled();
  });
});
