import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useState } from "react";
import { describe, expect, it, vi } from "vitest";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog, DialogContent, DialogDescription, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import { Table, TableBody, TableCaption, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip";

import { expectNoAxeViolations } from "../a11y";

describe("Button", () => {
  it("é um botão real com type=button por padrão", () => {
    render(<Button>Atualizar</Button>);
    expect(screen.getByRole("button", { name: "Atualizar" })).toHaveAttribute("type", "button");
  });

  it("aceita variantes, tamanhos e desabilitação", async () => {
    const onClick = vi.fn();
    render(
      <>
        <Button variant="outline" size="sm" onClick={onClick}>
          Secundário
        </Button>
        <Button variant="destructive" disabled onClick={onClick}>
          Indisponível
        </Button>
      </>,
    );
    await userEvent.click(screen.getByRole("button", { name: "Secundário" }));
    await userEvent.click(screen.getByRole("button", { name: "Indisponível" }));
    expect(onClick).toHaveBeenCalledTimes(1);
    expect(screen.getByRole("button", { name: "Secundário" }).className).toContain("focus-visible:");
  });

  it("botão só com ícone exige nome acessível", () => {
    render(<Button size="icon" aria-label="Abrir menu de navegação" />);
    expect(screen.getByRole("button", { name: "Abrir menu de navegação" })).toBeInTheDocument();
  });
});

describe("Card, Badge, Skeleton e Input", () => {
  it("Card tem título como cabeçalho", () => {
    render(
      <Card>
        <CardHeader>
          <CardTitle>Resumo</CardTitle>
          <CardDescription>Descrição</CardDescription>
        </CardHeader>
        <CardContent>Conteúdo</CardContent>
      </Card>,
    );
    expect(screen.getByRole("heading", { level: 2, name: "Resumo" })).toBeInTheDocument();
    expect(screen.getByText("Conteúdo")).toBeInTheDocument();
  });

  it("CardTitle aceita outro nível de cabeçalho", () => {
    render(<CardTitle as="h3">Seção</CardTitle>);
    expect(screen.getByRole("heading", { level: 3, name: "Seção" })).toBeInTheDocument();
  });

  it("Badge expõe texto, não apenas cor", () => {
    render(<Badge tone="danger">Falhou</Badge>);
    expect(screen.getByText("Falhou")).toBeInTheDocument();
  });

  it("Skeleton é decorativo", () => {
    const { container } = render(<Skeleton className="h-4" />);
    expect(container.firstElementChild).toHaveAttribute("aria-hidden", "true");
  });

  it("Input associado a rótulo e estado inválido", async () => {
    render(
      <>
        <label htmlFor="busca">Buscar</label>
        <Input id="busca" invalid aria-describedby="busca-ajuda" />
        <p id="busca-ajuda">Use somente 0-9, a-f e hífen.</p>
      </>,
    );
    const input = screen.getByRole("textbox", { name: "Buscar" });
    expect(input).toHaveAttribute("aria-invalid", "true");
    expect(input).toHaveAccessibleDescription("Use somente 0-9, a-f e hífen.");
    await userEvent.type(input, "abc");
    expect(input).toHaveValue("abc");
  });
});

describe("Table", () => {
  it("usa semântica de tabela com cabeçalhos de coluna e legenda", async () => {
    const { container } = render(
      <Table aria-label="Tabela sintética">
        <TableCaption>Legenda sintética</TableCaption>
        <TableHeader>
          <TableRow>
            <TableHead>Campo</TableHead>
            <TableHead>Valor</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          <TableRow>
            <TableCell>a</TableCell>
            <TableCell>0</TableCell>
          </TableRow>
        </TableBody>
      </Table>,
    );
    expect(screen.getByRole("table", { name: "Legenda sintética" })).toBeInTheDocument();
    for (const header of screen.getAllByRole("columnheader")) {
      expect(header).toHaveAttribute("scope", "col");
    }
    expect(screen.getByRole("region", { name: "Tabela sintética" })).toHaveAttribute("tabindex", "0");
    await expectNoAxeViolations(container);
  });
});

describe("Dialog", () => {
  it("abre, prende o foco, fecha com Esc e devolve o foco", async () => {
    const user = userEvent.setup();
    render(
      <Dialog>
        <DialogTrigger asChild>
          <Button>Abrir</Button>
        </DialogTrigger>
        <DialogContent>
          <DialogTitle>Título</DialogTitle>
          <DialogDescription>Descrição</DialogDescription>
          <Button>Ação</Button>
        </DialogContent>
      </Dialog>,
    );
    const trigger = screen.getByRole("button", { name: "Abrir" });
    await user.click(trigger);
    const dialog = screen.getByRole("dialog", { name: "Título" });
    expect(dialog).toHaveAccessibleDescription("Descrição");
    expect(dialog).toContainElement(document.activeElement as HTMLElement);
    expect(screen.getByRole("button", { name: "Fechar" })).toBeInTheDocument();
    await user.keyboard("{Escape}");
    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
    expect(trigger).toHaveFocus();
  });
});

describe("Tooltip", () => {
  it("aparece ao receber foco pelo teclado", async () => {
    const user = userEvent.setup();
    render(
      <TooltipProvider delayDuration={0}>
        <Tooltip>
          <TooltipTrigger asChild>
            <Button>Ajuda</Button>
          </TooltipTrigger>
          <TooltipContent>Texto auxiliar</TooltipContent>
        </Tooltip>
      </TooltipProvider>,
    );
    await user.tab();
    expect(screen.getByRole("button", { name: "Ajuda" })).toHaveFocus();
    expect(await screen.findByRole("tooltip")).toHaveTextContent("Texto auxiliar");
  });
});

describe("Select", () => {
  function Example() {
    const [value, setValue] = useState("50");
    return (
      <>
        <span id="limite">Itens por página</span>
        <Select value={value} onValueChange={setValue}>
          <SelectTrigger aria-labelledby="limite">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {["25", "50", "100"].map((option) => (
              <SelectItem key={option} value={option}>
                {option}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
        <output>{value}</output>
      </>
    );
  }

  it("abre pelo teclado e seleciona uma opção", async () => {
    const user = userEvent.setup();
    render(<Example />);
    const trigger = screen.getByRole("combobox", { name: "Itens por página" });
    trigger.focus();
    await user.keyboard("{Enter}");
    const option = await screen.findByRole("option", { name: "100" });
    await user.click(option);
    expect(screen.getByRole("status")).toHaveTextContent("100");
    expect(trigger).toHaveTextContent("100");
  });
});
