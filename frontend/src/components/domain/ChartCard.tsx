import type { ReactNode } from "react";

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export interface ChartCardProps {
  title: string;
  description?: ReactNode;
  /** Alternativa tabular acessível, obrigatória para qualquer visualização futura. */
  table: ReactNode;
  /** Visualização consolidada opcional (CP-4); nenhum gráfico é desenhado na fundação do CP-3. */
  children?: ReactNode;
}

/** Contêiner de visualização consolidada: a tabela é sempre renderizada, com ou sem gráfico. */
export function ChartCard({ title, description, table, children }: ChartCardProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>{title}</CardTitle>
        {description ? <CardDescription>{description}</CardDescription> : null}
      </CardHeader>
      <CardContent className="flex flex-col gap-4">
        {children ? <div aria-hidden="true">{children}</div> : null}
        {table}
      </CardContent>
    </Card>
  );
}
