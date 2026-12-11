#!/usr/bin/env node
/**
 * Inspeção ESTÁTICA do build em frontend/dist (A05, primeira parte). Não executa o bundle, não abre navegador e
 * não comprova ausência de conexões em tempo de execução (verificação em navegador real: CP-5).
 *
 * Uso: node scripts/inspect-dist.mjs [diretório]   (padrão: dist, relativo a frontend/)
 *
 * Verifica:
 *  1. Estrutura compatível com o CP-2: na raiz só `index.html` e `assets/`; em `assets/` somente extensões de
 *     ASSET_TYPES, segmentos aceitos por ASSET_SEGMENT, profundidade ≤ MAX_ASSET_DEPTH e tamanho ≤ 16 MiB;
 *     nenhum link simbólico, arquivo oculto ou mapa de código-fonte.
 *  2. index.html sem script inline, sem estilo inline, sem manipuladores `on*`, com toda referência `src`/`href`
 *     apontando para `/assets/…`.
 *  3. CSS sem `@import` nem `url()` externos.
 *  4. Toda ocorrência textual de `http(s)://` ou `//host` é listada e classificada; qualquer ocorrência fora das
 *     categorias conhecidas (identificadores de namespace XML, links de documentação em mensagens de erro de
 *     bibliotecas, comentário de licença) reprova a inspeção.
 *  Retorno 0 somente se nenhuma reprovação for encontrada; as ocorrências classificadas são sempre relatadas.
 */
import { lstatSync, readdirSync, readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { extname, join, relative, resolve, sep } from "node:path";

const FRONTEND = join(import.meta.dirname, "..");
const BACKEND = readFileSync(join(FRONTEND, "..", "src", "neuropilot_local", "dashboard_api.py"), "utf8");

const ASSET_EXTENSIONS = [.../^ASSET_TYPES = \{([\s\S]*?)\}\n/m.exec(BACKEND)[1].matchAll(/"(\.[a-z0-9]+)":/g)].map((m) => m[1]);
const ASSET_SEGMENT = new RegExp(`^${/^ASSET_SEGMENT = re\.compile\(r"([^"]+)"\)/m.exec(BACKEND)[1]}$`);
const MAX_ASSET_DEPTH = Number(/^MAX_ASSET_DEPTH = (\d+)/m.exec(BACKEND)[1]);
const MAX_STATIC_BYTES = 16 * 1024 ** 2;

// A classificação exige URL literal, tipo de arquivo e contexto da ocorrência.
const NAMESPACES = new Set([
  "http://www.w3.org/2000/svg",
  "http://www.w3.org/1998/Math/MathML",
  "http://www.w3.org/1999/xlink",
  "http://www.w3.org/XML/1998/namespace",
]);
const URL_TEXT = /(?:\b(?:https?|wss?):\/\/[^\s"'`)\\<>]+|\/\/(?:[A-Za-z0-9-]+\.)+(?:[A-Za-z]{2,}|\d+)(?::\d+)?[^\s"'`)\\<>]*)/gi;

function classify(file, url, before, after) {
  if (file === "assets/favicon.svg" && url === "http://www.w3.org/2000/svg" &&
      before.endsWith('<svg xmlns="') && after.startsWith('"')) {
    return "namespace XML no favicon";
  }
  if (file.endsWith(".css") && url === "https://tailwindcss.com" &&
      /\/\*! tailwindcss v[\d.]+ \| MIT License \| $/.test(before) && after.startsWith(" */")) {
    return "comentário de licença (Tailwind CSS)";
  }
  if (!file.endsWith(".js")) return null;
  if (NAMESPACES.has(url) && after.startsWith("`") &&
      (/(?:\.(?:createElementNS|setAttributeNS)\(|case|\.namespaceURI(?:===|!==)|\{xmlns:)`$/.test(before) ||
       /case`(?:xlink[A-Z]\w+|xml[A-Z]\w+)`:\w+\(\w+,`$/.test(before))) {
    return "namespace XML (React/Lucide)";
  }
  if (url === "https://react.dev/errors/" && /var \w+=`$/.test(before) &&
      /^`\+\w+;if\(1<arguments\.length\)/.test(after)) {
    return "link de documentação em mensagem de erro (React)";
  }
  if (url === "https://reactrouter.com/en/main/routers/picking-a-router." &&
      before.endsWith(" must be used within a data router.  See ") && after.startsWith("`}")) {
    return "link de documentação em mensagem de erro (React Router)";
  }
  if (url === "https://github.com/ungap/url-search-params." &&
      before.endsWith("Explorer 11, we recommend you load a polyfill such as ") && after.startsWith('");')) {
    return "link de documentação em mensagem de erro (React Router)";
  }
  if (url === "http://localhost" &&
      ((/let \w+=`$/.test(before) && /^`;\w+&&\(\w+=\w+\.location\.origin/.test(after)) ||
       (/var \w+=new URL\(`$/.test(before) && after.startsWith("`);function ")))) {
    return "base local para resolução de URLs (React Router)";
  }
  return null;
}

export function inspectDist(DIST) {
  const failures = [];
  const occurrences = new Map();
  const files = [];

  function walk(directory) {
    for (const name of readdirSync(directory)) {
      const path = join(directory, name);
      const stat = lstatSync(path);
      const rel = relative(DIST, path).split(sep).join("/");
      if (stat.isSymbolicLink()) failures.push(`link simbólico: ${rel}`);
      else if (stat.isDirectory()) walk(path);
      else if (stat.isFile()) files.push({ rel, path, size: stat.size });
      else failures.push(`tipo de arquivo não regular: ${rel}`);
    }
  }

  walk(DIST);

  for (const { rel, size } of files) {
    if (size > MAX_STATIC_BYTES) failures.push(`excede 16 MiB: ${rel}`);
    if (rel === "index.html") continue;
    const parts = rel.split("/");
    if (parts[0] !== "assets") {
      failures.push(`fora de assets/ (não seria servido pelo CP-2): ${rel}`);
      continue;
    }
    const inner = parts.slice(1);
    if (!ASSET_EXTENSIONS.includes(extname(rel))) failures.push(`extensão não servida: ${rel}`);
    if (inner.length > MAX_ASSET_DEPTH) failures.push(`profundidade acima de ${MAX_ASSET_DEPTH}: ${rel}`);
    if (!inner.every((segment) => ASSET_SEGMENT.test(segment))) failures.push(`segmento recusado por ASSET_SEGMENT: ${rel}`);
  }
  if (!files.some((file) => file.rel === "index.html")) failures.push("index.html ausente");

  const html = readFileSync(join(DIST, "index.html"), "utf8");
  for (const [, attributes, body] of html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)) {
    if (!/\bsrc="\/assets\/[^"]+"/.test(attributes) || body.trim() !== "") failures.push("index.html: script inline ou fora de /assets/");
  }
  if (/<style\b|\sstyle\s*=|\son[a-z]+\s*=/i.test(html)) failures.push("index.html: estilo inline ou manipulador de evento");
  for (const [, attribute, value] of html.matchAll(/\b(src|href)="([^"]*)"/gi)) {
    if (!value.startsWith("/assets/")) failures.push(`index.html: ${attribute} fora de /assets/: ${value}`);
  }

  for (const { rel, path } of files) {
    const text = readFileSync(path, "utf8");
    if (rel.endsWith(".css")) {
      if (/@import/i.test(text)) failures.push(`${rel}: @import no CSS gerado`);
      for (const [, target] of text.matchAll(/url\(\s*["']?([^"')]+)/gi)) {
        if (!target.startsWith("/assets/") && !target.startsWith("data:") && !target.startsWith("#")) {
          failures.push(`${rel}: url() fora de /assets/: ${target}`);
        }
      }
    }
    if (rel.endsWith(".js") && /sourceMappingURL/.test(text)) failures.push(`${rel}: referência a mapa de código-fonte`);
    for (const { 0: match, index } of text.matchAll(URL_TEXT)) {
      const category = classify(rel, match, text.slice(Math.max(0, index - 120), index),
        text.slice(index + match.length, index + match.length + 120));
      const key = JSON.stringify([rel, match, category]);
      const entry = occurrences.get(key) ?? { file: rel, text: match, category, count: 0 };
      entry.count += 1;
      occurrences.set(key, entry);
      if (!category && entry.count === 1) failures.push(`${rel}: URL externa não classificada: ${match}`);
    }
  }

  return {
    directory: relative(FRONTEND, DIST) || ".",
    files: files.map(({ rel, size }) => ({ path: rel, bytes: size })).sort((a, b) => a.path.localeCompare(b.path)),
    asset_extensions_allowed_by_backend: ASSET_EXTENSIONS,
    textual_url_occurrences: [...occurrences.values()],
    failures,
    verdict: failures.length === 0 ? "PASSED" : "FAILED",
    scope: "inspeção estática; não comprova ausência de requisições em tempo de execução",
  };
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  const report = inspectDist(resolve(FRONTEND, process.argv[2] ?? "dist"));
  console.log(JSON.stringify(report, null, 2));
  process.exitCode = report.verdict === "PASSED" ? 0 : 1;
}
