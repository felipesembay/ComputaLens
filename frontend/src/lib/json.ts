import type { JsonObject, JsonValue } from "@/api/types";

/**
 * Acesso tipado a trechos de `JsonObject` já projetados pela API (relatório, manifesto). Tipos inesperados viram
 * `null`/lista vazia — ausência, nunca um valor substituto.
 */

export function asObject(value: JsonValue | undefined): JsonObject | null {
  return value !== null && value !== undefined && typeof value === "object" && !Array.isArray(value) ? value : null;
}

export function asNumber(value: JsonValue | undefined): number | null {
  return typeof value === "number" ? value : null;
}

export function asString(value: JsonValue | undefined): string | null {
  return typeof value === "string" ? value : null;
}

export function asStrings(value: JsonValue | undefined): string[] {
  return Array.isArray(value) ? value.filter((entry): entry is string => typeof entry === "string") : [];
}
