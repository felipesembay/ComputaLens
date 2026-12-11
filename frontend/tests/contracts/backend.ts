import { readFileSync } from "node:fs";
import { join } from "node:path";

/**
 * Leitura somente de texto do código-fonte do backend versionado (nenhum dado de sessão), para conferir que a
 * fundação frontend espelha os contratos do I5a e da integração estática do CP-2 sem duplicá-los às cegas.
 */
// `import.meta.dirname`: o `URL` global do jsdom não resolve caminhos `file:`.
const SOURCE_DIR = join(import.meta.dirname, "..", "..", "..", "src", "neuropilot_local");

function source(name: string): string {
  return readFileSync(join(SOURCE_DIR, name), "utf8");
}

function block(text: string, pattern: RegExp): string {
  const match = pattern.exec(text);
  if (!match?.[1]) throw new Error(`Trecho não encontrado: ${pattern}`);
  return match[1];
}

function quoted(text: string): string[] {
  return [...text.matchAll(/"([^"]*)"/g)].map((match) => match[1]!);
}

export function readBackendInterfaceRoutes(): string[] {
  return quoted(block(source("dashboard_api.py"), /^INTERFACE_ROUTES = \(([\s\S]*?)\)\n/m));
}

export function readBackendAssetExtensions(): string[] {
  return [...block(source("dashboard_api.py"), /^ASSET_TYPES = \{([\s\S]*?)\}\n/m).matchAll(/"(\.[a-z0-9]+)":/g)].map(
    (match) => match[1]!,
  );
}

export function readBackendInterfacePolicy(): string {
  return quoted(block(source("dashboard_api.py"), /^INTERFACE_SECURITY_POLICY = \(([\s\S]*?)\)\n/m)).join("");
}

export function readBackendLiteral(name: string): string[] {
  return quoted(block(source("dashboard_schemas.py"), new RegExp(`^${name} = Literal\\[([\\s\\S]*?)\\]\\n`, "m")));
}

export function readBackendSessionStates(): string[] {
  return quoted(block(source("dashboard_service.py"), /^SESSION_STATES = \(([\s\S]*?)\)\n/m));
}
