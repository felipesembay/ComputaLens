import type { ComponentProps } from "react";

import { cn } from "@/lib/utils";

/** Bloco decorativo de carregamento; o anúncio acessível fica em LoadingState. */
export function Skeleton({ className, ...props }: ComponentProps<"div">) {
  return <div aria-hidden="true" className={cn("animate-pulse rounded-md bg-surface-muted motion-reduce:animate-none", className)} {...props} />;
}
