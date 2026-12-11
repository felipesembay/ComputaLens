import {
  CircleCheck,
  CircleHelp,
  CircleMinus,
  CircleX,
  LoaderCircle,
  ShieldAlert,
  TriangleAlert,
  type LucideIcon,
} from "lucide-react";

import { Badge, type BadgeTone } from "@/components/ui/badge";
import { formatText } from "@/lib/format";

export type StatusKind = "verdict" | "state" | "pair" | "availability";

interface StatusStyle {
  label: string;
  tone: BadgeTone;
  icon: LucideIcon;
}

const UNAVAILABLE: StatusStyle = { label: "Indisponível", tone: "neutral", icon: CircleMinus };

/** Rótulos dos vereditos técnicos de quality.json: integridade técnica, nunca critério CA-*. */
const STYLES: Record<StatusKind, Record<string, StatusStyle>> = {
  verdict: {
    passed: { label: "Passou", tone: "success", icon: CircleCheck },
    failed: { label: "Falhou", tone: "danger", icon: CircleX },
    inconclusive: { label: "Inconclusivo", tone: "warning", icon: CircleHelp },
    unavailable: UNAVAILABLE,
  },
  state: {
    created: { label: "Criada", tone: "neutral", icon: CircleMinus },
    recording: { label: "Gravando", tone: "info", icon: LoaderCircle },
    stopping: { label: "Encerrando", tone: "info", icon: LoaderCircle },
    completed: { label: "Concluída", tone: "success", icon: CircleCheck },
    failed: { label: "Falhou", tone: "danger", icon: CircleX },
    interrupted: { label: "Interrompida", tone: "warning", icon: TriangleAlert },
    invalid: { label: "Inválida", tone: "danger", icon: CircleX },
  },
  pair: {
    consistent: { label: "Consistente", tone: "success", icon: CircleCheck },
    absent: { label: "Ausente", tone: "neutral", icon: CircleMinus },
    missing_json: { label: "JSON ausente", tone: "warning", icon: TriangleAlert },
    missing_markdown: { label: "Markdown ausente", tone: "warning", icon: TriangleAlert },
    invalid_json: { label: "JSON inválido", tone: "danger", icon: CircleX },
    invalid_markdown: { label: "Markdown inválido", tone: "danger", icon: CircleX },
    mismatch: { label: "Divergente", tone: "danger", icon: CircleX },
  },
  availability: {
    present: { label: "Presente", tone: "success", icon: CircleCheck },
    absent: { label: "Ausente", tone: "neutral", icon: CircleMinus },
    unsafe: { label: "Inseguro", tone: "danger", icon: ShieldAlert },
    unknown: { label: "Desconhecido", tone: "warning", icon: CircleHelp },
  },
};

function resolveStyle(kind: StatusKind, value: string | null | undefined): StatusStyle {
  const text = formatText(value ?? null);
  return text === null ? UNAVAILABLE : (STYLES[kind][text] ?? { label: text, tone: "outline" as const, icon: CircleHelp });
}

/** Rótulo textual do selo (ex.: opções de `<select>`); valores desconhecidos voltam sem interpretação. */
export function statusLabel(kind: StatusKind, value: string | null | undefined): string {
  return resolveStyle(kind, value).label;
}

/** Selo de estado com texto e ícone; valores desconhecidos aparecem como texto neutro, sem interpretação. */
export function StatusBadge({ kind, value }: { kind: StatusKind; value: string | null | undefined }) {
  const style = resolveStyle(kind, value);
  const Icon = style.icon;
  return (
    <Badge tone={style.tone}>
      <Icon aria-hidden="true" />
      <span>{style.label}</span>
    </Badge>
  );
}
