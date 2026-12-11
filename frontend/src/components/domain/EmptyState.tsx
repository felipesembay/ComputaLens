import { Inbox, type LucideIcon } from "lucide-react";
import type { ReactNode } from "react";

import { cn } from "@/lib/utils";

export interface EmptyStateProps {
  title: string;
  description?: ReactNode;
  icon?: LucideIcon;
  action?: ReactNode;
  headingLevel?: "h2" | "h3";
  className?: string;
}

export function EmptyState({ title, description, icon: Icon = Inbox, action, headingLevel: Heading = "h2", className }: EmptyStateProps) {
  return (
    <div className={cn("flex flex-col items-center gap-3 rounded-lg border border-dashed border-border px-6 py-10 text-center", className)}>
      <span className="flex size-10 items-center justify-center rounded-full bg-surface-muted text-muted-foreground">
        <Icon aria-hidden="true" className="size-5" />
      </span>
      <Heading className="text-sm font-semibold">{title}</Heading>
      {description ? <p className="max-w-prose text-sm text-muted-foreground">{description}</p> : null}
      {action ? <div className="mt-1">{action}</div> : null}
    </div>
  );
}
