import { ERROR_CODES, type ErrorCode } from "./types";

/**
 * Cliente HTTP genérico, somente leitura e same-origin para `/api/v1/*`.
 * - nunca monta URLs absolutas: apenas caminhos relativos validados;
 * - todo pedido aceita `AbortSignal` (troca rápida de filtros ou de sessão);
 * - distingue recusa tipada (`ErrorEnvelope`), falha de rede, cancelamento e resposta fora do contrato.
 */

export type ApiErrorKind = "http" | "network" | "aborted" | "invalid_response" | "invalid_request";

export class ApiError extends Error {
  readonly kind: ApiErrorKind;
  readonly status: number | null;
  readonly code: ErrorCode | null;

  constructor(kind: ApiErrorKind, message: string, details: { status?: number | null; code?: ErrorCode | null } = {}) {
    super(message);
    this.name = "ApiError";
    this.kind = kind;
    this.status = details.status ?? null;
    this.code = details.code ?? null;
  }
}

export const NETWORK_ERROR_MESSAGE = "Servidor local indisponível. Verifique se o dashboard está em execução.";
export const INVALID_RESPONSE_MESSAGE = "Resposta do servidor local fora do contrato esperado.";
export const ABORTED_MESSAGE = "Solicitação cancelada.";

const MAX_MESSAGE_LENGTH = 300;
// Segmentos de caminho sem pontos, barras invertidas, consulta ou fragmento; sem barra final.
const API_PATH = /^\/api\/v1(?:\/[A-Za-z0-9_-]+)+$/;

export type QueryValue = string | number | null | undefined;

/** Remove caracteres de controle, compacta espaços e limita o tamanho de um texto vindo do servidor. */
export function sanitizeMessage(value: unknown): string {
  if (typeof value !== "string") return "";
  const text = value
    .replace(/[\t\n\r]+/g, " ")
    .replace(/[\u0000-\u001f\u007f-\u009f]/g, "")
    .replace(/\s+/g, " ")
    .trim();
  return text.slice(0, MAX_MESSAGE_LENGTH);
}

export function buildApiUrl(path: string, query: Record<string, QueryValue> = {}): string {
  if (!API_PATH.test(path)) {
    throw new TypeError("Caminho de API fora de /api/v1/.");
  }
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(query)) {
    if (value !== null && value !== undefined) params.append(key, String(value));
  }
  const search = params.toString();
  return search ? `${path}?${search}` : path;
}

function isErrorCode(value: unknown): value is ErrorCode {
  return typeof value === "string" && (ERROR_CODES as readonly string[]).includes(value);
}

function isAbortError(error: unknown): boolean {
  return error instanceof DOMException && error.name === "AbortError";
}

async function httpError(response: Response): Promise<ApiError> {
  const fallback = `O servidor local recusou a solicitação (HTTP ${response.status}).`;
  try {
    const body: unknown = await response.json();
    const error = (body as { error?: { code?: unknown; message?: unknown } } | null)?.error;
    if (error && isErrorCode(error.code)) {
      return new ApiError("http", sanitizeMessage(error.message) || fallback, { status: response.status, code: error.code });
    }
  } catch {
    // Corpo ausente ou não JSON: mantém a mensagem genérica.
  }
  return new ApiError("http", fallback, { status: response.status });
}

export interface RequestOptions<T> {
  signal?: AbortSignal | undefined;
  query?: Record<string, QueryValue>;
  validate?: (value: unknown) => value is T;
}

export async function requestJson<T>(path: string, options: RequestOptions<T> = {}): Promise<T> {
  const url = buildApiUrl(path, options.query);
  if (options.signal?.aborted) throw new ApiError("aborted", ABORTED_MESSAGE);

  let response: Response;
  try {
    response = await fetch(url, {
      method: "GET",
      headers: { Accept: "application/json" },
      credentials: "same-origin",
      cache: "no-store",
      redirect: "error",
      referrerPolicy: "no-referrer",
      signal: options.signal ?? null,
    });
  } catch (error) {
    if (isAbortError(error) || options.signal?.aborted) throw new ApiError("aborted", ABORTED_MESSAGE);
    throw new ApiError("network", NETWORK_ERROR_MESSAGE);
  }

  if (!response.ok) throw await httpError(response);

  const contentType = response.headers.get("content-type") ?? "";
  if (!/^application\/json\b/i.test(contentType)) {
    throw new ApiError("invalid_response", INVALID_RESPONSE_MESSAGE, { status: response.status });
  }
  let body: unknown;
  try {
    body = await response.json();
  } catch (error) {
    if (isAbortError(error) || options.signal?.aborted) throw new ApiError("aborted", ABORTED_MESSAGE);
    throw new ApiError("invalid_response", INVALID_RESPONSE_MESSAGE, { status: response.status });
  }
  if (options.validate && !options.validate(body)) {
    throw new ApiError("invalid_response", INVALID_RESPONSE_MESSAGE, { status: response.status });
  }
  return body as T;
}
