import axe from "axe-core";
import { expect } from "vitest";

/**
 * Executa o axe-core no jsdom e falha diante de QUALQUER violação (não só críticas/sérias).
 * `color-contrast` é desativada porque o jsdom não calcula estilos nem layout: o contraste é verificado
 * pelos testes de tokens (`tests/unit/contrast.test.ts`) e por inspeção manual em navegador.
 * Fragmentos de componentes dispensam regras de página (`region`, landmarks, `h1`).
 */
export async function expectNoAxeViolations(
  context: Element | Document = document,
  { page = false }: { page?: boolean } = {},
): Promise<void> {
  const rules: Record<string, { enabled: boolean }> = { "color-contrast": { enabled: false } };
  if (!page) {
    for (const rule of ["region", "landmark-one-main", "page-has-heading-one", "bypass"]) {
      rules[rule] = { enabled: false };
    }
  }
  const results = await axe.run(context, { rules, resultTypes: ["violations"] });
  const summary = results.violations.map(
    (violation) => `${violation.id} (${violation.impact ?? "n/a"}): ${violation.nodes.map((node) => node.target.join(" ")).join(", ")}`,
  );
  expect(summary).toEqual([]);
}
