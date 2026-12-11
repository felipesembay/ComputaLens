import { readFileSync } from "node:fs";
import { join } from "node:path";

import { describe, expect, it } from "vitest";

/**
 * Verificação automatizada do contraste dos tokens de cor (WCAG 2.1: 4,5:1 para texto normal, 3:1 para
 * componentes de interface e indicadores de foco). Lê os valores diretamente de `globals.css`.
 * Não substitui a inspeção visual em navegador real (registrada separadamente no relatório).
 */
const css = readFileSync(join(import.meta.dirname, "..", "..", "src", "styles", "globals.css"), "utf8");

function tokens(selector: string): Record<string, string> {
  const start = css.indexOf(`${selector} {`);
  if (start < 0) throw new Error(`Bloco ${selector} não encontrado`);
  const body = css.slice(start, css.indexOf("}", start));
  return Object.fromEntries([...body.matchAll(/--([a-z0-9-]+):\s*(#[0-9a-fA-F]{6})\s*;/g)].map((m) => [m[1]!, m[2]!]));
}

function luminance(hex: string): number {
  const channels = [1, 3, 5].map((index) => parseInt(hex.slice(index, index + 2), 16) / 255);
  const [r, g, b] = channels.map((c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4)) as [number, number, number];
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function contrast(a: string, b: string): number {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x) as [number, number];
  return (hi + 0.05) / (lo + 0.05);
}

const THEMES = {
  light: tokens(":root"),
  dark: tokens('[data-theme="dark"]'),
};

const TEXT_PAIRS: Array<[string, string]> = [
  ["text", "bg"],
  ["text", "surface"],
  ["text", "surface-muted"],
  ["text-muted", "bg"],
  ["text-muted", "surface"],
  ["text-muted", "surface-muted"],
  ["link", "bg"],
  ["link", "surface"],
  ["primary-foreground", "primary-solid"],
  ["danger-foreground", "danger-solid"],
  ["sidebar-text", "sidebar"],
  ["sidebar-text-active", "sidebar-active"],
  ["success-text", "success-subtle"],
  ["warning-text", "warning-subtle"],
  ["danger-text", "danger-subtle"],
  ["info-text", "info-subtle"],
  ["neutral-text", "neutral-subtle"],
  ["success-text", "surface"],
  ["warning-text", "surface"],
  ["danger-text", "surface"],
  ["info-text", "surface"],
];

const UI_PAIRS: Array<[string, string]> = [
  ["focus-ring", "bg"],
  ["focus-ring", "surface"],
  ["focus-ring", "sidebar"],
  ["input-border", "surface"],
  ["input-border", "bg"],
  ["sidebar-indicator", "sidebar-active"],
];

describe.each(Object.entries(THEMES))("tema %s", (_name, palette) => {
  it.each(TEXT_PAIRS)("texto %s sobre %s ≥ 4,5:1", (fg, bg) => {
    expect(palette[fg], fg).toBeDefined();
    expect(palette[bg], bg).toBeDefined();
    expect(contrast(palette[fg]!, palette[bg]!)).toBeGreaterThanOrEqual(4.5);
  });

  it.each(UI_PAIRS)("componente %s sobre %s ≥ 3:1", (fg, bg) => {
    expect(contrast(palette[fg]!, palette[bg]!)).toBeGreaterThanOrEqual(3);
  });
});

describe("paleta escura de referência da autorização", () => {
  it("mantém background, surface e cores semânticas de referência", () => {
    const dark = THEMES.dark;
    expect(dark["bg"]).toBe("#0b1120");
    expect(dark["surface"]).toBe("#111827");
    expect(dark["primary"]).toBe("#6366f1");
    expect(dark["success"]).toBe("#22c55e");
    expect(dark["warning"]).toBe("#f59e0b");
    expect(dark["danger"]).toBe("#ef4444");
  });
});

describe("movimento reduzido e foco", () => {
  it("globals.css respeita prefers-reduced-motion", () => {
    expect(css).toMatch(/@media \(prefers-reduced-motion: reduce\)/);
  });

  it("usa fontes do sistema, sem @font-face remota", () => {
    expect(css).toMatch(/system-ui/);
    expect(css).not.toMatch(/@font-face/);
  });

  it("números tabulares disponíveis", () => {
    expect(css).toMatch(/tabular-nums/);
  });
});
