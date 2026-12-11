import { describe, expect, it } from "vitest";

import {
  DEFAULT_LIMIT,
  LIMIT_OPTIONS,
  MAX_LIMIT,
  isPairStatus,
  isSessionId,
  isSessionStateFilter,
  normalizeSearch,
  parseLimit,
  parseOffset,
} from "@/lib/guards";

describe("isSessionId — UUID v4 canônico, como validate_session_id do backend", () => {
  it.each([
    "00000000-0000-4000-8000-000000000001",
    "12345678-9abc-4def-a012-3456789abcde",
    "ffffffff-ffff-4fff-bfff-ffffffffffff",
  ])("aceita %s", (value) => {
    expect(isSessionId(value)).toBe(true);
  });

  it.each([
    "00000000-0000-4000-8000-00000000000",
    "00000000-0000-1000-8000-000000000001",
    "00000000-0000-4000-c000-000000000001",
    "00000000-0000-4000-8000-00000000000G",
    "FFFFFFFF-FFFF-4FFF-BFFF-FFFFFFFFFFFF",
    "{00000000-0000-4000-8000-000000000001}",
    "000000000000400080000000000000001",
    " 00000000-0000-4000-8000-000000000001",
    "../etc",
    "",
  ])("recusa %s", (value) => {
    expect(isSessionId(value)).toBe(false);
  });

  it("recusa valores que não são texto", () => {
    expect(isSessionId(undefined)).toBe(false);
    expect(isSessionId(null)).toBe(false);
    expect(isSessionId(42)).toBe(false);
  });
});

describe("normalizeSearch — prefixo hexadecimal minúsculo com hífen (máx. 36)", () => {
  it("normaliza espaços e maiúsculas", () => {
    expect(normalizeSearch("  ABC-12 ")).toEqual({ value: "abc-12", valid: true });
  });

  it("trata vazio como ausência de filtro válida", () => {
    expect(normalizeSearch("")).toEqual({ value: "", valid: true });
    expect(normalizeSearch("   ")).toEqual({ value: "", valid: true });
  });

  it.each(["xyz", "abc def", "abc/../", "%2e", "a".repeat(37), "ábc"])("marca %s como inválido", (value) => {
    expect(normalizeSearch(value).valid).toBe(false);
  });
});

describe("paginação", () => {
  it("expõe as opções de limite do catálogo e o padrão do backend", () => {
    expect(LIMIT_OPTIONS).toEqual([25, 50, 100, 200]);
    expect(DEFAULT_LIMIT).toBe(50);
    expect(MAX_LIMIT).toBe(200);
  });

  it("parseLimit aceita inteiros de 1 a 200", () => {
    expect(parseLimit("1")).toBe(1);
    expect(parseLimit("200")).toBe(200);
    expect(parseLimit("0")).toBeNull();
    expect(parseLimit("201")).toBeNull();
    expect(parseLimit("-1")).toBeNull();
    expect(parseLimit("1.5")).toBeNull();
    expect(parseLimit("1e2")).toBeNull();
    expect(parseLimit("")).toBeNull();
    expect(parseLimit(null)).toBeNull();
  });

  it("parseOffset aceita somente inteiros não negativos com até 9 dígitos", () => {
    expect(parseOffset("0")).toBe(0);
    expect(parseOffset("150")).toBe(150);
    expect(parseOffset("999999999")).toBe(999999999);
    expect(parseOffset("1000000000")).toBeNull();
    expect(parseOffset("-3")).toBeNull();
    expect(parseOffset("+3")).toBeNull();
    expect(parseOffset("٣")).toBeNull();
    expect(parseOffset(null)).toBeNull();
  });
});

describe("filtros enumerados", () => {
  it("aceita os estados do backend, incluindo invalid", () => {
    for (const state of ["created", "recording", "stopping", "completed", "failed", "interrupted", "invalid"]) {
      expect(isSessionStateFilter(state)).toBe(true);
    }
    expect(isSessionStateFilter("COMPLETED")).toBe(false);
    expect(isSessionStateFilter("passed")).toBe(false);
  });

  it("aceita somente os estados do par de relatórios", () => {
    for (const status of ["absent", "missing_json", "missing_markdown", "invalid_json", "invalid_markdown", "mismatch", "consistent"]) {
      expect(isPairStatus(status)).toBe(true);
    }
    expect(isPairStatus("unknown")).toBe(false);
  });
});
