import { useId, type ReactNode } from "react";

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { cn } from "@/lib/utils";

export interface SectionCardProps {
  title: string;
  description?: ReactNode;
  actions?: ReactNode;
  headingLevel?: "h2" | "h3";
  className?: string;
  contentClassName?: string;
  children: ReactNode;
}

/** Cartão de seção: `<section>` nomeado pelo próprio título (região acessível), com descrição e ações opcionais. */
export function SectionCard({ title, description, actions, headingLevel = "h2", className, contentClassName, children }: SectionCardProps) {
  const id = useId();
  return (
    <Card aria-labelledby={id} className={cn("min-w-0", className)}>
      <CardHeader>
        <div className="flex flex-wrap items-start justify-between gap-2">
          <CardTitle id={id} as={headingLevel}>
            {title}
          </CardTitle>
          {actions ? <div className="flex flex-wrap items-center gap-2">{actions}</div> : null}
        </div>
        {description ? <CardDescription>{description}</CardDescription> : null}
      </CardHeader>
      <CardContent className={cn("flex flex-col gap-4", contentClassName)}>{children}</CardContent>
    </Card>
  );
}
