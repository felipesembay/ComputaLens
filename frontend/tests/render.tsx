import { render, type RenderResult } from "@testing-library/react";
import type { ReactElement } from "react";
import { MemoryRouter } from "react-router-dom";

import { AppProviders, AppRoutes } from "@/App";

/** Renderiza a aplicação completa numa rota, com roteador em memória (sem histórico real do navegador). */
export function renderApp(path = "/"): RenderResult {
  return render(
    <AppProviders>
      <MemoryRouter initialEntries={[path]}>
        <AppRoutes />
      </MemoryRouter>
    </AppProviders>,
  );
}

/** Renderiza um componente isolado com provedores (tema, tooltips) e roteador em memória. */
export function renderWithProviders(ui: ReactElement, path = "/"): RenderResult {
  return render(
    <AppProviders>
      <MemoryRouter initialEntries={[path]}>{ui}</MemoryRouter>
    </AppProviders>,
  );
}
