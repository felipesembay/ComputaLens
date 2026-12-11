import { Cpu, FolderOpen, Info, LayoutDashboard, ShieldCheck, CirclePlay, type LucideIcon } from "lucide-react";
import { matchPath } from "react-router-dom";

import { isSessionId } from "./guards";

export const APP_NAME = "ComputaLens";
export const APP_TAGLINE = "Measure what performance costs.";
export const APP_TITLE = `${APP_NAME} — ${APP_TAGLINE}`;

/**
 * Rotas da SPA: exatamente a allowlist `INTERFACE_ROUTES` do backend (CP-2), que serve `index.html` somente
 * nesses caminhos. Qualquer outra rota respondida pelo servidor é `404`; a rota `*` abaixo só cobre navegação
 * interna do cliente.
 */
export const ROUTE_PATTERNS = [
  "/",
  "/files",
  "/about",
  "/sessions/:sessionId",
  "/integrity",
  "/integrity/:sessionId",
  "/resources",
  "/resources/:sessionId",
  "/playback",
  "/playback/:sessionId",
] as const;

export type SectionKey = "overview" | "files" | "integrity" | "resources" | "playback" | "about";

export interface NavItem {
  key: SectionKey;
  to: string;
  label: string;
  icon: LucideIcon;
  description: string;
}

export const NAV_ITEMS: readonly NavItem[] = [
  { key: "overview", to: "/", label: "Visão geral", icon: LayoutDashboard, description: "Resumo do catálogo local de sessões." },
  { key: "files", to: "/files", label: "Sessões", icon: FolderOpen, description: "Catálogo de sessões com filtros e paginação." },
  { key: "integrity", to: "/integrity", label: "Integridade", icon: ShieldCheck, description: "Integridade técnica reproduzida dos relatórios." },
  { key: "resources", to: "/resources", label: "Recursos", icon: Cpu, description: "Estatísticas computacionais consolidadas e armazenamento." },
  { key: "playback", to: "/playback", label: "Reprodução", icon: CirclePlay, description: "Reprodução manual de mídia compatível." },
  { key: "about", to: "/about", label: "Sobre", icon: Info, description: "Versão, esquemas, limites e limitações conhecidas." },
];

export interface Crumb {
  label: string;
  to?: string;
}

export interface RouteInfo {
  section: SectionKey | null;
  title: string;
  description: string;
  sessionId: string | null;
  sessionIdValid: boolean;
  breadcrumbs: Crumb[];
}

const SECTION_ROUTES: ReadonlyArray<{ pattern: string; section: SectionKey }> = [
  { pattern: "/sessions/:sessionId", section: "files" },
  { pattern: "/integrity/:sessionId", section: "integrity" },
  { pattern: "/resources/:sessionId", section: "resources" },
  { pattern: "/playback/:sessionId", section: "playback" },
  { pattern: "/files", section: "files" },
  { pattern: "/integrity", section: "integrity" },
  { pattern: "/resources", section: "resources" },
  { pattern: "/playback", section: "playback" },
  { pattern: "/about", section: "about" },
  { pattern: "/", section: "overview" },
];

const navItem = (key: SectionKey): NavItem => NAV_ITEMS.find((item) => item.key === key)!;
const ROOT_CRUMB: Crumb = { label: navItem("overview").label, to: "/" };

/** Abreviação exibida para UUIDs (oito primeiros dígitos); o identificador completo fica no conteúdo da página. */
export function shortSessionId(sessionId: string): string {
  return `${sessionId.slice(0, 8)}…`;
}

export function resolveRoute(pathname: string): RouteInfo {
  for (const { pattern, section } of SECTION_ROUTES) {
    const match = matchPath({ path: pattern, end: true }, pathname);
    if (!match) continue;
    const item = navItem(section);
    const sessionId = match.params["sessionId"] ?? null;
    if (sessionId === null) {
      return {
        section,
        title: item.label,
        description: item.description,
        sessionId: null,
        sessionIdValid: false,
        breadcrumbs: section === "overview" ? [{ label: item.label }] : [ROOT_CRUMB, { label: item.label }],
      };
    }
    const valid = isSessionId(sessionId);
    // Identificadores fora do padrão não são ecoados na interface.
    const sessionCrumb: Crumb = { label: valid ? `Sessão ${shortSessionId(sessionId)}` : "Identificador inválido" };
    const isDetail = pattern === "/sessions/:sessionId";
    return {
      section,
      title: isDetail ? "Sessão" : item.label,
      description: isDetail ? "Visão administrativa consolidada de uma sessão." : item.description,
      sessionId: valid ? sessionId : null,
      sessionIdValid: valid,
      breadcrumbs: [ROOT_CRUMB, { label: item.label, to: item.to }, sessionCrumb],
    };
  }
  return {
    section: null,
    title: "Página não encontrada",
    description: "O endereço solicitado não corresponde a nenhuma página do dashboard.",
    sessionId: null,
    sessionIdValid: false,
    breadcrumbs: [ROOT_CRUMB, { label: "Página não encontrada" }],
  };
}
