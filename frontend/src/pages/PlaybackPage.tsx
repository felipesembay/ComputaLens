import { TriangleAlert } from "lucide-react";
import { useState, type SyntheticEvent } from "react";
import { useParams } from "react-router-dom";

import { mediaUrl } from "@/api/endpoints";
import type { MediaInfo, SessionDetail } from "@/api/types";
import { FieldList } from "@/components/domain/FieldList";
import { Notice } from "@/components/domain/Notice";
import { QueryView, RefreshButton } from "@/components/domain/QueryView";
import { SectionCard } from "@/components/domain/SectionCard";
import { SessionPicker } from "@/components/domain/SessionPicker";
import { InvalidManifestState, SessionViews } from "@/components/domain/SessionViews";
import { UnavailableState } from "@/components/domain/UnavailableState";
import { PageHeader } from "@/components/layout/PageHeader";
import { useSessionDetail } from "@/hooks/useSessionDetail";
import { isSessionId } from "@/lib/guards";
import { asObject } from "@/lib/json";
import { shortSessionId } from "@/lib/navigation";

const DESCRIPTION = "Reprodução manual da mídia da sessão com os controles nativos do navegador.";
const MANUAL_NOTE =
  "Reprodução manual e somente leitura, sem transcodificação nem remux: o arquivo é servido como está, e a compatibilidade do contêiner e do codec (por exemplo, MKV/H.264) depende do navegador.";

/** Códigos de `MediaError` (HTML) explicados sem processar o arquivo. */
const MEDIA_ERRORS: Record<number, string> = {
  1: "Carregamento interrompido antes da conclusão.",
  2: "Falha ao obter a mídia do servidor local (por exemplo, sessão ativa, mídia indisponível ou servidor encerrado).",
  3: "Falha ao decodificar a mídia no navegador.",
  4: "Formato não suportado pelo navegador (contêiner ou codec).",
};

export function PlaybackPage() {
  const sessionId = useParams()["sessionId"];
  if (sessionId === undefined) {
    return (
      <>
        <PageHeader title="Reprodução" description={DESCRIPTION} />
        <Notice>{MANUAL_NOTE}</Notice>
        <SessionPicker basePath="/playback" purpose="Escolha uma sessão de manifesto válido para reproduzir a mídia registrada." />
      </>
    );
  }
  return <PlaybackSession sessionId={sessionId} />;
}

function PlaybackSession({ sessionId }: { sessionId: string }) {
  const query = useSessionDetail(sessionId);
  return (
    <>
      <PageHeader title="Reprodução" description={DESCRIPTION} actions={<RefreshButton onClick={query.reload} />} />
      {isSessionId(sessionId) ? <SessionViews sessionId={sessionId} current="playback" /> : null}
      <Notice>{MANUAL_NOTE}</Notice>
      <QueryView query={query} loadingLabel="Carregando sessão…" rows={4}>
        {(detail) => <PlaybackContent detail={detail} />}
      </QueryView>
    </>
  );
}

function PlaybackContent({ detail }: { detail: SessionDetail }) {
  if (detail.status === "invalid") return <InvalidManifestState detail={detail} />;
  const media = detail.media_info;
  if (!media) {
    return <UnavailableState title="Reprodução indisponível" reason="O servidor não informou dados de mídia para esta sessão." />;
  }
  const quality = asObject(detail.report_projection?.quality ?? null);
  const stream = asObject(asObject(quality?.["summary"])?.["video_stream"]);
  return (
    <>
      <Notice title="Compatibilidade informada pelo servidor">{media.compatibility_note}</Notice>
      {media.playable_allowed ? (
        <Player sessionId={detail.session_id} media={media} />
      ) : (
        <UnavailableState title="Reprodução indisponível" reason={media.blocked_reason ?? "Motivo não informado pelo servidor."} />
      )}
      <SectionCard title="Metadados da mídia" description="Informações do artefato de vídeo projetadas pela API; o arquivo não é analisado pela interface.">
        <FieldList
          data={{
            present: media.present,
            artifact_name: media.artifact_name,
            media_type: media.media_type,
            size_bytes: media.size_bytes,
            playable_allowed: media.playable_allowed,
          }}
        />
        <h3 className="text-sm font-semibold">Fluxo de vídeo (relatório consolidado)</h3>
        {stream ? (
          <FieldList data={stream} fields={["codec_name", "width", "height", "pix_fmt", "r_frame_rate", "avg_frame_rate"]} />
        ) : (
          <FieldList data={{ video_stream: null }} missingReason="relatório consolidado indisponível para esta sessão" />
        )}
      </SectionCard>
    </>
  );
}

function Player({ sessionId, media }: { sessionId: string; media: MediaInfo }) {
  const [failure, setFailure] = useState<string | null>(null);
  const onError = (event: SyntheticEvent<HTMLVideoElement>) => {
    const code = event.currentTarget.error?.code ?? 0;
    setFailure(MEDIA_ERRORS[code] ?? "O navegador não conseguiu reproduzir a mídia.");
  };
  return (
    <SectionCard title="Vídeo" description={media.artifact_name ? `Arquivo: ${media.artifact_name}` : undefined}>
      {/* Gravações do ComputaLens não têm áudio (MKV sem áudio); não há falas a legendar. */}
      <video
        key={sessionId}
        src={mediaUrl(sessionId)}
        controls
        preload="metadata"
        playsInline
        aria-label={`Vídeo da sessão ${shortSessionId(sessionId)}`}
        onError={onError}
        onLoadStart={() => setFailure(null)}
        className="aspect-video w-full rounded-md border border-border bg-surface-muted"
      />
      {failure ? (
        <div role="alert" className="flex gap-2 rounded-md border border-danger/40 bg-danger-subtle px-3 py-2.5 text-sm text-danger-text">
          <TriangleAlert aria-hidden="true" className="mt-0.5 size-4 shrink-0" />
          <p>{`${failure} Nenhum processamento é feito pela interface (sem transcodificação nem remux); o arquivo original permanece inalterado.`}</p>
        </div>
      ) : null}
    </SectionCard>
  );
}
