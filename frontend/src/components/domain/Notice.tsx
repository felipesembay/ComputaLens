import { Info, TriangleAlert } from "lucide-react";
import type { ReactNode } from "react";

import { cn } from "@/lib/utils";

export interface NoticeProps {
  tone?: "info" | "warning";
  title?: string;
  children: ReactNode;
  className?: string;
}

/** Nota informativa estática (ordenação, truncamento, escopo técnico); não é alerta nem região. */
export function Notice({ tone = "info", title, children, className }: NoticeProps) {
  const Icon = tone === "warning" ? TriangleAlert : Info;
  return (
    <div
      className={cn(
        "flex gap-2.5 rounded-md border px-3 py-2.5 text-sm",
        tone === "warning" ? "border-warning/40 bg-warning-subtle text-warning-text" : "border-border bg-info-subtle text-info-text",
        className,
      )}
    >
      <Icon aria-hidden="true" className="mt-0.5 size-4 shrink-0" />
      <div className="flex min-w-0 flex-col gap-0.5">
        {title ? <p className="font-semibold">{title}</p> : null}
        <div className="break-words">{children}</div>
      </div>
    </div>
  );
}
