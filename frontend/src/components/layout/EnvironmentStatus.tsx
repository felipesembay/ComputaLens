import { FlaskConical, Lock, MonitorSmartphone, type LucideIcon } from "lucide-react";

import { badgeVariants, type BadgeTone } from "@/components/ui/badge";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/components/ui/tooltip";
import { cn } from "@/lib/utils";

interface StatusItem {
  label: string;
  /** Valor técnico original, mantido acessível (texto complementar e dica). */
  technical: string;
  detail: string;
  icon: LucideIcon;
  tone: BadgeTone;
}

const ITEMS: readonly StatusItem[] = [
  {
    label: "Ambiente local",
    technical: "loopback",
    detail: "Servidor do dashboard restrito à interface de loopback deste computador.",
    icon: MonitorSmartphone,
    tone: "outline",
  },
  {
    label: "Somente leitura",
    technical: "read_only: true",
    detail: "Nenhum arquivo da raiz de sessões é criado, alterado ou removido pelo dashboard.",
    icon: Lock,
    tone: "outline",
  },
  {
    label: "Não avaliado",
    technical: "experimental_evaluation: not_evaluated",
    detail: "Nenhuma avaliação experimental é realizada; vereditos técnicos não equivalem a critérios CA-*.",
    icon: FlaskConical,
    tone: "neutral",
  },
];

/**
 * Selos do cabeçalho (UX-01): rótulos amigáveis e compactos; o valor técnico original de cada um permanece no
 * nome acessível (texto visualmente oculto) e numa dica aberta por foco ou ponteiro. Nunca usa a cor de aprovação.
 * Abaixo de 640 px os ícones decorativos são omitidos para que os três rótulos caibam numa linha (UX-03).
 */
export function EnvironmentStatus() {
  return (
    <ul aria-label="Estado do ambiente" className="flex flex-wrap items-center gap-1.5">
      {ITEMS.map(({ label, technical, detail, icon: Icon, tone }) => (
        <li key={label}>
          <Tooltip>
            <TooltipTrigger asChild>
              <button
                type="button"
                className={cn(badgeVariants({ tone }), "cursor-help focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-ring")}
              >
                <Icon aria-hidden="true" className="max-sm:hidden" />
                <span>{label}</span> <span className="sr-only">{technical}</span>
              </button>
            </TooltipTrigger>
            <TooltipContent>
              <p className="font-mono">{technical}</p>
              <p className="mt-1 text-muted-foreground">{detail}</p>
            </TooltipContent>
          </Tooltip>
        </li>
      ))}
    </ul>
  );
}
