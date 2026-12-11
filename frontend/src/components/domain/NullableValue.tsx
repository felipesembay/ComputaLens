import { MISSING_TEXT, formatText, isMissing } from "@/lib/format";
import { cn } from "@/lib/utils";

type Displayable = string | number | null | undefined;

export interface NullableValueProps<T extends Displayable> {
  value: T;
  /** Formatador que devolve `null` quando o valor não é exibível (ex.: `formatBytes` com negativo). */
  format?: (value: NonNullable<T>) => string | null;
  /** Unidade acrescentada quando não há formatador (ex.: "quadros"). */
  unit?: string;
  /** Motivo da ausência, exibido como texto (não somente em dica). */
  reason?: string | null;
  className?: string;
}

/**
 * Valor que pode estar ausente. Ausência (`null`, `undefined`, `NaN`) aparece como "—" + "Indisponível" e motivo;
 * zero aparece como zero com unidade. Nunca converte ausência em zero.
 */
export function NullableValue<T extends Displayable>({ value, format, unit, reason, className }: NullableValueProps<T>) {
  let text: string | null = null;
  if (!isMissing(value)) {
    const present = value as NonNullable<T>;
    text = format ? format(present) : typeof present === "number" ? String(present) : formatText(present);
    if (text !== null && !format && unit) text = `${text} ${unit}`;
  }

  if (text !== null) {
    return <span className={cn("numeric", className)}>{text}</span>;
  }

  const why = formatText(reason ?? null);
  return (
    <span className={cn("inline-flex flex-wrap items-baseline gap-x-1.5 text-muted-foreground", className)}>
      <span aria-hidden="true">{MISSING_TEXT}</span>
      <span className="rounded border border-border px-1 text-xs">Indisponível</span>
      {why ? <span className="text-xs">{why}</span> : null}
    </span>
  );
}
