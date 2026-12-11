import { Inbox } from "lucide-react";
import { Link } from "react-router-dom";

import { getHealth, getOverview } from "@/api/endpoints";
import { PAIR_STATUSES, SESSION_STATE_FILTERS, VERDICTS, type Health, type Overview } from "@/api/types";
import { EmptyState } from "@/components/domain/EmptyState";
import { Notice } from "@/components/domain/Notice";
import { NullableValue } from "@/components/domain/NullableValue";
import { QueryView, RefreshButton } from "@/components/domain/QueryView";
import { SectionCard } from "@/components/domain/SectionCard";
import { StatusBadge, statusLabel } from "@/components/domain/StatusBadge";
import { PageHeader } from "@/components/layout/PageHeader";
import { Table, TableBody, TableCaption, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { useQuery, type QueryState } from "@/hooks/useQuery";
import { CHECK_LABELS } from "@/lib/checks";
import { formatInteger } from "@/lib/format";

/** Situação de cada estado do par report.json/report.md (sem inferir nada além do estado informado). */
const PAIR_SITUATION: Record<string, string> = {
  consistent: "Disponível",
  absent: "Indisponível",
  missing_json: "Indisponível",
  missing_markdown: "Indisponível",
  invalid_json: "Inválido ou divergente",
  invalid_markdown: "Inválido ou divergente",
  mismatch: "Inválido ou divergente",
};

const MISSING_KEY = "não informado pelo servidor";

const linkClass = "rounded-sm focus-visible:outline-2 focus-visible:outline-ring";

function Count({ value }: { value: number | undefined }) {
  return <NullableValue value={value ?? null} format={formatInteger} reason={value === undefined ? MISSING_KEY : null} />;
}

export function OverviewPage() {
  const overview = useQuery((signal) => getOverview(signal), []);
  const health = useQuery((signal) => getHealth(signal), []);
  const reload = () => {
    overview.reload();
    health.reload();
  };
  return (
    <>
      <PageHeader
        title="Visão geral"
        description="Indicadores administrativos do catálogo local, como informados pelo servidor."
        actions={<RefreshButton onClick={reload} />}
      />
      <QueryView query={overview} loadingLabel="Carregando visão geral…" rows={6}>
        {(data) => <OverviewContent data={data} />}
      </QueryView>
      <ServerCard health={health} />
    </>
  );
}

function OverviewContent({ data }: { data: Overview }) {
  const kpis: Array<[string, number]> = [
    ["Entradas no catálogo", data.total_entries],
    ["Manifestos válidos", data.valid_entries],
    ["Entradas inválidas", data.invalid_entries],
    ["Relatórios consistentes considerados", data.reports_considered],
    ["Inconsistências registradas", data.inconsistencies_total],
  ];
  const extraPairs = Object.keys(data.report_pair).filter((key) => !(PAIR_STATUSES as readonly string[]).includes(key));
  const extraStates = Object.keys(data.by_state).filter((key) => !(SESSION_STATE_FILTERS as readonly string[]).includes(key));

  return (
    <>
      {data.catalog_truncated ? (
        <Notice tone="warning" title="Catálogo truncado">
          {`Somente as primeiras ${formatInteger(data.max_catalog_entries)} entradas (ordem lexicográfica dos nomes) foram inspecionadas pelo servidor; os indicadores abaixo não cobrem as demais.`}
        </Notice>
      ) : null}

      <SectionCard title="Catálogo" description="Contagens do catálogo de sessões na raiz autorizada.">
        <dl className="grid grid-cols-2 gap-3 sm:grid-cols-3 xl:grid-cols-5">
          {kpis.map(([label, value]) => (
            <div key={label} className="flex flex-col gap-1 rounded-md border border-border px-3 py-2.5">
              <dt className="text-xs text-muted-foreground">{label}</dt>
              <dd className="text-xl font-semibold">
                <Count value={value} />
              </dd>
            </div>
          ))}
        </dl>
      </SectionCard>

      {data.total_entries === 0 ? (
        <EmptyState
          icon={Inbox}
          title="Nenhuma sessão no catálogo"
          description="A raiz de sessões autorizada não contém entradas. Nenhum indicador adicional é apresentado."
        />
      ) : (
        <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
          <SectionCard title="Estados das sessões" description="Selecione um estado para abrir o catálogo filtrado.">
            <Table aria-label="Estados das sessões (tabela)">
              <TableCaption>Estados das sessões (inclui entradas com manifesto inválido).</TableCaption>
              <TableHeader>
                <TableRow>
                  <TableHead>Estado</TableHead>
                  <TableHead className="text-right">Sessões</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {[...SESSION_STATE_FILTERS, ...extraStates].map((state) => (
                  <TableRow key={state}>
                    <TableHead scope="row" className="normal-case">
                      {(SESSION_STATE_FILTERS as readonly string[]).includes(state) ? (
                        <Link to={`/files?state=${state}`} className={linkClass} aria-label={`${statusLabel("state", state)}: abrir no catálogo`}>
                          <StatusBadge kind="state" value={state} />
                        </Link>
                      ) : (
                        <StatusBadge kind="state" value={state} />
                      )}
                    </TableHead>
                    <TableCell className="text-right">
                      <Count value={data.by_state[state]} />
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </SectionCard>

          <SectionCard
            title="Relatórios técnicos"
            description="Estado do par report.json/report.md por sessão de manifesto válido; entradas com manifesto inválido não têm estado de relatório conhecido."
          >
            <Table aria-label="Relatórios técnicos (tabela)">
              <TableCaption>Relatórios técnicos por estado do par.</TableCaption>
              <TableHeader>
                <TableRow>
                  <TableHead>Estado do par</TableHead>
                  <TableHead>Situação</TableHead>
                  <TableHead className="text-right">Sessões</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {[...PAIR_STATUSES, ...extraPairs].map((status) => (
                  <TableRow key={status}>
                    <TableHead scope="row" className="normal-case">
                      {(PAIR_STATUSES as readonly string[]).includes(status) ? (
                        <Link to={`/files?report_status=${status}`} className={linkClass} aria-label={`${statusLabel("pair", status)}: abrir no catálogo`}>
                          <StatusBadge kind="pair" value={status} />
                        </Link>
                      ) : (
                        <StatusBadge kind="pair" value={status} />
                      )}
                    </TableHead>
                    <TableCell>{PAIR_SITUATION[status] ?? "Desconhecido"}</TableCell>
                    <TableCell className="text-right">
                      <Count value={data.report_pair[status]} />
                    </TableCell>
                  </TableRow>
                ))}
                <TableRow>
                  <TableHead scope="row" className="normal-case">
                    <span className="inline-flex flex-wrap items-center gap-1.5">
                      <StatusBadge kind="state" value="invalid" />
                      <span className="text-xs font-normal tracking-normal text-muted-foreground normal-case">Manifesto inválido</span>
                    </span>
                  </TableHead>
                  <TableCell>Desconhecido</TableCell>
                  <TableCell className="text-right">
                    <Count value={data.invalid_entries} />
                  </TableCell>
                </TableRow>
              </TableBody>
            </Table>
          </SectionCard>

          <SectionCard
            title="Vereditos técnicos"
            className="xl:col-span-2"
            description="Integridade técnica reproduzida dos relatórios consistentes: os vereditos não equivalem a critérios CA-* nem a avaliação experimental."
          >
            <Table aria-label="Vereditos técnicos (tabela)">
              <TableCaption>{`Vereditos técnicos de ${formatInteger(data.reports_considered)} relatório(s) consistente(s) considerado(s).`}</TableCaption>
              <TableHeader>
                <TableRow>
                  <TableHead>Verificação</TableHead>
                  {VERDICTS.map((verdict) => (
                    <TableHead key={verdict} className="text-right">
                      {statusLabel("verdict", verdict)}
                    </TableHead>
                  ))}
                </TableRow>
              </TableHeader>
              <TableBody>
                {CHECK_LABELS.map(([key, label]) => (
                  <TableRow key={key}>
                    <TableHead scope="row" className="text-sm font-medium tracking-normal text-foreground normal-case">
                      {label}
                    </TableHead>
                    {VERDICTS.map((verdict) => (
                      <TableCell key={verdict} className="text-right">
                        <Count value={data.technical_verdicts[key]?.[verdict]} />
                      </TableCell>
                    ))}
                  </TableRow>
                ))}
              </TableBody>
            </Table>
            <p className="text-sm text-muted-foreground">{data.note}</p>
          </SectionCard>
        </div>
      )}
    </>
  );
}

function ServerCard({ health }: { health: QueryState<Health> }) {
  return (
    <SectionCard title="Servidor local" description="Estado informado por /api/v1/health.">
      <QueryView query={health} loadingLabel="Carregando estado do servidor…" rows={2}>
        {(data) => (
          <dl className="grid grid-cols-1 gap-3 text-sm sm:grid-cols-3">
            <div className="flex flex-col gap-0.5">
              <dt className="text-xs text-muted-foreground">Estado</dt>
              <dd>{data.status}</dd>
            </div>
            <div className="flex flex-col gap-0.5">
              <dt className="text-xs text-muted-foreground">Versão</dt>
              <dd className="font-mono">{data.version}</dd>
            </div>
            <div className="flex flex-col gap-0.5">
              <dt className="text-xs text-muted-foreground">Somente leitura</dt>
              <dd>
                Sim <code className="font-mono text-xs text-muted-foreground">(read_only: true)</code>
              </dd>
            </div>
          </dl>
        )}
      </QueryView>
    </SectionCard>
  );
}
