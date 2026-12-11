import { describe, expect, it } from "vitest";

import {
  MISSING_TEXT,
  formatBytes,
  formatDuration,
  formatInteger,
  formatNumber,
  formatPercent,
  formatText,
  formatTimestamp,
  isMissing,
} from "@/lib/format";

describe("isMissing — ausência nunca equivale a zero", () => {
  it.each([null, undefined, Number.NaN, Number.POSITIVE_INFINITY, Number.NEGATIVE_INFINITY])("%s é ausente", (value) => {
    expect(isMissing(value)).toBe(true);
  });

  it.each([0, -0, 0.0, "", "0", false])("%s não é ausente", (value) => {
    expect(isMissing(value)).toBe(false);
  });

  it("usa um travessão como marcador visual de ausência", () => {
    expect(MISSING_TEXT).toBe("—");
  });
});

describe("formatadores retornam null para ausência e texto explícito para zero", () => {
  it("formatNumber", () => {
    expect(formatNumber(null)).toBeNull();
    expect(formatNumber(undefined)).toBeNull();
    expect(formatNumber(Number.NaN)).toBeNull();
    expect(formatNumber(0)).toBe("0");
    expect(formatNumber(1234.5)).toBe("1.234,5");
    expect(formatNumber(0.123456, { maximumFractionDigits: 3 })).toBe("0,123");
  });

  it("formatInteger arredonda sem perder o zero", () => {
    expect(formatInteger(0)).toBe("0");
    expect(formatInteger(3578)).toBe("3.578");
    expect(formatInteger(null)).toBeNull();
  });

  it("formatBytes usa unidades binárias e preserva 0 B", () => {
    expect(formatBytes(0)).toBe("0 B");
    expect(formatBytes(512)).toBe("512 B");
    expect(formatBytes(1024)).toBe("1,0 KiB");
    expect(formatBytes(1536)).toBe("1,5 KiB");
    expect(formatBytes(5 * 1024 ** 3)).toBe("5,0 GiB");
    expect(formatBytes(null)).toBeNull();
    expect(formatBytes(-1)).toBeNull();
  });

  it("formatPercent aceita percentuais e razões, preservando 0 %", () => {
    expect(formatPercent(0)).toBe("0,0%");
    expect(formatPercent(12.5)).toBe("12,5%");
    expect(formatPercent(0.966667, { ratio: true })).toBe("96,7%");
    expect(formatPercent(0, { ratio: true })).toBe("0,0%");
    expect(formatPercent(null)).toBeNull();
  });

  it("formatDuration em segundos", () => {
    expect(formatDuration(0)).toBe("0 s");
    expect(formatDuration(0.26381)).toBe("0,26 s");
    expect(formatDuration(60)).toBe("1 min 0 s");
    expect(formatDuration(3725)).toBe("1 h 2 min 5 s");
    expect(formatDuration(null)).toBeNull();
    expect(formatDuration(-5)).toBeNull();
  });

  it("formatTimestamp mostra UTC sem depender do fuso local e rejeita datas inválidas", () => {
    expect(formatTimestamp("2000-01-01T00:00:00Z")).toBe("2000-01-01 00:00:00 UTC");
    expect(formatTimestamp("2000-01-01T03:00:00+03:00")).toBe("2000-01-01 00:00:00 UTC");
    expect(formatTimestamp("not a date")).toBeNull();
    expect(formatTimestamp(null)).toBeNull();
    expect(formatTimestamp("")).toBeNull();
  });

  it("formatText descarta vazio e caracteres de controle", () => {
    expect(formatText("  valor  ")).toBe("valor");
    expect(formatText("")).toBeNull();
    expect(formatText("   ")).toBeNull();
    expect(formatText(null)).toBeNull();
    expect(formatText("a\u0000b\u001bc")).toBe("abc");
  });
});
