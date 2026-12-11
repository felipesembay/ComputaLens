/**
 * Formatação genérica de valores para exibição (pt-BR).
 * Regra central: ausência (`null`, `undefined`, `NaN`, infinito) devolve `null` — nunca `"0"`; o componente
 * `NullableValue` transforma `null` em "—" + "Indisponível". Zero numérico é sempre exibido como zero.
 */

export const MISSING_TEXT = "—";
const LOCALE = "pt-BR";

export function isMissing(value: unknown): value is null | undefined {
  return value === null || value === undefined || (typeof value === "number" && !Number.isFinite(value));
}

const finite = (value: number | null | undefined): value is number => typeof value === "number" && Number.isFinite(value);

export function formatNumber(value: number | null | undefined, options: { maximumFractionDigits?: number } = {}): string | null {
  if (!finite(value)) return null;
  return new Intl.NumberFormat(LOCALE, { maximumFractionDigits: options.maximumFractionDigits ?? 2 }).format(value);
}

export function formatInteger(value: number | null | undefined): string | null {
  return finite(value) ? new Intl.NumberFormat(LOCALE, { maximumFractionDigits: 0 }).format(Math.round(value)) : null;
}

const BYTE_UNITS = ["B", "KiB", "MiB", "GiB", "TiB", "PiB"] as const;

/** Unidades binárias (IEC). Valores negativos não são tamanhos válidos e resultam em `null`. */
export function formatBytes(value: number | null | undefined): string | null {
  if (!finite(value) || value < 0) return null;
  let scaled = value;
  let unit = 0;
  while (scaled >= 1024 && unit < BYTE_UNITS.length - 1) {
    scaled /= 1024;
    unit += 1;
  }
  const text =
    unit === 0
      ? new Intl.NumberFormat(LOCALE, { maximumFractionDigits: 0 }).format(scaled)
      : new Intl.NumberFormat(LOCALE, { minimumFractionDigits: 1, maximumFractionDigits: 1 }).format(scaled);
  return `${text} ${BYTE_UNITS[unit]}`;
}

/** `ratio: true` para valores em 0..1 (ex.: cobertura temporal); caso contrário, o valor já está em %. */
export function formatPercent(value: number | null | undefined, options: { ratio?: boolean; digits?: number } = {}): string | null {
  if (!finite(value)) return null;
  const digits = options.digits ?? 1;
  return new Intl.NumberFormat(LOCALE, { style: "percent", minimumFractionDigits: digits, maximumFractionDigits: digits }).format(
    options.ratio ? value : value / 100,
  );
}

/** Duração em segundos; frações abaixo de um minuto com até duas casas. */
export function formatDuration(seconds: number | null | undefined): string | null {
  if (!finite(seconds) || seconds < 0) return null;
  if (seconds < 60) {
    return `${new Intl.NumberFormat(LOCALE, { maximumFractionDigits: 2 }).format(seconds)} s`;
  }
  const total = Math.round(seconds);
  const hours = Math.floor(total / 3600);
  const minutes = Math.floor((total % 3600) / 60);
  const rest = total % 60;
  return hours > 0 ? `${hours} h ${minutes} min ${rest} s` : `${minutes} min ${rest} s`;
}

/** Instante ISO 8601 exibido em UTC, independente do fuso do navegador. */
export function formatTimestamp(value: string | null | undefined): string | null {
  if (typeof value !== "string" || value.trim() === "") return null;
  const time = Date.parse(value);
  if (Number.isNaN(time)) return null;
  return `${new Date(time).toISOString().slice(0, 19).replace("T", " ")} UTC`;
}

export function formatText(value: string | null | undefined): string | null {
  if (typeof value !== "string") return null;
  const text = value.replace(/[\u0000-\u001f\u007f-\u009f]/g, "").trim();
  return text === "" ? null : text;
}
