import { screen } from "@testing-library/react";
import { describe, it } from "vitest";

import { about, health } from "../fixtures/api";
import {
  SESSION_ACTIVE,
  SESSION_BROKEN,
  SESSION_COMPLETE,
  SESSION_FALLBACK,
  catalogPage,
  overviewComplete,
  sessionRoutes,
} from "../fixtures/pages";
import { mockApi } from "../fixtures/server";
import { expectNoAxeViolations } from "../a11y";
import { renderApp } from "../render";
import { setSystemDark } from "../setup";

const routes = {
  ...sessionRoutes(),
  "/api/v1/overview": overviewComplete,
  "/api/v1/health": health,
  "/api/v1/about": about,
};

/** Página com dados sintéticos, aguardando um elemento que só existe após a resposta. */
const CASES: Array<[string, () => Promise<unknown>]> = [
  ["/", () => screen.findByRole("table", { name: /Estados das sessões/ })],
  ["/files", () => screen.findByRole("table", { name: /Sessões do catálogo/ })],
  ["/files?state=failed&search=zz", () => screen.findByRole("table", { name: /Sessões do catálogo/ })],
  [`/sessions/${SESSION_COMPLETE}`, () => screen.findByRole("region", { name: "Relatório consolidado" })],
  [`/sessions/${SESSION_FALLBACK}`, () => screen.findByRole("region", { name: "Relatório consolidado indisponível" })],
  [`/sessions/${SESSION_BROKEN}`, () => screen.findByRole("region", { name: "Manifesto inválido ou ilegível" })],
  ["/integrity", () => screen.findByLabelText("Sessão")],
  [`/integrity/${SESSION_COMPLETE}`, () => screen.findByRole("region", { name: "Vereditos técnicos" })],
  [`/resources/${SESSION_COMPLETE}`, () => screen.findByRole("region", { name: "Armazenamento" })],
  [`/resources/${SESSION_FALLBACK}`, () => screen.findByRole("region", { name: "Relatório consolidado indisponível" })],
  [`/playback/${SESSION_COMPLETE}`, () => screen.findByLabelText(/Vídeo da sessão/, { selector: "video" })],
  [`/playback/${SESSION_ACTIVE}`, () => screen.findByRole("region", { name: "Reprodução indisponível" })],
  ["/about", () => screen.findByRole("region", { name: "Limites" })],
];

describe("axe-core (jsdom) — páginas administrativas com dados sintéticos", () => {
  it.each(CASES)("%s em tema claro", async (path, ready) => {
    mockApi(routes);
    renderApp(path);
    await ready();
    await expectNoAxeViolations(document, { page: true });
  });

  it.each(CASES)("%s em tema escuro", async (path, ready) => {
    setSystemDark(true);
    mockApi(routes);
    renderApp(path);
    await ready();
    await expectNoAxeViolations(document, { page: true });
  });

  it("catálogo vazio", async () => {
    mockApi({ "/api/v1/sessions": catalogPage({ items: [], total: 0 }) });
    renderApp("/files");
    await screen.findByRole("heading", { name: "Nenhuma sessão no catálogo" });
    await expectNoAxeViolations(document, { page: true });
  });

  it("erro tipado", async () => {
    mockApi({});
    renderApp(`/sessions/${SESSION_COMPLETE}`);
    await screen.findByRole("alert");
    await expectNoAxeViolations(document, { page: true });
  });
});
