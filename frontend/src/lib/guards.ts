import { PAIR_STATUSES, SESSION_STATE_FILTERS, type PairStatus, type SessionStateFilter } from "@/api/types";

/**
 * Validações locais equivalentes às do backend, aplicadas antes de enviar parâmetros, para dar retorno imediato
 * em vez de provocar `400 invalid_parameter` / `invalid_session_id`.
 */

/** UUID v4 canônico (minúsculo, versão 4, variante RFC 4122), como `validate_session_id` em `manifest.py`. */
const SESSION_ID = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;
/** Prefixo aceito pelo filtro `search` (`SEARCH` em `dashboard_service.py`). */
const SEARCH = /^[0-9a-f-]{1,36}$/;
const DIGITS = /^[0-9]{1,9}$/;

export const LIMIT_OPTIONS = [25, 50, 100, 200] as const;
export const DEFAULT_LIMIT = 50;
export const MAX_LIMIT = 200;

export function isSessionId(value: unknown): value is string {
  return typeof value === "string" && SESSION_ID.test(value);
}

export function normalizeSearch(raw: string): { value: string; valid: boolean } {
  const value = raw.trim().toLowerCase();
  return { value, valid: value === "" || SEARCH.test(value) };
}

function parseDigits(raw: string | null): number | null {
  return raw !== null && DIGITS.test(raw) ? Number(raw) : null;
}

export function parseLimit(raw: string | null): number | null {
  const value = parseDigits(raw);
  return value !== null && value >= 1 && value <= MAX_LIMIT ? value : null;
}

export function parseOffset(raw: string | null): number | null {
  return parseDigits(raw);
}

export function isSessionStateFilter(value: unknown): value is SessionStateFilter {
  return typeof value === "string" && (SESSION_STATE_FILTERS as readonly string[]).includes(value);
}

export function isPairStatus(value: unknown): value is PairStatus {
  return typeof value === "string" && (PAIR_STATUSES as readonly string[]).includes(value);
}
