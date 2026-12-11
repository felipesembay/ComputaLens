import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { inspectDist } from "./inspect-dist.mjs";

const cases = [
  ["namespace em API DOM", "fixture.js", 'el.createElementNS(`http://www.w3.org/2000/svg`, name)', true],
  ["diagnóstico React", "fixture.js", 'var t=`https://react.dev/errors/`+e;if(1<arguments.length){}', true],
  ["diagnóstico do roteador", "fixture.js", 'return `x must be used within a data router.  See https://reactrouter.com/en/main/routers/picking-a-router.`}', true],
  ["diagnóstico do polyfill", "fixture.js", 'invariant("Internet Explorer 11, we recommend you load a polyfill such as https://github.com/ungap/url-search-params.");', true],
  ["licença", "fixture.css", "/*! tailwindcss v4.3.5 | MIT License | https://tailwindcss.com */", true],
  ["namespace e transferência no mesmo arquivo", "fixture.js", 'el.createElementNS(`http://www.w3.org/2000/svg`, name);fetch("http://www.w3.org/2000/svg")', false],
  ["caminho não aprovado em domínio conhecido", "fixture.js", 'fetch("https://reactrouter.com/telemetry")', false],
  ["URL do polyfill fora do diagnóstico", "fixture.js", 'fetch("https://github.com/ungap/url-search-params.")', false],
  ["URL de licença como recurso", "fixture.css", "body{background:url(https://tailwindcss.com)}", false],
  ["URL relativa a protocolo", "fixture.js", 'fetch("//example.invalid/resource")', false],
  ["WebSocket", "fixture.js", 'new WebSocket("wss://example.invalid/events")', false],
  ["servidor em outra porta local", "fixture.js", 'fetch("http://localhost:8080")', false],
  ["IP literal", "fixture.js", 'fetch("http://127.0.0.1:8080")', false],
];

for (const [name, file, content, allowed] of cases) {
  test(name, (context) => {
    const root = mkdtempSync(join(tmpdir(), "neuropilot-dist-test-"));
    context.after(() => rmSync(root, { recursive: true, force: true }));
    mkdirSync(join(root, "assets"));
    writeFileSync(join(root, "index.html"), "<!doctype html>");
    writeFileSync(join(root, "assets", file), content);
    const report = inspectDist(root);
    assert.equal(report.verdict, allowed ? "PASSED" : "FAILED");
    assert.ok(report.textual_url_occurrences.some((entry) => Boolean(entry.category) === allowed));
  });
}
