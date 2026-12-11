import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach, beforeEach, vi } from "vitest";

/**
 * Barreiras da suíte frontend (equivalentes às da suíte Python):
 * - nenhuma requisição de rede: `fetch` falha a menos que o teste instale um duplo explícito;
 * - preferências do sistema simuladas (`matchMedia`), nunca lidas do ambiente real;
 * - DOM, armazenamento local e atributos de tema limpos entre testes.
 */

type MediaListener = (event: MediaQueryListEvent) => void;

const media = { dark: false, listeners: new Set<MediaListener>() };

/** Simula a preferência de esquema de cores do sistema operacional e notifica os ouvintes. */
export function setSystemDark(dark: boolean): void {
  media.dark = dark;
  for (const listener of media.listeners) {
    listener({ matches: dark, media: "(prefers-color-scheme: dark)" } as MediaQueryListEvent);
  }
}

function installMatchMedia(): void {
  window.matchMedia = (query: string): MediaQueryList => {
    const isDarkQuery = query.includes("prefers-color-scheme: dark");
    return {
      get matches() {
        return isDarkQuery ? media.dark : false;
      },
      media: query,
      onchange: null,
      addEventListener: (_type: string, listener: MediaListener) => {
        if (isDarkQuery) media.listeners.add(listener);
      },
      removeEventListener: (_type: string, listener: MediaListener) => {
        media.listeners.delete(listener);
      },
      addListener: () => undefined,
      removeListener: () => undefined,
      dispatchEvent: () => false,
    } as unknown as MediaQueryList;
  };
}

class ResizeObserverStub {
  observe(): void {}
  unobserve(): void {}
  disconnect(): void {}
}

// Arquivos de contrato rodam em ambiente `node` (sem DOM); as partes abaixo valem só para jsdom.
const hasDom = typeof window !== "undefined";

if (hasDom) {
  // Primitivas Radix usam APIs de ponteiro e rolagem ausentes no jsdom.
  Object.assign(Element.prototype, {
    hasPointerCapture: () => false,
    setPointerCapture: () => undefined,
    releasePointerCapture: () => undefined,
    scrollIntoView: () => undefined,
  });
  globalThis.ResizeObserver = ResizeObserverStub as unknown as typeof ResizeObserver;
}

beforeEach(() => {
  if (hasDom) {
    media.dark = false;
    media.listeners.clear();
    installMatchMedia();
    window.localStorage.clear();
    document.documentElement.removeAttribute("data-theme");
    // Espelha `<html lang="pt-BR">` de index.html (conferido em tests/contracts/contracts.test.ts).
    document.documentElement.lang = "pt-BR";
    document.title = "";
  }
  vi.stubGlobal(
    "fetch",
    vi.fn(() => Promise.reject(new Error("Rede bloqueada na suíte de testes frontend."))),
  );
});

afterEach(() => {
  if (hasDom) cleanup();
});
