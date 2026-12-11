import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { Brand } from "@/components/layout/Brand";
import { APP_NAME, APP_TAGLINE } from "@/lib/navigation";

import { renderApp, renderWithProviders } from "../render";

async function openMenu() {
  const user = userEvent.setup();
  renderApp("/");
  const toggle = screen.getByRole("button", { name: "Abrir menu de navegação" });
  await user.click(toggle);
  await screen.findByRole("dialog", { name: "Menu de navegação" });
  return { user, toggle };
}

describe("CP5-F01: menu móvel compatível com style-src 'self'", () => {
  it("abrir o diálogo não insere elementos <style> no documento", async () => {
    const before = document.querySelectorAll("style").length;
    await openMenu();
    expect(document.querySelectorAll("style")).toHaveLength(before);
  });

  it("o fundo é decorativo, e um clique nele fecha o diálogo e devolve o foco", async () => {
    const { user, toggle } = await openMenu();
    const overlay = document.querySelector("[data-dialog-overlay]");
    expect(overlay).toHaveAttribute("aria-hidden", "true");
    await user.click(overlay!);
    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
    expect(document.querySelector("[data-dialog-overlay]")).toBeNull();
    expect(toggle).toHaveFocus();
  });
});

describe("CP5-F02: nome acessível da identidade visual", () => {
  it("com texto visível, o nome vem do conteúdo, sem aria-label que o substitua", () => {
    renderWithProviders(<Brand />);
    const link = screen.getByRole("link");
    expect(link).not.toHaveAttribute("aria-label");
    expect(link).toHaveAccessibleName(new RegExp(`^${APP_NAME}\\s*${APP_TAGLINE}\\s*: ir para a visão geral$`));
  });

  it("na forma compacta, sem texto visível, o nome completo é preservado", () => {
    renderWithProviders(<Brand compact />);
    expect(screen.getByRole("link")).toHaveAccessibleName(`${APP_NAME} — ${APP_TAGLINE}: ir para a visão geral`);
  });
});
