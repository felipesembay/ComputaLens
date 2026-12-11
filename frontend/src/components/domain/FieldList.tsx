import type { JsonValue } from "@/api/types";
import { formatBytes, formatInteger, formatNumber, formatPercent, formatText } from "@/lib/format";
import { cn } from "@/lib/utils";

import { NullableValue } from "./NullableValue";

/**
 * Apresentação genérica e fiel de campos já projetados pela API (allowlist do backend): o nome técnico do campo
 * é mostrado como está, e o valor só é formatado para leitura (sem cálculo, agregação ou derivação).
 * - ausência (`null`) → "—" + "Indisponível" (nunca zero);
 * - `*_bytes` → unidade binária + valor exato em bytes;
 * - proporções 0..1 conhecidas → percentual;
 * - booleanos → "Sim"/"Não"; listas vazias → "Nenhum".
 */

/** Campos do contrato expressos como proporção 0..1 (`availability`, coberturas). */
export const RATIO_FIELDS = new Set(["availability", "effective_coverage", "temporal_coverage", "coverage"]);
const NUMBER_DIGITS = 6;

export function isBytesField(name: string): boolean {
  return name === "bytes" || name.endsWith("_bytes");
}

export function formatBytesExact(value: number): string | null {
  const scaled = formatBytes(value);
  const exact = formatInteger(value);
  if (scaled === null || exact === null) return null;
  return scaled.endsWith(" B") ? `${exact} bytes` : `${scaled} (${exact} bytes)`;
}

/** Texto de um número conforme o nome do campo; `null` quando não exibível. */
export function formatFieldNumber(name: string, value: number): string | null {
  if (isBytesField(name) && Number.isInteger(value)) return formatBytesExact(value);
  if (RATIO_FIELDS.has(name)) return formatPercent(value, { ratio: true });
  return formatNumber(value, { maximumFractionDigits: NUMBER_DIGITS });
}

export interface FieldValueProps {
  name: string;
  value: JsonValue | undefined;
  /** Motivo exibido quando o valor está ausente. */
  missingReason?: string | null;
}

export function FieldValue({ name, value, missingReason }: FieldValueProps) {
  if (value === null || value === undefined) return <NullableValue value={null} reason={missingReason ?? null} />;
  if (typeof value === "boolean") return <span>{value ? "Sim" : "Não"}</span>;
  if (typeof value === "number") return <NullableValue value={value} format={(number) => formatFieldNumber(name, number)} />;
  if (typeof value === "string") return <NullableValue value={value} className="break-words" />;
  if (Array.isArray(value)) {
    if (value.length === 0) return <span className="text-muted-foreground">Nenhum</span>;
    if (value.every((entry) => entry === null || typeof entry !== "object")) {
      const parts = value.map((entry) => scalarText(name, entry));
      return <span className="break-words">{parts.join(", ")}</span>;
    }
    return (
      <ul className="flex flex-col gap-2">
        {value.map((entry, index) => (
          <li key={index} className="rounded-md border border-border px-2 py-1.5">
            {entry !== null && typeof entry === "object" && !Array.isArray(entry) ? (
              <FieldList data={entry} compact />
            ) : (
              <FieldValue name={name} value={entry} />
            )}
          </li>
        ))}
      </ul>
    );
  }
  if (Object.keys(value).length === 0) return <span className="text-muted-foreground">Nenhum</span>;
  return <FieldList data={value} compact />;
}

function scalarText(name: string, value: JsonValue): string {
  if (value === null) return "—";
  if (typeof value === "boolean") return value ? "Sim" : "Não";
  if (typeof value === "number") return formatFieldNumber(name, value) ?? "—";
  return formatText(String(value)) ?? "—";
}

export interface FieldListProps {
  data: { [key: string]: JsonValue } | null | undefined;
  /** Ordem e subconjunto dos campos; padrão: todos, na ordem recebida. */
  fields?: readonly string[];
  /** Motivo exibido para campos ausentes. */
  missingReason?: string | null;
  compact?: boolean;
  className?: string;
}

/** Lista de definições (`<dl>`) com o nome técnico de cada campo e seu valor. */
export function FieldList({ data, fields, missingReason, compact = false, className }: FieldListProps) {
  const source = data ?? {};
  const names = fields ?? Object.keys(source);
  return (
    <dl className={cn("grid gap-x-4 text-sm", compact ? "gap-y-1" : "gap-y-2", className)}>
      {names.map((name) => (
        <div
          key={name}
          className={cn(
            "grid min-w-0 gap-x-3 gap-y-0.5",
            // Listas aninhadas ficam em colunas proporcionais, para não esmagar o valor dentro de um `dd` estreito.
            compact ? "grid-cols-[minmax(0,2fr)_minmax(0,3fr)]" : "grid-cols-1 sm:grid-cols-[minmax(0,12rem)_minmax(0,1fr)]",
          )}
        >
          <dt className="font-mono text-xs leading-5 break-all text-muted-foreground">{name}</dt>
          <dd className="min-w-0">
            <FieldValue name={name} value={source[name]} missingReason={missingReason} />
          </dd>
        </div>
      ))}
    </dl>
  );
}
