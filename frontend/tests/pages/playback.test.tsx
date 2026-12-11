import { fireEvent, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { SESSION_ACTIVE, SESSION_BROKEN, SESSION_COMPLETE, SESSION_V1, sessionRoutes } from "../fixtures/pages";
import { mockApi } from "../fixtures/server";
import { renderApp } from "../render";

const player = () => screen.findByLabelText(/Vídeo da sessão/, { selector: "video" });

describe("Reprodução — mídia compatível", () => {
  it("usa controles nativos e a rota same-origin de mídia, sem reprodução automática", async () => {
    const api = mockApi(sessionRoutes());
    renderApp(`/playback/${SESSION_COMPLETE}`);
    const video = (await player()) as HTMLVideoElement;
    expect(video).toHaveAttribute("src", `/api/v1/sessions/${SESSION_COMPLETE}/media`);
    expect(video).toHaveAttribute("controls");
    expect(video).toHaveAttribute("preload", "metadata");
    expect(video).not.toHaveAttribute("autoplay");
    expect(api.calls).toEqual([`/api/v1/sessions/${SESSION_COMPLETE}`]);
  });

  it("nota de compatibilidade do servidor sempre visível", async () => {
    mockApi(sessionRoutes());
    renderApp(`/playback/${SESSION_COMPLETE}`);
    await player();
    expect(screen.getByText("Nota sintética de compatibilidade de mídia.")).toBeInTheDocument();
  });

  it("metadados da mídia e do fluxo de vídeo do relatório", async () => {
    mockApi(sessionRoutes());
    renderApp(`/playback/${SESSION_COMPLETE}`);
    await player();
    const metadata = screen.getByRole("region", { name: "Metadados da mídia" });
    expect(metadata).toHaveTextContent("video_sintetico.mkv");
    expect(metadata).toHaveTextContent("video/x-matroska");
    expect(metadata).toHaveTextContent("1,0 MiB");
    expect(metadata).toHaveTextContent("codec_sintetico");
  });

  it.each([
    [4, /Formato não suportado pelo navegador/],
    [3, /Falha ao decodificar/],
    [2, /Falha ao obter a mídia/],
    [1, /Carregamento interrompido/],
  ])("erro de mídia %i é explicado sem processar o arquivo", async (code, message) => {
    mockApi(sessionRoutes());
    renderApp(`/playback/${SESSION_COMPLETE}`);
    const video = await player();
    Object.defineProperty(video, "error", { configurable: true, value: { code } });
    fireEvent.error(video);
    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent(message);
    expect(alert).toHaveTextContent(/sem transcodificação/);
  });
});

describe("Reprodução — bloqueada ou indisponível", () => {
  it("sessão sem vídeo registrado não monta o player", async () => {
    mockApi(sessionRoutes());
    renderApp(`/playback/${SESSION_V1}`);
    const notice = await screen.findByRole("region", { name: "Reprodução indisponível" });
    expect(notice).toHaveTextContent("sessão sem vídeo registrado");
    expect(document.querySelector("video")).toBeNull();
  });

  it("sessão ativa bloqueada", async () => {
    mockApi(sessionRoutes());
    renderApp(`/playback/${SESSION_ACTIVE}`);
    const notice = await screen.findByRole("region", { name: "Reprodução indisponível" });
    expect(notice).toHaveTextContent("reprodução apenas após o encerramento");
    expect(document.querySelector("video")).toBeNull();
  });

  it("manifesto inválido", async () => {
    mockApi(sessionRoutes());
    renderApp(`/playback/${SESSION_BROKEN}`);
    expect(await screen.findByRole("region", { name: "Manifesto inválido ou ilegível" })).toBeInTheDocument();
    expect(document.querySelector("video")).toBeNull();
  });

  it("aviso geral de reprodução manual sem transcodificação, mesmo sem sessão", async () => {
    mockApi(sessionRoutes());
    renderApp("/playback");
    await screen.findByLabelText("Sessão");
    const main = screen.getByRole("main");
    expect(within(main).getByText(/sem transcodificação nem remux/)).toBeInTheDocument();
  });
});
