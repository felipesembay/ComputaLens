import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { THEME_STORAGE_KEY } from "@/hooks/useTheme";

import { SYNTHETIC_SESSION_ID } from "../fixtures/api";
import { renderApp } from "../render";

const NAV_LABEL = "Navegação principal";

describe("AppShell — landmarks e estrutura", () => {
  it("tem banner, navegação principal e um único main", () => {
    renderApp("/");
    expect(screen.getByRole("banner")).toBeInTheDocument();
    expect(screen.getByRole("navigation", { name: NAV_LABEL })).toBeInTheDocument();
    expect(screen.getAllByRole("main")).toHaveLength(1);
    expect(screen.getByRole("navigation", { name: "Trilha de navegação" })).toBeInTheDocument();
  });

  it("mostra a identidade visual", () => {
    renderApp("/");
    expect(screen.getByText("ComputaLens")).toBeInTheDocument();
    expect(screen.getByText("Measure what performance costs.")).toBeInTheDocument();
  });

  it("link de salto é o primeiro foco e aponta para o conteúdo principal", async () => {
    const user = userEvent.setup();
    renderApp("/");
    await user.tab();
    const skip = screen.getByRole("link", { name: "Pular para o conteúdo principal" });
    expect(skip).toHaveFocus();
    const main = screen.getByRole("main");
    expect(skip).toHaveAttribute("href", `#${main.id}`);
    expect(main).toHaveAttribute("tabindex", "-1");
  });

  it("selo not_evaluated está sempre visível no cabeçalho", () => {
    renderApp("/about");
    expect(within(screen.getByRole("banner")).getByText("experimental_evaluation: not_evaluated")).toBeInTheDocument();
  });
});

describe("navegação e rota ativa", () => {
  it.each([
    ["/", "Visão geral"],
    ["/files", "Sessões"],
    [`/sessions/${SYNTHETIC_SESSION_ID}`, "Sessões"],
    ["/integrity", "Integridade"],
    [`/integrity/${SYNTHETIC_SESSION_ID}`, "Integridade"],
    ["/resources", "Recursos"],
    [`/resources/${SYNTHETIC_SESSION_ID}`, "Recursos"],
    ["/playback", "Reprodução"],
    [`/playback/${SYNTHETIC_SESSION_ID}`, "Reprodução"],
    ["/about", "Sobre"],
  ])("%s marca %s como atual", (path, label) => {
    renderApp(path);
    const nav = screen.getByRole("navigation", { name: NAV_LABEL });
    const current = within(nav).getAllByRole("link").filter((link) => link.getAttribute("aria-current") === "page");
    expect(current.map((link) => link.textContent)).toEqual([label]);
  });

  it("navega pelo teclado e move o foco para o conteúdo principal", async () => {
    const user = userEvent.setup();
    renderApp("/");
    const link = within(screen.getByRole("navigation", { name: NAV_LABEL })).getByRole("link", { name: "Recursos" });
    link.focus();
    await user.keyboard("{Enter}");
    expect(await screen.findByRole("heading", { level: 1, name: "Recursos" })).toBeInTheDocument();
    await waitFor(() => expect(screen.getByRole("main")).toHaveFocus());
    expect(document.title).toBe("Recursos · ComputaLens — Measure what performance costs.");
  });
});

describe("breadcrumbs", () => {
  it("raiz mostra somente a página atual", () => {
    renderApp("/");
    const trail = screen.getByRole("navigation", { name: "Trilha de navegação" });
    const items = within(trail).getAllByRole("listitem");
    expect(items.map((item) => item.textContent)).toEqual(["Visão geral"]);
    expect(within(trail).getByText("Visão geral")).toHaveAttribute("aria-current", "page");
  });

  it("sessão mostra a cadeia até o identificador abreviado", () => {
    renderApp(`/integrity/${SYNTHETIC_SESSION_ID}`);
    const trail = screen.getByRole("navigation", { name: "Trilha de navegação" });
    expect(within(trail).getByRole("link", { name: "Integridade" })).toHaveAttribute("href", "/integrity");
    expect(within(trail).getByText("Sessão 00000000…")).toHaveAttribute("aria-current", "page");
  });

  it("identificador fora do padrão não é ecoado na trilha", () => {
    renderApp("/sessions/not-a-uuid");
    const trail = screen.getByRole("navigation", { name: "Trilha de navegação" });
    expect(trail).not.toHaveTextContent("not-a-uuid");
    expect(within(trail).getByText("Identificador inválido")).toBeInTheDocument();
  });
});

describe("navegação responsiva", () => {
  it("menu móvel abre como diálogo, navega e fecha", async () => {
    const user = userEvent.setup();
    renderApp("/");
    const toggle = screen.getByRole("button", { name: "Abrir menu de navegação" });
    expect(toggle).toHaveAttribute("aria-expanded", "false");
    await user.click(toggle);
    const dialog = await screen.findByRole("dialog", { name: "Menu de navegação" });
    expect(toggle).toHaveAttribute("aria-expanded", "true");
    await user.click(within(dialog).getByRole("link", { name: "Sobre" }));
    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
    expect(screen.getByRole("heading", { level: 1, name: "Sobre" })).toBeInTheDocument();
  });

  it("menu móvel fecha com Esc e devolve o foco ao botão", async () => {
    const user = userEvent.setup();
    renderApp("/");
    const toggle = screen.getByRole("button", { name: "Abrir menu de navegação" });
    await user.click(toggle);
    await screen.findByRole("dialog");
    await user.keyboard("{Escape}");
    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
    expect(toggle).toHaveFocus();
  });
});

describe("seletor de tema", () => {
  it("oferece claro, escuro e sistema como grupo de opções", async () => {
    const user = userEvent.setup();
    renderApp("/");
    const group = screen.getByRole("radiogroup", { name: "Tema" });
    const system = within(group).getByRole("radio", { name: "Sistema" });
    expect(system).toBeChecked();
    await user.click(within(group).getByRole("radio", { name: "Escuro" }));
    expect(document.documentElement.dataset["theme"]).toBe("dark");
    expect(window.localStorage.getItem(THEME_STORAGE_KEY)).toBe("dark");
    await user.keyboard("{ArrowRight}");
    expect(within(group).getByRole("radio", { name: "Sistema" })).toBeChecked();
    await user.click(within(group).getByRole("radio", { name: "Claro" }));
    expect(document.documentElement.dataset["theme"]).toBe("light");
  });
});
