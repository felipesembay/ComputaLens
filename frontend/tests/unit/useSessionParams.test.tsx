import { act, renderHook } from "@testing-library/react";
import type { ReactNode } from "react";
import { MemoryRouter, useLocation } from "react-router-dom";
import { describe, expect, it } from "vitest";

import { useSessionParams } from "@/hooks/useSessionParams";

function setup(path: string) {
  const wrapper = ({ children }: { children: ReactNode }) => <MemoryRouter initialEntries={[path]}>{children}</MemoryRouter>;
  return renderHook(() => ({ params: useSessionParams(), location: useLocation() }), { wrapper });
}

describe("useSessionParams — filtros e paginação sincronizados com a URL", () => {
  it("usa padrões quando a URL não tem parâmetros", () => {
    const { result } = setup("/files");
    expect(result.current.params.values).toEqual({ state: null, reportStatus: null, search: "", limit: 50, offset: 0 });
    expect(result.current.params.issues).toEqual([]);
  });

  it("lê parâmetros válidos e normaliza a busca", () => {
    const { result } = setup("/files?state=invalid&report_status=mismatch&search=ABC-1&limit=25&offset=50");
    expect(result.current.params.values).toEqual({ state: "invalid", reportStatus: "mismatch", search: "abc-1", limit: 25, offset: 50 });
  });

  it("ignora e sinaliza parâmetros inválidos sem enviá-los à API", () => {
    const { result } = setup("/files?state=passed&report_status=x&search=zz&limit=999&offset=-1");
    expect(result.current.params.values).toEqual({ state: null, reportStatus: null, search: "", limit: 50, offset: 0 });
    expect(result.current.params.issues.sort()).toEqual(["limit", "offset", "report_status", "search", "state"]);
    expect(result.current.params.rawSearch).toBe("zz");
  });

  it("alterar filtro reinicia a paginação e atualiza a URL", () => {
    const { result } = setup("/files?offset=100&limit=25");
    act(() => result.current.params.setFilters({ state: "completed" }));
    expect(result.current.location.search).toBe("?state=completed&limit=25");
    expect(result.current.params.values.offset).toBe(0);
  });

  it("busca vazia remove o parâmetro", () => {
    const { result } = setup("/files?search=abc");
    act(() => result.current.params.setFilters({ search: "" }));
    expect(result.current.location.search).toBe("");
  });

  it("setOffset altera somente a página", () => {
    const { result } = setup("/files?state=failed");
    act(() => result.current.params.setOffset(50));
    expect(result.current.location.search).toBe("?state=failed&offset=50");
    act(() => result.current.params.setOffset(0));
    expect(result.current.location.search).toBe("?state=failed");
  });
});
