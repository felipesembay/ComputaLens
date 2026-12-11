import { Skeleton } from "@/components/ui/skeleton";
import { cn } from "@/lib/utils";

/** Carregamento anunciado de forma educada; esqueletos com altura fixa evitam deslocamento de layout. */
export function LoadingState({ label = "Carregando…", rows = 3, className }: { label?: string; rows?: number; className?: string }) {
  return (
    <div role="status" aria-live="polite" className={cn("flex flex-col gap-3", className)}>
      <span className="sr-only">{label}</span>
      {Array.from({ length: rows }, (_, index) => (
        <Skeleton key={index} className={cn("h-4", index % 3 === 2 ? "w-2/5" : index % 2 ? "w-4/5" : "w-full")} />
      ))}
    </div>
  );
}
