import { act, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, it } from "vitest";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { NullableValue } from "@/components/domain/NullableValue";
import { PageHeader } from "@/components/layout/PageHeader";
import { StatusBadge } from "@/components/domain/StatusBadge";

import { expectNoAxeViolations } from "../a11y";
import { SYNTHETIC_SESSION_ID } from "../fixtures/api";
import { renderApp } from "../render";
import { setSystemDark } from "../setup";

const PATHS = [
  "/",
  "/files",
  `/sessions/${SYNTHETIC_SESSION_ID}`,
  "/integrity",
  `/integrity/${SYNTHETIC_SESSION_ID}`,
  "/resources",
  `/resources/${SYNTHETIC_SESSION_ID}`,
  "/playback",
  `/playback/${SYNTHETIC_SESSION_ID}`,
  "/about",
  "/rota-sintetica-inexistente",
];

describe("axe-core (jsdom) — páginas completas sem violações", () => {
  it.each(PATHS)("%s em tema claro", async (path) => {
    renderApp(path);
    await expectNoAxeViolations(document, { page: true });
  });

  it.each(PATHS)("%s em tema escuro", async (path) => {
    setSystemDark(true);
    renderApp(path);
    await expectNoAxeViolations(document, { page: true });
  });

  it("menu móvel aberto", async () => {
    const user = userEvent.setup();
    renderApp("/");
    await user.click(screen.getByRole("button", { name: "Abrir menu de navegação" }));
    await screen.findByRole("dialog");
    await act(async () => expectNoAxeViolations(document, { page: true }));
  });
});

describe("axe-core (jsdom) — componentes", () => {
  it("vitrine sintética de primitivos e componentes de domínio", async () => {
    const { container } = render(
      <div>
        <PageHeader title="Título" description="Descrição" actions={<Button>Atualizar</Button>} />
        <Card>
          <CardHeader>
            <CardTitle>Cartão</CardTitle>
          </CardHeader>
          <CardContent>
            <label htmlFor="campo">Campo</label>
            <Input id="campo" />
            <Badge tone="warning">Aviso</Badge>
            <StatusBadge kind="verdict" value="inconclusive" />
            <NullableValue value={null} reason="sem amostras" />
            <NullableValue value={0} unit="quadros" />
          </CardContent>
        </Card>
      </div>,
    );
    await expectNoAxeViolations(container);
  });
});
