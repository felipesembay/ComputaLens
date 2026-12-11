import { FlaskConical, Lock } from "lucide-react";

import { Badge } from "@/components/ui/badge";

/**
 * Selo permanente: o dashboard é somente leitura, restrito a loopback, e não realiza avaliação experimental.
 * Deliberadamente neutro (nunca verde de "aprovado").
 */
export function ExperimentalBanner() {
  return (
    <div className="flex flex-wrap items-center gap-1.5">
      <Badge tone="outline">
        <Lock aria-hidden="true" />
        <span>Somente leitura · Loopback</span>
      </Badge>
      <Badge tone="neutral" className="font-mono">
        <FlaskConical aria-hidden="true" />
        <span>experimental_evaluation: not_evaluated</span>
      </Badge>
    </div>
  );
}
