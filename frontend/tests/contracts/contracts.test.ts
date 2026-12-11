// @vitest-environment node
// Contratos com o backend e configuração de build: sem DOM (o `URL` do jsdom não resolve caminhos `file:`).
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

import { describe, expect, it } from "vitest";

import { AVAILABILITIES, ERROR_CODES, PAIR_STATUSES, SESSION_STATES, VERDICTS } from "@/api/types";
import { ROUTE_PATTERNS } from "@/lib/navigation";
import viteConfig from "../../vite.config";

import {
  readBackendAssetExtensions,
  readBackendInterfacePolicy,
  readBackendInterfaceRoutes,
  readBackendLiteral,
  readBackendSessionStates,
} from "./backend";

const FRONTEND = join(import.meta.dirname, "..", "..");
const read = (path: string) => readFileSync(join(FRONTEND, path), "utf8");
const EXTERNAL_URL = /(?:https?:)?\/\/(?!www\.w3\.org\/)[a-z0-9.-]+\.[a-z]{2,}/i;

describe("contratos de tipos espelham dashboard_schemas.py", () => {
  it.each([
    ["ErrorCode", ERROR_CODES],
    ["PairStatus", PAIR_STATUSES],
    ["Availability", AVAILABILITIES],
    ["Verdict", VERDICTS],
    ["SessionState", SESSION_STATES],
  ] as const)("%s", (name, values) => {
    expect([...values]).toEqual(readBackendLiteral(name));
  });

  it("estados de sessão iguais aos do serviço", () => {
    expect([...SESSION_STATES]).toEqual(readBackendSessionStates());
  });
});

describe("rotas da SPA iguais à allowlist do backend", () => {
  it("ROUTE_PATTERNS", () => {
    const backend = readBackendInterfaceRoutes().map((route) => route.replace("{session_id}", ":sessionId"));
    expect([...ROUTE_PATTERNS].sort()).toEqual(backend.sort());
  });
});

describe("index.html de origem", () => {
  const html = read("index.html");

  it("declara idioma, viewport e título da identidade visual", () => {
    expect(html).toMatch(/<html lang="pt-BR">/);
    expect(html).toMatch(/<meta name="viewport" content="width=device-width, initial-scale=1" \/>/);
    expect(html).toContain("<title>ComputaLens — Measure what performance costs.</title>");
  });

  it("não tem scripts inline, estilos inline, manipuladores de evento nem URLs externas", () => {
    const scripts = [...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/g)];
    expect(scripts).toHaveLength(1);
    expect(scripts[0]![1]).toMatch(/type="module" src="\/src\/main\.tsx"/);
    expect(scripts[0]![2]!.trim()).toBe("");
    expect(html).not.toMatch(/<style\b|\sstyle=|\son[a-z]+=/i);
    expect(html).not.toMatch(EXTERNAL_URL);
  });

  it("favicon local dentro de /assets/ com extensão servida pelo backend", () => {
    const href = /<link rel="icon" type="image\/svg\+xml" href="([^"]+)" \/>/.exec(html)?.[1];
    expect(href).toBe("/assets/favicon.svg");
    expect(readBackendAssetExtensions()).toContain(".svg");
    expect(existsSync(join(FRONTEND, `public${href}`))).toBe(true);
    expect(read(`public${href}`)).not.toMatch(EXTERNAL_URL);
    expect(read(`public${href}`)).not.toMatch(/<script|on[a-z]+=|href=/i);
  });
});

describe("configuração do Vite compatível com a integração estática", () => {
  const config = viteConfig as Record<string, any>;

  it("base /, saída em dist e artefatos em assets/", () => {
    expect(config["base"]).toBe("/");
    expect(config["build"]).toMatchObject({ outDir: "dist", assetsDir: "assets", emptyOutDir: true, sourcemap: false });
  });

  it("não embute artefatos como data: nem gera polyfill inline", () => {
    expect(config["build"]["assetsInlineLimit"]).toBe(0);
    expect(config["build"]["modulePreload"]).toEqual({ polyfill: false });
  });

  it("servidor de desenvolvimento só em loopback e sem proxy que reescreva cabeçalhos (A02)", () => {
    expect(config["server"]).toEqual({ host: "127.0.0.1", port: 5173, strictPort: true });
    expect(config["server"]["proxy"]).toBeUndefined();
    expect(config["preview"]).toEqual({ host: "127.0.0.1", port: 4173, strictPort: true });
  });

  it("a CSP da interface no backend continua estrita para scripts e estilos", () => {
    const policy = readBackendInterfacePolicy();
    expect(policy).toContain("script-src 'self';");
    expect(policy).toContain("style-src 'self';");
    expect(policy).not.toContain("unsafe-");
  });
});

describe("código-fonte sem rede externa nem HTML bruto", () => {
  const files = (import.meta.glob("../../src/**/*.{ts,tsx,css}", { query: "?raw", import: "default", eager: true }) as Record<string, string>);

  it("existem arquivos de origem", () => {
    expect(Object.keys(files).length).toBeGreaterThan(10);
  });

  it.each(Object.entries(files))("%s", (_path, content) => {
    expect(content).not.toMatch(EXTERNAL_URL);
    expect(content).not.toContain("dangerouslySetInnerHTML");
    expect(content).not.toMatch(/\beval\(|new Function\(/);
    expect(content).not.toMatch(/sessionStorage/);
    expect(content).not.toMatch(/@import\s+url\(|fonts\.googleapis|cdn\./i);
  });
});
