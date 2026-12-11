import { act, renderHook, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { ApiError } from "@/api/client";
import { useQuery } from "@/hooks/useQuery";

function deferred<T>() {
  let resolve!: (value: T) => void;
  let reject!: (reason: unknown) => void;
  const promise = new Promise<T>((res, rej) => {
    resolve = res;
    reject = rej;
  });
  return { promise, resolve, reject };
}

describe("useQuery — leitura assíncrona com cancelamento", () => {
  it("passa por loading e chega a success", async () => {
    const pending = deferred<string>();
    const { result } = renderHook(() => useQuery((_signal) => pending.promise, []));
    expect(result.current.status).toBe("loading");
    expect(result.current.data).toBeUndefined();
    await act(async () => pending.resolve("ok"));
    expect(result.current).toMatchObject({ status: "success", data: "ok", error: null });
  });

  it("expõe ApiError em error", async () => {
    const failure = new ApiError("network", "Servidor local indisponível.");
    const { result } = renderHook(() => useQuery(() => Promise.reject(failure), []));
    await waitFor(() => expect(result.current.status).toBe("error"));
    expect(result.current.error).toBe(failure);
  });

  it("converte erros inesperados em ApiError genérico", async () => {
    const { result } = renderHook(() => useQuery(() => Promise.reject(new Error("detalhe interno")), []));
    await waitFor(() => expect(result.current.status).toBe("error"));
    expect(result.current.error).toBeInstanceOf(ApiError);
    expect(result.current.error?.message).not.toContain("detalhe interno");
  });

  it("cancela a requisição ao desmontar", async () => {
    let captured: AbortSignal | undefined;
    const { unmount } = renderHook(() =>
      useQuery((signal) => {
        captured = signal;
        return new Promise<never>(() => undefined);
      }, []),
    );
    expect(captured?.aborted).toBe(false);
    unmount();
    expect(captured?.aborted).toBe(true);
  });

  it("cancela a anterior quando as dependências mudam e ignora resultado obsoleto", async () => {
    const first = deferred<string>();
    const second = deferred<string>();
    const signals: AbortSignal[] = [];
    const { result, rerender } = renderHook(({ key }) =>
      useQuery((signal) => {
        signals.push(signal);
        return key === 1 ? first.promise : second.promise;
      }, [key]),
    { initialProps: { key: 1 } });
    rerender({ key: 2 });
    expect(signals[0]?.aborted).toBe(true);
    await act(async () => second.resolve("novo"));
    await act(async () => first.resolve("obsoleto"));
    expect(result.current.data).toBe("novo");
  });

  it("reload busca novamente sem polling automático", async () => {
    const fetcher = vi.fn(async () => "valor");
    const { result } = renderHook(() => useQuery(fetcher, []));
    await waitFor(() => expect(result.current.status).toBe("success"));
    expect(fetcher).toHaveBeenCalledTimes(1);
    act(() => result.current.reload());
    await waitFor(() => expect(fetcher).toHaveBeenCalledTimes(2));
    await waitFor(() => expect(result.current.status).toBe("success"));
  });
});
