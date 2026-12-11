import { useParams } from "react-router-dom";

import type { JsonObject, ReportProjection } from "@/api/types";
import { ChartCard } from "@/components/domain/ChartCard";
import { FieldList, FieldValue } from "@/components/domain/FieldList";
import { Notice } from "@/components/domain/Notice";
import { NullableValue } from "@/components/domain/NullableValue";
import { QueryView, RefreshButton } from "@/components/domain/QueryView";
import { SectionCard } from "@/components/domain/SectionCard";
import { SessionPicker } from "@/components/domain/SessionPicker";
import { SessionReport, SessionViews } from "@/components/domain/SessionViews";
import { StatusBadge } from "@/components/domain/StatusBadge";
import { UnavailableState } from "@/components/domain/UnavailableState";
import { PageHeader } from "@/components/layout/PageHeader";
import { Table, TableBody, TableCaption, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { useSessionDetail } from "@/hooks/useSessionDetail";
import { CHECK_LABELS } from "@/lib/checks";
import { isSessionId } from "@/lib/guards";
import { asObject, asString, asStrings } from "@/lib/json";

const DESCRIPTION = "Resultados técnicos de integridade já consolidados no relatório da sessão, sem nova análise.";
const SCOPE_NOTE =
  "Integridade técnica reproduzida de quality.json por meio de report.json: não equivale a critérios CA-* nem a avaliação experimental (experimental_evaluation: not_evaluated).";

const STATS_KEYS = ["n", "min", "p5", "p50", "p95", "p99", "max", "mean", "stdev"] as const;
const HISTOGRAM_BINS: ReadonlyArray<[string, string]> = [
  ["lt_0_5T", "< 0,5T"],
  ["0_5T_to_1_5T", "0,5T a 1,5T"],
  ["1_5T_to_2_5T", "1,5T a 2,5T"],
  ["ge_2_5T", "≥ 2,5T"],
];
const CONFORMANCE_ITEMS = ["codec", "resolution", "duration"] as const;


export function IntegrityPage() {
  const sessionId = useParams()["sessionId"];
  if (sessionId === undefined) {
    return (
      <>
        <PageHeader title="Integridade" description={DESCRIPTION} />
        <SessionPicker basePath="/integrity" purpose="Escolha uma sessão de manifesto válido para ver os resultados técnicos consolidados." />
      </>
    );
  }
  return <IntegritySession sessionId={sessionId} />;
}

function IntegritySession({ sessionId }: { sessionId: string }) {
  const query = useSessionDetail(sessionId);
  return (
    <>
      <PageHeader title="Integridade" description={DESCRIPTION} actions={<RefreshButton onClick={query.reload} />} />
      {isSessionId(sessionId) ? <SessionViews sessionId={sessionId} current="integrity" /> : null}
      <QueryView query={query} loadingLabel="Carregando sessão…" rows={6}>
        {(detail) => <SessionReport detail={detail}>{(report) => <IntegrityContent report={report} />}</SessionReport>}
      </QueryView>
    </>
  );
}

function IntegrityContent({ report }: { report: ReportProjection }) {
  const quality = report.quality;
  if (!quality) {
    return (
      <UnavailableState
        title="Análise de qualidade indisponível"
        reason="O relatório consolidado não contém a seção de qualidade; nenhum veredito técnico é apresentado."
      />
    );
  }
  const checks = asObject(quality["checks"]);
  const summary = asObject(quality["summary"]);
  const temporal = asObject(summary?.["temporal"]);
  return (
    <>
      <Notice>{SCOPE_NOTE}</Notice>

      <SectionCard title="Origem da análise" description="Proveniência dos resultados reproduzidos no relatório.">
        <FieldList data={asObject(quality["origin"])} missingReason="não registrado no relatório" />
      </SectionCard>

      <SectionCard title="Vereditos técnicos" description="Integridade, completude, conformidade e reprodutibilidade, como registradas.">
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          {CHECK_LABELS.map(([key, label]) => (
            <CheckBlock key={key} label={label} check={asObject(checks?.[key])} />
          ))}
        </div>
      </SectionCard>

      <SectionCard title="Conformidade por item" description="Valores esperados e observados registrados para cada item.">
        <ConformanceTable items={asObject(asObject(checks?.["conformance"])?.["items"])} />
      </SectionCard>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <SectionCard title="Contêiner e fluxo de vídeo">
          <h3 className="text-sm font-semibold">Contêiner</h3>
          <FieldList data={asObject(summary?.["container"])} />
          <h3 className="text-sm font-semibold">Fluxo de vídeo</h3>
          <FieldList data={asObject(summary?.["video_stream"])} />
        </SectionCard>
        <SectionCard title="Pacotes e decodificação" description="Leitura de pacotes (demux) e decodificação são etapas distintas, apresentadas separadamente.">
          <h3 className="text-sm font-semibold">Pacotes (demux)</h3>
          <FieldList data={asObject(summary?.["packets"])} />
          <h3 className="text-sm font-semibold">Decodificação</h3>
          <FieldList data={asObject(summary?.["decode"])} />
        </SectionCard>
      </div>

      <SectionCard title="Apresentação e regularidade temporal" description="Campos consolidados de apresentação e de intervalos entre quadros.">
        <h3 className="text-sm font-semibold">Apresentação</h3>
        <FieldList data={asObject(summary?.["presentation"])} />
        <h3 className="text-sm font-semibold">Regularidade temporal</h3>
        <FieldList
          data={temporal}
          fields={["nominal_fps", "nominal_fps_source", "intervals_over_100ms", "nominal_slots_without_frame", "mean_presentation_rate_fps", "unavailable_reason"]}
        />
        <h3 className="text-sm font-semibold">Quadros × duração do contêiner</h3>
        <FieldList data={asObject(temporal?.["frames_vs_container_duration"])} />
      </SectionCard>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <ChartCard
          title="Intervalos entre quadros (ms)"
          description="Estatísticas já consolidadas no relatório; nenhuma série temporal é lida ou recalculada."
          table={<IntervalStatsTable stats={asObject(temporal?.["intervals_ms"])} />}
        />
        <ChartCard
          title="Histograma de intervalos"
          description={<HistogramDescription histogram={asObject(temporal?.["histogram"])} />}
          table={<HistogramTable histogram={asObject(temporal?.["histogram"])} />}
        />
      </div>

      <SectionCard title="Fonte e ferramentas" description="Arquivo analisado e versões das ferramentas registradas na análise original.">
        <h3 className="text-sm font-semibold">Fonte</h3>
        <FieldList data={asObject(summary?.["source"])} />
        <h3 className="text-sm font-semibold">Ferramentas</h3>
        <FieldList data={asObject(summary?.["tools"])} />
      </SectionCard>
    </>
  );
}

function CheckBlock({ label, check }: { label: string; check: JsonObject | null }) {
  const reasons = asStrings(check?.["reasons"]);
  const notes = asStrings(check?.["notes"]);
  const status = asString(check?.["status"]);
  const extra = check ? Object.keys(check).filter((key) => !["status", "reasons", "notes", "items"].includes(key)) : [];
  return (
    <div className="flex flex-wrap items-center gap-x-2 gap-y-2 rounded-md border border-border px-4 py-3">
      <h3 className="text-sm font-semibold">{label}</h3>
      <StatusBadge kind="verdict" value={status} />
      <div className="flex w-full min-w-0 flex-col gap-2">
        {check === null ? <NullableValue value={null} reason="verificação não registrada no relatório" /> : null}
        {reasons.length > 0 ? (
          <div className="text-sm">
            <p className="text-xs font-medium text-muted-foreground">Motivos</p>
            <ul className="list-disc pl-5">
              {reasons.map((reason, index) => (
                <li key={index} className="break-words">
                  {reason}
                </li>
              ))}
            </ul>
          </div>
        ) : null}
        {notes.length > 0 ? (
          <div className="text-sm">
            <p className="text-xs font-medium text-muted-foreground">Notas</p>
            <ul className="list-disc pl-5">
              {notes.map((note, index) => (
                <li key={index} className="break-words">
                  {note}
                </li>
              ))}
            </ul>
          </div>
        ) : null}
        {extra.length > 0 && check ? <FieldList data={check} fields={extra} compact /> : null}
      </div>
    </div>
  );
}

function ConformanceTable({ items }: { items: JsonObject | null }) {
  if (!items || Object.keys(items).length === 0) {
    return <NullableValue value={null} reason="itens de conformidade não registrados no relatório" />;
  }
  const names = [...CONFORMANCE_ITEMS.filter((name) => name in items), ...Object.keys(items).filter((name) => !(CONFORMANCE_ITEMS as readonly string[]).includes(name))];
  return (
    <Table aria-label="Conformidade por item (tabela)">
      <TableCaption>Conformidade por item (codec, resolução e duração).</TableCaption>
      <TableHeader>
        <TableRow>
          <TableHead>Item</TableHead>
          <TableHead>Veredito</TableHead>
          <TableHead>Esperado</TableHead>
          <TableHead>Observado</TableHead>
          <TableHead>Tolerância (s)</TableHead>
          <TableHead>Motivo</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {names.map((name) => {
          const item = asObject(items[name]);
          return (
            <TableRow key={name}>
              <TableHead scope="row" className="font-mono text-xs tracking-normal normal-case">
                {name}
              </TableHead>
              <TableCell>
                <StatusBadge kind="verdict" value={asString(item?.["status"])} />
              </TableCell>
              <TableCell>
                <FieldValue name="expected" value={item?.["expected"]} />
              </TableCell>
              <TableCell>
                <FieldValue name="observed" value={item?.["observed"]} />
              </TableCell>
              <TableCell>
                <FieldValue name="tolerance_seconds" value={item?.["tolerance_seconds"]} />
              </TableCell>
              <TableCell className="text-sm break-words">
                <FieldValue name="reason" value={item?.["reason"]} />
              </TableCell>
            </TableRow>
          );
        })}
      </TableBody>
    </Table>
  );
}

function IntervalStatsTable({ stats }: { stats: JsonObject | null }) {
  return (
    <Table aria-label="Intervalos entre quadros (tabela)">
      <TableCaption>Intervalos entre quadros consecutivos, em milissegundos (estatísticas consolidadas).</TableCaption>
      <TableHeader>
        <TableRow>
          <TableHead>Estatística</TableHead>
          <TableHead className="text-right">Valor</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {STATS_KEYS.map((key) => (
          <TableRow key={key}>
            <TableHead scope="row" className="font-mono text-xs tracking-normal normal-case">
              {key}
            </TableHead>
            <TableCell className="text-right">
              <FieldValue name={key} value={stats?.[key]} missingReason={stats ? null : "não registrado no relatório"} />
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}

function HistogramDescription({ histogram }: { histogram: JsonObject | null }) {
  const period = histogram?.["T_ms"];
  return (
    <span>
      Contagem de intervalos por faixa, relativa ao período nominal T ={" "}
      <FieldValue name="T_ms" value={period} /> ms; valores já consolidados no relatório.
    </span>
  );
}

function HistogramTable({ histogram }: { histogram: JsonObject | null }) {
  return (
    <Table aria-label="Histograma de intervalos (tabela)">
      <TableCaption>Histograma de intervalos entre quadros, por faixa relativa ao período nominal T.</TableCaption>
      <TableHeader>
        <TableRow>
          <TableHead>Faixa</TableHead>
          <TableHead className="text-right">Intervalos</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {HISTOGRAM_BINS.map(([key, label]) => (
          <TableRow key={key}>
            <TableHead scope="row" className="tracking-normal normal-case">
              {label}
            </TableHead>
            <TableCell className="text-right">
              <FieldValue name={key} value={histogram?.[key]} />
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}
