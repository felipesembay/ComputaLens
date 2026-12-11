import { useParams } from "react-router-dom";

import type { JsonObject, ReportProjection } from "@/api/types";
import { EmptyState } from "@/components/domain/EmptyState";
import { FieldList, FieldValue } from "@/components/domain/FieldList";
import { Notice } from "@/components/domain/Notice";
import { NullableValue } from "@/components/domain/NullableValue";
import { QueryView, RefreshButton } from "@/components/domain/QueryView";
import { SectionCard } from "@/components/domain/SectionCard";
import { SessionPicker } from "@/components/domain/SessionPicker";
import { SessionReport, SessionViews } from "@/components/domain/SessionViews";
import { UnavailableState } from "@/components/domain/UnavailableState";
import { PageHeader } from "@/components/layout/PageHeader";
import { Table, TableBody, TableCaption, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { useSessionDetail } from "@/hooks/useSessionDetail";
import { formatInteger, formatNumber, formatPercent, formatText } from "@/lib/format";
import { isSessionId } from "@/lib/guards";
import { asNumber, asObject, asString } from "@/lib/json";

const DESCRIPTION = "Estatísticas computacionais e de armazenamento já consolidadas no relatório da sessão, sem nova coleta.";

/** Grupos de métricas do relatório (D6), sempre apresentados separadamente. */
const GROUPS: ReadonlyArray<{ key: string; title: string; description: string }> = [
  {
    key: "host_global",
    title: "Máquina (global)",
    description: "Uso global da máquina durante a sessão; inclui outros processos além do ComputaLens.",
  },
  {
    key: "neuropilot_tree",
    title: "Árvore ComputaLens",
    description: "Processos do ComputaLens, incluindo o FFmpeg iniciado pela gravação.",
  },
  {
    key: "video_growth",
    title: "Crescimento do vídeo",
    description: "Tamanho do arquivo de vídeo observado nas amostras periódicas.",
  },
];
const STATS_COLUMNS = ["min", "p50", "p95", "p99", "max", "mean", "stdev"] as const;
const STATS_LABELS: Record<(typeof STATS_COLUMNS)[number], string> = {
  min: "Mín.",
  p50: "p50",
  p95: "p95",
  p99: "p99",
  max: "Máx.",
  mean: "Média",
  stdev: "Desvio",
};


export function ResourcesPage() {
  const sessionId = useParams()["sessionId"];
  if (sessionId === undefined) {
    return (
      <>
        <PageHeader title="Recursos" description={DESCRIPTION} />
        <SessionPicker basePath="/resources" purpose="Escolha uma sessão de manifesto válido para ver as estatísticas consolidadas." />
      </>
    );
  }
  return <ResourcesSession sessionId={sessionId} />;
}

function ResourcesSession({ sessionId }: { sessionId: string }) {
  const query = useSessionDetail(sessionId);
  return (
    <>
      <PageHeader title="Recursos" description={DESCRIPTION} actions={<RefreshButton onClick={query.reload} />} />
      {isSessionId(sessionId) ? <SessionViews sessionId={sessionId} current="resources" /> : null}
      <QueryView query={query} loadingLabel="Carregando sessão…" rows={6}>
        {(detail) => <SessionReport detail={detail}>{(report) => <ResourcesContent report={report} />}</SessionReport>}
      </QueryView>
    </>
  );
}

function ResourcesContent({ report }: { report: ReportProjection }) {
  const resources = report.resources;
  const metrics = asObject(resources?.["metrics"]);
  return (
    <>
      <Notice>
        Estatísticas consolidadas pelo relatório a partir das amostras periódicas; nenhuma série temporal é lida, desenhada ou recalculada, e valores ausentes não são substituídos por zero.
      </Notice>
      {resources ? (
        <>
          <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
            <SectionCard title="Amostragem" description="Resumo da coleta periódica registrado no relatório.">
              <FieldList data={asObject(resources["sampling"])} missingReason="não registrado no relatório" />
            </SectionCard>
            <SectionCard title="Máquina e GPU" description="Informações do host e da coleta de GPU registradas no relatório.">
              <h3 className="text-sm font-semibold">Host</h3>
              <FieldList data={asObject(resources["host"])} />
              <h3 className="text-sm font-semibold">GPU</h3>
              <FieldList data={asObject(resources["gpu"])} />
              <h3 className="text-sm font-semibold">Origem</h3>
              <FieldList data={asObject(resources["origin"])} />
            </SectionCard>
          </div>
          {GROUPS.map((group) => (
            <SectionCard key={group.key} title={group.title} description={group.description}>
              <MetricsTable title={group.title} metrics={asObject(metrics?.[group.key])} />
            </SectionCard>
          ))}
          <FinalSample sample={asObject(resources["final_sample"])} />
        </>
      ) : (
        <UnavailableState
          title="Recursos indisponíveis no relatório"
          reason="O relatório consolidado não contém a seção de recursos computacionais; nenhuma estatística é apresentada."
        />
      )}
      {report.storage ? (
        <SectionCard title="Armazenamento" description="Limites configurados no manifesto e valores observados pela guarda de armazenamento.">
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <div className="flex min-w-0 flex-col gap-2">
              <h3 className="text-sm font-semibold">Configurado</h3>
              <FieldList data={asObject(report.storage["configured"])} missingReason="não configurado" />
            </div>
            <div className="flex min-w-0 flex-col gap-2">
              <h3 className="text-sm font-semibold">Observado</h3>
              <FieldList
                data={asObject(report.storage["observed"])}
                fields={["preflight_free_bytes", "storage_guard", "budget"]}
                missingReason="não observado (manifesto sem monitoramento de armazenamento)"
              />
            </div>
          </div>
        </SectionCard>
      ) : (
        <UnavailableState
          title="Armazenamento indisponível no relatório"
          reason="O relatório consolidado não contém a seção de armazenamento."
        />
      )}
    </>
  );
}

function MetricsTable({ title, metrics }: { title: string; metrics: JsonObject | null }) {
  const names = metrics ? Object.keys(metrics) : [];
  if (names.length === 0) {
    return (
      <EmptyState
        headingLevel="h3"
        title="Nenhuma métrica registrada neste grupo"
        description="O relatório não contém estatísticas para este grupo; nenhum valor é apresentado no lugar."
      />
    );
  }
  return (
    <Table aria-label={`${title} (tabela)`}>
      <TableCaption>{`Estatísticas consolidadas: ${title}. Disponibilidade = amostras válidas ÷ amostras escritas; cobertura efetiva = amostras válidas ÷ amostras esperadas (ambas calculadas pelo relatório).`}</TableCaption>
      <TableHeader>
        <TableRow>
          <TableHead>Métrica</TableHead>
          <TableHead>Unidade</TableHead>
          <TableHead className="text-right">Válidas</TableHead>
          <TableHead className="text-right">Ausentes</TableHead>
          <TableHead className="text-right">Disponib.</TableHead>
          <TableHead className="text-right">Cobertura</TableHead>
          {STATS_COLUMNS.map((key) => (
            <TableHead key={key} className="text-right">
              {STATS_LABELS[key]}
            </TableHead>
          ))}
          <TableHead>Motivos de ausência</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {names.map((name) => {
          const entry = asObject(metrics?.[name]);
          const stats = asObject(entry?.["stats"]);
          const reasons = asObject(entry?.["unavailable_reasons"]);
          const reasonList = reasons ? Object.entries(reasons) : [];
          return (
            <TableRow key={name}>
              <TableHead scope="row" className="font-mono text-xs tracking-normal whitespace-nowrap normal-case">
                {name}
              </TableHead>
              <TableCell className="min-w-40 text-xs text-muted-foreground">{formatText(asString(entry?.["unit"])) ?? "—"}</TableCell>
              <TableCell className="text-right">
                <NullableValue value={asNumber(entry?.["valid_samples"])} format={formatInteger} />
              </TableCell>
              <TableCell className="text-right">
                <NullableValue value={asNumber(entry?.["missing_samples"])} format={formatInteger} />
              </TableCell>
              <TableCell className="text-right">
                <NullableValue value={asNumber(entry?.["availability"])} format={(value) => formatPercent(value, { ratio: true })} />
              </TableCell>
              <TableCell className="text-right">
                <NullableValue value={asNumber(entry?.["effective_coverage"])} format={(value) => formatPercent(value, { ratio: true })} />
              </TableCell>
              {STATS_COLUMNS.map((key) => (
                <TableCell key={key} className="text-right whitespace-nowrap">
                  <NullableValue value={asNumber(stats?.[key])} format={(value) => formatNumber(value, { maximumFractionDigits: 6 })} />
                </TableCell>
              ))}
              <TableCell className="min-w-40 text-xs">
                {reasonList.length === 0 ? (
                  <span className="text-muted-foreground">Nenhum</span>
                ) : (
                  <ul className="flex flex-col gap-0.5">
                    {reasonList.map(([reason, count]) => (
                      <li key={reason}>{`${reason}: ${typeof count === "number" ? formatInteger(count) : "—"}`}</li>
                    ))}
                  </ul>
                )}
              </TableCell>
            </TableRow>
          );
        })}
      </TableBody>
    </Table>
  );
}

function FinalSample({ sample }: { sample: JsonObject | null }) {
  return (
    <SectionCard
      title="Amostra final (fora das estatísticas)"
      description="Última amostra registrada no encerramento; não entra nas estatísticas periódicas acima."
    >
      {sample === null ? (
        <NullableValue value={null} reason="amostra final não registrada no relatório" />
      ) : sample["present"] === false ? (
        <NullableValue value={null} reason="amostra final ausente" />
      ) : (
        <>
          <FieldList data={sample} fields={["seq", "elapsed_s"]} />
          <h3 className="text-sm font-semibold">Métricas</h3>
          <FieldValue name="metrics" value={sample["metrics"]} />
          <h3 className="text-sm font-semibold">Indisponibilidades</h3>
          <FieldValue name="unavailable" value={sample["unavailable"]} />
          <h3 className="text-sm font-semibold">Erros</h3>
          <FieldValue name="errors" value={sample["errors"]} />
        </>
      )}
    </SectionCard>
  );
}
