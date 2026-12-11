import { useParams } from "react-router-dom";

import type { JsonObject, JsonValue, ReportProjection, SessionDetail } from "@/api/types";
import { FieldList, FieldValue } from "@/components/domain/FieldList";
import { Notice } from "@/components/domain/Notice";
import { NullableValue } from "@/components/domain/NullableValue";
import { QueryView, RefreshButton } from "@/components/domain/QueryView";
import { SectionCard } from "@/components/domain/SectionCard";
import { InvalidManifestState, ReportUnavailableState, SessionViews } from "@/components/domain/SessionViews";
import { StatusBadge } from "@/components/domain/StatusBadge";
import { PageHeader } from "@/components/layout/PageHeader";
import { Table, TableBody, TableCaption, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { useSessionDetail } from "@/hooks/useSessionDetail";
import { formatText, formatTimestamp } from "@/lib/format";
import { isSessionId } from "@/lib/guards";

const ARTIFACTS = ["manifest", "quality", "resources", "video"] as const;
const MANIFEST_SECTIONS: ReadonlyArray<[keyof Pick<NonNullable<SessionDetail["manifest"]>, "configuration" | "versions" | "recording" | "monitoring">, string]> = [
  ["configuration", "Configuração"],
  ["versions", "Versões"],
  ["recording", "Gravação"],
  ["monitoring", "Monitoramento"],
];

export function SessionDetailPage() {
  const sessionId = useParams()["sessionId"] ?? "";
  const query = useSessionDetail(sessionId);
  return (
    <>
      <PageHeader
        title="Sessão"
        description="Visão administrativa consolidada: manifesto, artefatos e relatório técnico, como projetados pela API."
        actions={<RefreshButton onClick={query.reload} />}
      />
      {isSessionId(sessionId) ? <SessionViews sessionId={sessionId} current="detail" /> : null}
      <QueryView query={query} loadingLabel="Carregando sessão…" rows={6}>
        {(detail) => <DetailContent detail={detail} />}
      </QueryView>
    </>
  );
}

function DetailContent({ detail }: { detail: SessionDetail }) {
  if (detail.status === "invalid" || detail.manifest === null) {
    return (
      <>
        <SectionCard title="Identificação">
          <FieldList data={{ session_id: detail.session_id }} />
        </SectionCard>
        <InvalidManifestState detail={detail} />
      </>
    );
  }
  const manifest = detail.manifest;
  return (
    <>
      <SectionCard title="Identificação">
        <dl className="grid grid-cols-1 gap-3 text-sm sm:grid-cols-2 xl:grid-cols-4">
          <div className="flex min-w-0 flex-col gap-0.5 sm:col-span-2 xl:col-span-4">
            <dt className="text-xs text-muted-foreground">Identificador</dt>
            <dd className="font-mono break-all">{detail.session_id}</dd>
          </div>
          <div className="flex flex-col gap-1">
            <dt className="text-xs text-muted-foreground">Estado</dt>
            <dd>
              <StatusBadge kind="state" value={manifest.state} />
            </dd>
          </div>
          <div className="flex flex-col gap-0.5">
            <dt className="text-xs text-muted-foreground">Esquema do manifesto</dt>
            <dd>{`v${manifest.manifest_schema_version}`}</dd>
          </div>
          <div className="flex flex-col gap-0.5">
            <dt className="text-xs text-muted-foreground">Criada em</dt>
            <dd>
              <NullableValue value={manifest.created_at} format={formatTimestamp} />
            </dd>
          </div>
          <div className="flex flex-col gap-0.5">
            <dt className="text-xs text-muted-foreground">Avaliação experimental</dt>
            <dd className="font-mono text-xs">{`experimental_evaluation: ${detail.experimental_evaluation}`}</dd>
          </div>
        </dl>
      </SectionCard>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <SectionCard title="Artefatos" description="Presença verificada pelo servidor sem ler o conteúdo dos arquivos.">
          <Table aria-label="Disponibilidade dos artefatos (tabela)">
            <TableCaption>Disponibilidade dos artefatos da sessão.</TableCaption>
            <TableHeader>
              <TableRow>
                <TableHead>Artefato</TableHead>
                <TableHead>Disponibilidade</TableHead>
                <TableHead>Motivo</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {ARTIFACTS.map((name) => {
                const state = detail.artifacts_availability?.[name] ?? null;
                return (
                  <TableRow key={name}>
                    <TableHead scope="row" className="font-mono text-xs tracking-normal normal-case">
                      {name}
                    </TableHead>
                    <TableCell>
                      <StatusBadge kind="availability" value={state?.status} />
                    </TableCell>
                    <TableCell className="text-sm text-muted-foreground">{formatText(state?.reason) ?? "—"}</TableCell>
                  </TableRow>
                );
              })}
            </TableBody>
          </Table>
        </SectionCard>

        <SectionCard title="Par de relatórios" description="Estado do par report.json/report.md classificado pelo servidor.">
          <div className="flex flex-col gap-2 text-sm">
            <div>
              <StatusBadge kind="pair" value={detail.report_pair?.status} />
            </div>
            {formatText(detail.report_pair?.reason) ? <p className="break-words text-muted-foreground">{formatText(detail.report_pair?.reason)}</p> : null}
          </div>
        </SectionCard>
      </div>

      {detail.report_projection ? <ReportSection report={detail.report_projection} /> : <ReportUnavailableState detail={detail} />}

      <SectionCard title="Manifesto" description="Projeção segura do manifesto validado (sem caminhos do host).">
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          {MANIFEST_SECTIONS.map(([key, label]) => {
            const value = manifest[key];
            return (
              <div key={key} className="flex min-w-0 flex-col gap-2">
                <h3 className="text-sm font-semibold">{label}</h3>
                {value === null ? (
                  <NullableValue value={null} reason={`não registrado no manifesto v${manifest.manifest_schema_version}`} />
                ) : (
                  <FieldList data={value} />
                )}
              </div>
            );
          })}
        </div>
      </SectionCard>
    </>
  );
}

function ReportSection({ report }: { report: ReportProjection }) {
  const provenance = report.provenance ?? {};
  return (
    <>
      <SectionCard title="Relatório consolidado" description="Relatório técnico consistente (report.json revalidado pelo servidor).">
        {report.projection_notes.length > 0 ? (
          <Notice tone="warning" title="Notas da projeção">
            <ul className="list-disc pl-4">
              {report.projection_notes.map((note, index) => (
                <li key={index}>{note}</li>
              ))}
            </ul>
          </Notice>
        ) : null}
        <FieldList
          data={{
            report_schema_version: report.report_schema_version,
            report_digest: report.report_digest,
            generator_version: report.generator_version,
            ...report.execution,
          }}
        />
        <Table aria-label="Proveniência (tabela)">
          <TableCaption>Proveniência dos arquivos consolidados no relatório.</TableCaption>
          <TableHeader>
            <TableRow>
              <TableHead>Origem</TableHead>
              <TableHead>Detalhes</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {Object.entries(provenance).map(([source, value]) => (
              <TableRow key={source}>
                <TableHead scope="row" className="font-mono text-xs tracking-normal normal-case">
                  {source}
                </TableHead>
                <TableCell>
                  <FieldValue name={source} value={value} />
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </SectionCard>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <SectionCard title="Informações ausentes" description="Lacunas registradas pelo relatório; nada é preenchido no lugar.">
          <RecordsTable
            caption="Informações ausentes registradas no relatório."
            label="Informações ausentes (tabela)"
            columns={[
              ["area", "Área"],
              ["field", "Campo"],
              ["reason", "Motivo"],
            ]}
            rows={report.missing_information}
            empty="Nenhuma informação ausente registrada."
          />
        </SectionCard>
        <SectionCard title="Inconsistências" description="Divergências entre fontes registradas pelo relatório.">
          <RecordsTable
            caption="Inconsistências registradas no relatório."
            label="Inconsistências (tabela)"
            columns={[
              ["code", "Código"],
              ["sources", "Fontes"],
              ["detail", "Detalhe"],
            ]}
            rows={report.inconsistencies}
            empty="Nenhuma inconsistência registrada."
          />
        </SectionCard>
      </div>

      <SectionCard title="Advertências e limitações do relatório">
        {report.warnings_and_limitations.length > 0 ? (
          <ul className="list-disc space-y-1 pl-5 text-sm">
            {report.warnings_and_limitations.map((warning, index) => (
              <li key={index}>{warning}</li>
            ))}
          </ul>
        ) : (
          <p className="text-sm text-muted-foreground">Nenhuma advertência registrada.</p>
        )}
      </SectionCard>
    </>
  );
}

function RecordsTable({
  caption,
  label,
  columns,
  rows,
  empty,
}: {
  caption: string;
  label: string;
  columns: ReadonlyArray<[string, string]>;
  rows: JsonObject[];
  empty: string;
}) {
  if (rows.length === 0) return <p className="text-sm text-muted-foreground">{empty}</p>;
  return (
    <Table aria-label={label}>
      <TableCaption>{caption}</TableCaption>
      <TableHeader>
        <TableRow>
          {columns.map(([key, title]) => (
            <TableHead key={key}>{title}</TableHead>
          ))}
        </TableRow>
      </TableHeader>
      <TableBody>
        {rows.map((row, index) => (
          <TableRow key={index}>
            {columns.map(([key]) => (
              <TableCell key={key} className="align-top text-sm break-words">
                <FieldValue name={key} value={row[key] as JsonValue | undefined} />
              </TableCell>
            ))}
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}
