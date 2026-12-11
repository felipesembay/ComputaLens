import { test as base, expect } from "@playwright/test";
import type { Page } from "@playwright/test";
import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdtemp, readdir, readFile, rm } from "node:fs/promises";
import { request } from "node:http";
import { tmpdir } from "node:os";
import { join, relative } from "node:path";
import { fileURLToPath } from "node:url";

const frontend = fileURLToPath(new URL("../../", import.meta.url));
const repository = fileURLToPath(new URL("../../../", import.meta.url));
const sid = "00000000-0000-4000-8000-000000000001";
const axeScript = fileURLToPath(import.meta.resolve("axe-core/axe.min.js"));

async function snapshot(root: string) {
  const entries = await readdir(root, { recursive: true, withFileTypes: true });
  const rows = await Promise.all(entries.map(async (entry) => {
    const path = join(entry.parentPath, entry.name);
    if (entry.isDirectory()) return [relative(root, path), "directory"];
    if (!entry.isFile()) throw new Error(`Entrada inesperada na fixture: ${entry.name}`);
    return [relative(root, path), createHash("sha256").update(await readFile(path)).digest("hex")];
  }));
  return rows.sort(([left], [right]) => left!.localeCompare(right!));
}

const test = base.extend<{ observed: Page }, { dashboard: string }>({
  dashboard: [async ({}, use) => {
    const scratch = await mkdtemp(join(tmpdir(), "neuropilot-cp5-sessions-"));
    const root = join(scratch, "sessions");
    const process = spawn(join(repository, "neuropilot/bin/python"), [
      join(frontend, "tests/e2e/dashboard_fixture.py"), root, join(frontend, "dist"),
    ], { env: { PYTHONPATH: join(repository, "src"), PATH: "/usr/bin:/bin", PYTHONDONTWRITEBYTECODE: "1" } });
    let stdout = "";
    let stderr = "";
    process.stderr.setEncoding("utf8").on("data", (data: string) => { stderr += data; });
    const closed = new Promise<void>((resolve) => process.once("close", () => resolve()));
    const ready = new Promise<string>((resolve, reject) => {
      process.once("error", reject);
      process.once("close", (code) => reject(new Error(`Dashboard exited (${code}): ${stderr}`)));
      process.stdout.setEncoding("utf8").on("data", (data: string) => {
        stdout += data;
        const match = /^http:\/\/127\.0\.0\.1:\d+\//.exec(stdout);
        if (match && stdout.includes("\n")) resolve(match[0]);
      });
    });
    let before: string[][] | undefined;
    try {
      const url = await ready;
      before = await snapshot(root);
      await use(url);
    } finally {
      process.kill("SIGTERM");
      const force = setTimeout(() => process.kill("SIGKILL"), 5_000);
      try {
        await closed;
        clearTimeout(force);
        if (before) expect(await snapshot(root), "integridade das fixtures").toEqual(before);
      } finally {
        await rm(scratch, { recursive: true, force: true });
      }
    }
  }, { scope: "worker", timeout: 20_000 }],
  observed: async ({ dashboard, context, page }, use, info) => {
    const origin = new URL(dashboard).origin;
    const events: Array<Record<string, unknown>> = [];
    let external = 0;
    await context.route("**/*", async (route) => {
      const url = route.request().url();
      if (new URL(url).origin === origin) {
        await route.fallback();
        return;
      }
      external++;
      events.push({ event: "external-attempt", url });
      await route.abort("blockedbyclient");
      events.push({ event: "external-blocked", url });
    });
    await context.routeWebSocket("**/*", (socket) => {
      const url = socket.url();
      if (url.startsWith(`ws://${new URL(dashboard).host}/`)) {
        socket.connectToServer();
        return;
      }
      external++;
      events.push({ event: "external-attempt", url });
      socket.close({ code: 1008 });
      events.push({ event: "external-blocked", url });
    });
    context.on("request", (r) => events.push({ event: "request", url: r.url(), method: r.method() }));
    context.on("response", (r) => events.push({ event: "response", url: r.url(), status: r.status() }));
    context.on("requestfinished", (r) => events.push({ event: "finished", url: r.url() }));
    context.on("requestfailed", (r) => events.push({ event: "failed", url: r.url(), error: r.failure()?.errorText }));
    page.on("console", (m) => events.push({ event: "console", level: m.type(), text: m.text() }));
    page.on("pageerror", (e) => events.push({ event: "pageerror", text: e.message }));
    await page.exposeBinding("cp5Violation", (_source, detail: unknown) => events.push({ event: "CSP", detail }));
    await page.addInitScript(() => {
      const log = (window as unknown as { cp5Violation: (data: unknown) => void }).cp5Violation;
      window.addEventListener("securitypolicyviolation", (e) => {
        log({ directive: e.effectiveDirective, blocked: e.blockedURI, disposition: e.disposition });
      });
    });
    try {
      await use(page);
    } finally {
      await info.attach("observacao.json", {
        body: JSON.stringify({ externalAttempts: external, events }, null, 2), contentType: "application/json",
      });
      expect.soft(external, "tentativas externas interceptadas").toBe(0);
      expect.soft(events.filter((e) => e["event"] === "CSP" || e["event"] === "pageerror")).toEqual([]);
      expect.soft(events.filter((e) => e["event"] === "finished" && new URL(String(e["url"])).origin !== origin)).toEqual([]);
    }
  },
});

const routes = [
  ["/", "Visão geral"], ["/files", "Sessões"], [`/sessions/${sid}`, "Sessão"],
  ["/integrity", "Integridade"], [`/integrity/${sid}`, "Integridade"],
  ["/resources", "Recursos"], [`/resources/${sid}`, "Recursos"],
  ["/playback", "Reprodução"], [`/playback/${sid}`, "Reprodução"], ["/about", "Sobre"],
] as const;

for (const [path, heading] of routes) {
  test(`rota direta e atualização ${path}`, async ({ dashboard, observed: page }, info) => {
    for (const navigate of [() => page.goto(new URL(path, dashboard).href), () => page.reload()]) {
      const response = await navigate();
      expect(response?.status()).toBe(200);
      expect(response?.headers()["cache-control"]).toBe("no-store");
      const policy = response?.headers()["content-security-policy"]?.split(";").map((part) => part.trim());
      expect(policy).toEqual(expect.arrayContaining(["script-src 'self'", "style-src 'self'", "connect-src 'self'"]));
      await expect(page.getByRole("heading", { level: 1, name: heading, exact: true })).toBeVisible();
    }
    await expect(page.getByText("Resposta fora do contrato")).toHaveCount(0);
    if (path.startsWith("/playback/")) {
      await expect(page.getByRole("heading", { name: "Reprodução indisponível" })).toBeVisible();
      await expect(page.locator("video")).toHaveCount(0);
      await info.attach("midia-indisponivel.png", { body: await page.screenshot(), contentType: "image/png" });
    }
  });
}

test("catálogo, paginação, filtros e navegação", async ({ dashboard, observed: page }) => {
  await page.goto(new URL("/files?limit=1", dashboard).href);
  await expect(page.getByText("Exibindo 1–1 de 3 entradas")).toBeVisible();
  await page.getByRole("button", { name: "Próxima página" }).click();
  await expect(page.getByText("Exibindo 2–2 de 3 entradas")).toBeVisible();
  await page.getByLabel("Estado", { exact: true }).selectOption("created");
  await expect(page.getByText("Exibindo 1–1 de 2 entradas")).toBeVisible();
  await page.getByRole("link", { name: /Reprodução da sessão/ }).click();
  await expect(page.getByRole("heading", { name: "Reprodução indisponível" })).toBeVisible();
  await expect(page.getByRole("main")).toBeFocused();
});

test("carregamento e cancelamento ao sair do catálogo", async ({ dashboard, observed: page }) => {
  let release!: () => void;
  const delay = new Promise<void>((resolve) => { release = resolve; });
  const catalog = (url: URL) => url.pathname === "/api/v1/sessions";
  await page.route(catalog, async (route) => {
    await delay;
    await route.abort().catch(() => {});
  });
  try {
    await page.goto(new URL("/files", dashboard).href);
    await expect(page.getByRole("status").filter({ hasText: "Carregando sessões" })).toBeAttached();
    const cancelled = page.waitForEvent("requestfailed", (r) => catalog(new URL(r.url())));
    await page.getByRole("navigation", { name: "Navegação principal" }).getByRole("link", { name: "Sobre" }).click();
    expect((await cancelled).failure()?.errorText).toContain("ERR_ABORTED");
  } finally {
    release();
  }
});

for (const [kind, message] of [
  ["invalid", "Resposta fora do contrato"], ["offline", "Servidor local indisponível"],
  ["empty", "Nenhuma sessão no catálogo"], ["http-error", "O servidor local recusou a solicitação"],
] as const) {
  test(`catálogo com resposta ${kind}`, async ({ dashboard, observed: page }, info) => {
    await page.route((url) => url.pathname === "/api/v1/sessions", async (route) => {
      if (kind === "offline") return route.abort("failed");
      if (kind === "invalid") return route.fulfill({ json: {} });
      if (kind === "http-error") return route.fulfill({
        status: 503, json: { error: { code: "artifact_unreadable", message: "Falha sintética" } },
      });
      const upstream = await route.fetch({ maxRedirects: 0 });
      const payload = await upstream.json();
      await route.fulfill({ response: upstream, json: { ...payload, items: [], total: 0, has_more: false } });
    });
    await page.goto(new URL("/files", dashboard).href);
    await expect(page.getByText(message, { exact: true })).toBeVisible();
    await info.attach(`catalogo-${kind}.png`, { body: await page.screenshot(), contentType: "image/png" });
  });
}

test("contratos HTTP em loopback e rota inexistente", async ({ dashboard, observed: page }) => {
  const missing = await page.goto(new URL("/inexistente", dashboard).href);
  expect(missing?.status()).toBe(404);
  expect(missing?.headers()["content-type"]).toContain("application/json");
  for (const [method, headers, status] of [
    ["GET", {}, 200], ["HEAD", {}, 200], ["POST", {}, 405],
    ["GET", { host: "invalid.example" }, 400], ["GET", { origin: "http://invalid.example" }, 403],
    ["GET", { "sec-fetch-site": "cross-site" }, 403],
  ] as const) {
    const result = await new Promise<{ status?: number; cache?: string; body: string }>((resolve, reject) => {
      const outgoing = request(new URL("/api/v1/health", dashboard), { method, headers }, (response) => {
        let body = "";
        response.setEncoding("utf8").on("data", (part: string) => { body += part; });
        response.on("end", () => resolve({ status: response.statusCode, cache: response.headers["cache-control"], body }));
        response.on("error", reject);
      });
      outgoing.on("error", reject);
      outgoing.end();
    });
    expect(result.status).toBe(status);
    expect(result.cache).toBe("no-store");
    if (method === "HEAD") expect(result.body).toBe("");
  }
});

for (const width of [360, 640, 768, 1024, 1280, 1366]) {
  for (const theme of ["Claro", "Escuro"]) {
    test(`UX e axe-core: ${width}px, ${theme}`, async ({ dashboard, observed: page }, info) => {
      await page.setViewportSize({ width, height: 900 });
      await page.emulateMedia({ reducedMotion: "reduce" });
      await page.goto(new URL("/files", dashboard).href);
      await page.keyboard.press("Tab");
      const skip = page.getByRole("link", { name: "Pular para o conteúdo principal" });
      await expect(skip).toBeFocused();
      expect(await skip.evaluate((el) => el.getBoundingClientRect().bottom)).toBeGreaterThan(0);
      await page.getByRole("radio", { name: theme }).press("Space");
      await expect(page.locator("html")).toHaveAttribute("data-theme", theme === "Claro" ? "light" : "dark");
      const table = page.getByRole("region", { name: "Sessões do catálogo (tabela)" });
      await expect(table).toBeVisible();
      const sizes = await table.evaluate((element) => ({
        page: document.documentElement.scrollWidth, viewport: document.documentElement.clientWidth,
        table: element.scrollWidth, scrollport: element.clientWidth,
        foreground: getComputedStyle(document.body).color, background: getComputedStyle(document.body).backgroundColor,
        reduce: matchMedia("(prefers-reduced-motion: reduce)").matches,
      }));
      await info.attach("layout.json", { body: JSON.stringify(sizes), contentType: "application/json" });
      expect.soft(sizes.page).toBe(sizes.viewport);
      expect(sizes.reduce).toBe(true);
      if (width === 360) expect(sizes.table).toBeGreaterThan(sizes.scrollport);
      const motion = await page.getByRole("radio", { name: theme }).locator("..").evaluate((el) =>
        {
          const duration = getComputedStyle(el).transitionDuration;
          return Number.parseFloat(duration) / (duration.endsWith("ms") ? 1000 : 1);
        });
      expect(motion).toBeLessThanOrEqual(0.00001);
      await expect(page.getByRole("main")).toBeVisible();
      await expect(page.getByLabel("Estado", { exact: true })).toBeVisible();
      await info.attach("catalogo.png", { body: await page.screenshot(), contentType: "image/png" });
      if (width < 1024) {
        const trigger = page.getByRole("button", { name: "Abrir menu de navegação" });
        await trigger.press("Enter");
        const dialog = page.getByRole("dialog", { name: "Menu de navegação" });
        await expect(dialog).toBeVisible();
        await page.keyboard.press("Tab");
        expect(await dialog.evaluate((el) => el.contains(document.activeElement))).toBe(true);
        await info.attach("menu.png", { body: await page.screenshot(), contentType: "image/png" });
        await page.keyboard.press("Escape");
        await expect(trigger).toBeFocused();
      }
      // Executa o axe local via DevTools sem alterar a CSP ou injetar uma tag script no documento.
      await page.evaluate(await readFile(axeScript, "utf8"));
      const violations = await page.evaluate(async () => {
        const axe = (window as unknown as { axe: { run: () => Promise<{ violations: unknown[] }> } }).axe;
        return (await axe.run()).violations;
      });
      await info.attach("axe.json", { body: JSON.stringify(violations, null, 2), contentType: "application/json" });
      expect(violations).toEqual([]);
    });
  }
}

test("tema do sistema, Tooltip e persistência", async ({ dashboard, observed: page }) => {
  await page.emulateMedia({ colorScheme: "dark" });
  await page.goto(dashboard);
  await expect(page.getByRole("radio", { name: "Sistema" })).toBeChecked();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.emulateMedia({ colorScheme: "light" });
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  const tooltip = page.getByRole("button", { name: /Ambiente local/ });
  await tooltip.focus();
  await expect(page.getByRole("tooltip")).toBeAttached();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("tooltip")).toHaveCount(0);
  await page.getByRole("radio", { name: "Escuro" }).press("Space");
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
});

test("valores ausentes, manifesto inválido e reflow a 320px CSS", async ({ dashboard, observed: page }, info) => {
  await page.setViewportSize({ width: 320, height: 900 });
  await page.goto(new URL(`/sessions/${sid}`, dashboard).href);
  await expect(page.getByText("—", { exact: true }).first()).toBeVisible();
  const dimensions = await page.evaluate(() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]);
  expect(dimensions).toEqual([320, 320]);
  await info.attach("reflow.png", { body: await page.screenshot(), contentType: "image/png" });
  await page.goto(new URL("/sessions/00000000-0000-4000-8000-000000000003", dashboard).href);
  await expect(page.getByRole("heading", { name: "Manifesto inválido ou ilegível" })).toBeVisible();
});

test("CP-5H: menu móvel bloqueia a rolagem sem estilos injetados e fecha pelo fundo", async ({ dashboard, observed: page }) => {
  await page.setViewportSize({ width: 360, height: 500 });
  await page.goto(new URL("/about", dashboard).href);
  const state = () => page.evaluate(() => ({
    overflow: getComputedStyle(document.documentElement).overflowY,
    styles: document.querySelectorAll("style").length,
  }));
  const closed = await state();
  expect(closed).toEqual({ overflow: "visible", styles: 0 });
  const trigger = page.getByRole("button", { name: "Abrir menu de navegação" });
  await trigger.click();
  const dialog = page.getByRole("dialog", { name: "Menu de navegação" });
  await expect(dialog).toBeVisible();
  expect(await state()).toEqual({ overflow: "hidden", styles: 0 });
  await page.mouse.wheel(0, 600);
  await page.evaluate(() => new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve))));
  expect(await page.evaluate(() => window.scrollY)).toBe(0);
  await page.evaluate(await readFile(axeScript, "utf8"));
  expect(await page.evaluate(async () => {
    const axe = (window as unknown as { axe: { run: () => Promise<{ violations: unknown[] }> } }).axe;
    return (await axe.run()).violations;
  })).toEqual([]);
  // À direita da gaveta (largura de 85vw) só existe o fundo.
  await page.mouse.click(350, 250);
  await expect(dialog).toHaveCount(0);
  await expect(trigger).toBeFocused();
  expect(await state()).toEqual(closed);
});
