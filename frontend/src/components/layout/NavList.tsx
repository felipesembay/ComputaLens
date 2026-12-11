import { Link, useLocation } from "react-router-dom";

import { NAV_ITEMS, resolveRoute } from "@/lib/navigation";
import { cn } from "@/lib/utils";

export const NAV_LABEL = "Navegação principal";

/**
 * Lista de seções. A seção ativa é derivada da rota (inclusive subrotas com sessão, como /integrity/:id e
 * /sessions/:id → Sessões) e marcada com `aria-current="page"` além do destaque visual.
 */
export function NavList({ onNavigate }: { onNavigate?: () => void }) {
  const { pathname } = useLocation();
  const active = resolveRoute(pathname).section;
  return (
    <nav aria-label={NAV_LABEL}>
      <ul className="flex flex-col gap-0.5">
        {NAV_ITEMS.map(({ key, to, label, icon: Icon }) => {
          const current = key === active;
          return (
            <li key={key}>
              <Link
                to={to}
                onClick={onNavigate}
                aria-current={current ? "page" : undefined}
                className={cn(
                  "relative flex h-9 items-center gap-3 rounded-md px-3 text-sm font-medium text-sidebar-text transition-colors",
                  "hover:bg-surface-muted hover:text-foreground focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-ring",
                  current &&
                    "bg-sidebar-active text-sidebar-text-active hover:bg-sidebar-active hover:text-sidebar-text-active before:absolute before:inset-y-1.5 before:left-0 before:w-0.5 before:rounded-full before:bg-sidebar-indicator",
                )}
              >
                <Icon aria-hidden="true" className="size-4 shrink-0" />
                <span>{label}</span>
              </Link>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}
