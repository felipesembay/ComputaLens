import { act, renderHook } from "@testing-library/react";
import type { ReactNode } from "react";
import { describe, expect, it, vi } from "vitest";

import { THEME_STORAGE_KEY, ThemeProvider, useTheme } from "@/hooks/useTheme";

import { setSystemDark } from "../setup";

const wrapper = ({ children }: { children: ReactNode }) => <ThemeProvider>{children}</ThemeProvider>;

describe("tema claro, escuro e sistema", () => {
  it("segue o sistema por padrão", () => {
    setSystemDark(true);
    const { result } = renderHook(() => useTheme(), { wrapper });
    expect(result.current.preference).toBe("system");
    expect(result.current.resolved).toBe("dark");
    expect(document.documentElement.dataset["theme"]).toBe("dark");
  });

  it("acompanha mudanças do sistema enquanto a preferência é system", () => {
    const { result } = renderHook(() => useTheme(), { wrapper });
    expect(result.current.resolved).toBe("light");
    act(() => setSystemDark(true));
    expect(result.current.resolved).toBe("dark");
    expect(document.documentElement.dataset["theme"]).toBe("dark");
  });

  it("preferência explícita prevalece e é persistida somente em localStorage", () => {
    const { result } = renderHook(() => useTheme(), { wrapper });
    act(() => result.current.setPreference("dark"));
    expect(result.current.resolved).toBe("dark");
    expect(window.localStorage.getItem(THEME_STORAGE_KEY)).toBe("dark");
    act(() => setSystemDark(false));
    expect(result.current.resolved).toBe("dark");
    expect(Object.keys(window.localStorage)).toEqual([THEME_STORAGE_KEY]);
  });

  it("restaura preferência salva", () => {
    window.localStorage.setItem(THEME_STORAGE_KEY, "light");
    setSystemDark(true);
    const { result } = renderHook(() => useTheme(), { wrapper });
    expect(result.current.preference).toBe("light");
    expect(document.documentElement.dataset["theme"]).toBe("light");
  });

  it("ignora valor salvo inválido", () => {
    window.localStorage.setItem(THEME_STORAGE_KEY, "<script>");
    const { result } = renderHook(() => useTheme(), { wrapper });
    expect(result.current.preference).toBe("system");
  });

  it("funciona quando localStorage está indisponível", () => {
    vi.spyOn(Storage.prototype, "getItem").mockImplementation(() => {
      throw new Error("indisponível");
    });
    vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => {
      throw new Error("indisponível");
    });
    const { result } = renderHook(() => useTheme(), { wrapper });
    act(() => result.current.setPreference("dark"));
    expect(result.current.resolved).toBe("dark");
  });

  it("voltar para system remove a preferência salva", () => {
    const { result } = renderHook(() => useTheme(), { wrapper });
    act(() => result.current.setPreference("dark"));
    act(() => result.current.setPreference("system"));
    expect(window.localStorage.getItem(THEME_STORAGE_KEY)).toBeNull();
  });
});
