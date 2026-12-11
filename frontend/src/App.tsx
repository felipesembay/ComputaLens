import type { ComponentType, ReactNode } from "react";
import { BrowserRouter, Route, Routes } from "react-router-dom";

import { ErrorBoundary } from "@/components/domain/ErrorBoundary";
import { AppShell } from "@/components/layout/AppShell";
import { TooltipProvider } from "@/components/ui/tooltip";
import { ThemeProvider } from "@/hooks/useTheme";
import { ROUTE_PATTERNS } from "@/lib/navigation";
import { AboutPage } from "@/pages/AboutPage";
import { IntegrityPage } from "@/pages/IntegrityPage";
import { NotFoundPage } from "@/pages/NotFoundPage";
import { OverviewPage } from "@/pages/OverviewPage";
import { PlaybackPage } from "@/pages/PlaybackPage";
import { ResourcesPage } from "@/pages/ResourcesPage";
import { SessionDetailPage } from "@/pages/SessionDetailPage";
import { SessionsPage } from "@/pages/SessionsPage";

export function AppProviders({ children }: { children: ReactNode }) {
  return (
    <ErrorBoundary>
      <ThemeProvider>
        <TooltipProvider delayDuration={300}>{children}</TooltipProvider>
      </ThemeProvider>
    </ErrorBoundary>
  );
}

/** Página de cada rota da allowlist (`INTERFACE_ROUTES` do backend); conferido por tipo: nenhuma rota sem página. */
const PAGES: Record<(typeof ROUTE_PATTERNS)[number], ComponentType> = {
  "/": OverviewPage,
  "/files": SessionsPage,
  "/about": AboutPage,
  "/sessions/:sessionId": SessionDetailPage,
  "/integrity": IntegrityPage,
  "/integrity/:sessionId": IntegrityPage,
  "/resources": ResourcesPage,
  "/resources/:sessionId": ResourcesPage,
  "/playback": PlaybackPage,
  "/playback/:sessionId": PlaybackPage,
};

export function AppRoutes() {
  return (
    <Routes>
      <Route element={<AppShell />}>
        {ROUTE_PATTERNS.map((path) => {
          const Page = PAGES[path];
          return <Route key={path} path={path} element={<Page />} />;
        })}
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  );
}

export function App() {
  return (
    <AppProviders>
      <BrowserRouter>
        <AppRoutes />
      </BrowserRouter>
    </AppProviders>
  );
}
