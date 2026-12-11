import { Brand } from "./Brand";
import { NavList } from "./NavList";

/** Barra lateral fixa em telas largas (≥ 1024 px); em telas menores a mesma navegação fica no menu móvel. */
export function Sidebar() {
  return (
    <aside aria-label="Barra lateral" className="fixed inset-y-0 left-0 z-40 hidden w-64 flex-col border-r border-border bg-sidebar lg:flex">
      <div className="flex h-14 items-center border-b border-border px-4">
        <Brand />
      </div>
      <div className="flex-1 overflow-y-auto px-3 py-4">
        <NavList />
      </div>
      <p className="border-t border-border px-4 py-3 text-xs text-muted-foreground">Dashboard local · somente leitura</p>
    </aside>
  );
}
