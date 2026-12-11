import { useEffect, useRef } from "react";
import { Outlet, useLocation } from "react-router-dom";

import { APP_TITLE, resolveRoute } from "@/lib/navigation";

import { Brand } from "./Brand";
import { Breadcrumbs } from "./Breadcrumbs";
import { EnvironmentStatus } from "./EnvironmentStatus";
import { MobileNav } from "./MobileNav";
import { Sidebar } from "./Sidebar";
import { MAIN_CONTENT_ID, SkipLink } from "./SkipLink";
import { ThemeSelect } from "./ThemeSelect";

/**
 * Estrutura administrativa reutilizável: link de salto, barra lateral (desktop), cabeçalho com menu móvel,
 * selos de ambiente (rótulos amigáveis com valores técnicos acessíveis) e tema, trilha de navegação e área principal.
 * Ao trocar de rota, atualiza o título do documento e leva o foco ao conteúdo principal.
 */
export function AppShell() {
  const { pathname } = useLocation();
  const route = resolveRoute(pathname);
  const mainRef = useRef<HTMLElement>(null);
  const firstRender = useRef(true);

  useEffect(() => {
    document.title = `${route.title} · ${APP_TITLE}`;
  }, [route.title]);

  useEffect(() => {
    if (firstRender.current) {
      firstRender.current = false;
      return;
    }
    mainRef.current?.focus({ preventScroll: false });
  }, [pathname]);

  return (
    <div className="min-h-dvh bg-background">
      <SkipLink />
      <Sidebar />
      <div className="flex min-h-dvh flex-col lg:pl-64">
        <header className="z-30 border-b border-border bg-background sm:sticky sm:top-0">
          {/* < 768 px: menu, logotipo e tema na primeira linha; selos compactos numa única linha abaixo (UX-03). */}
          <div className="flex min-h-12 flex-wrap items-center gap-x-3 gap-y-1 px-3 py-1.5 sm:min-h-14 sm:px-6 sm:py-2 lg:px-8">
            <div className="flex items-center gap-1 lg:hidden">
              <MobileNav />
              <Brand compact />
            </div>
            <div className="order-last w-full md:order-none md:ml-auto md:w-auto">
              <EnvironmentStatus />
            </div>
            <div className="ml-auto md:ml-0">
              <ThemeSelect />
            </div>
          </div>
        </header>
        <main
          id={MAIN_CONTENT_ID}
          ref={mainRef}
          tabIndex={-1}
          className="flex-1 px-4 py-6 focus:outline-none sm:px-6 lg:px-8"
        >
          <div className="mx-auto flex w-full max-w-7xl flex-col gap-6">
            <Breadcrumbs items={route.breadcrumbs} />
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
}
