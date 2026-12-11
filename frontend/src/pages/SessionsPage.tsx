import { ChevronLeft, ChevronRight, FolderOpen, SearchX } from "lucide-react";
import { useEffect, useId, useState, type FormEvent } from "react";
import { Link } from "react-router-dom";

import { getSessions } from "@/api/endpoints";
import { PAIR_STATUSES, SESSION_STATE_FILTERS, type SessionItem, type SessionPage } from "@/api/types";
import { EmptyState } from "@/components/domain/EmptyState";
import { Notice } from "@/components/domain/Notice";
import { NullableValue } from "@/components/domain/NullableValue";
import { QueryView, RefreshButton } from "@/components/domain/QueryView";
import { SectionCard } from "@/components/domain/SectionCard";
import { StatusBadge, statusLabel } from "@/components/domain/StatusBadge";
import { PageHeader } from "@/components/layout/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Table, TableBody, TableCaption, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { useQuery } from "@/hooks/useQuery";
import { useSessionParams, type SessionParamIssue } from "@/hooks/useSessionParams";
import { formatInteger, formatText, formatTimestamp } from "@/lib/format";
import { LIMIT_OPTIONS, isPairStatus, isSessionId, isSessionStateFilter, normalizeSearch } from "@/lib/guards";
import { shortSessionId } from "@/lib/navigation";

const ISSUE_LABELS: Record<SessionParamIssue, string> = {
  state: "estado",
  report_status: "relatório",
  search: "busca",
  limit: "por página",
  offset: "deslocamento",
};

const SEARCH_HINT = "Prefixo do identificador (UUID): somente 0–9, a–f e hífen, até 36 caracteres; maiúsculas são convertidas.";
const SELECT_CLASS =
  "h-9 w-full min-w-0 rounded-md border border-input bg-surface px-2 text-sm text-foreground focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-ring";
const LINK_CLASS = "rounded-sm text-link hover:underline focus-visible:outline-2 focus-visible:outline-ring";

export function SessionsPage() {
  const params = useSessionParams();
  const { state, reportStatus, search, limit, offset } = params.values;
  const query = useQuery((signal) => getSessions({ state, reportStatus, search, limit, offset }, signal), [
    state,
    reportStatus,
    search,
    limit,
    offset,
  ]);
  const filtered = state !== null || reportStatus !== null || search !== "";

  return (
    <>
      <PageHeader
        title="Sessões"
        description="Catálogo administrativo das sessões na raiz autorizada, com filtros e paginação do servidor."
        actions={<RefreshButton onClick={query.reload} />}
      />
      <Filters params={params} />
      {params.issues.length > 0 ? (
        <Notice tone="warning">
          {`Parâmetros da URL ignorados por serem inválidos: ${params.issues.map((issue) => ISSUE_LABELS[issue]).join(", ")}.`}
        </Notice>
      ) : null}
      <Notice>
        Ordem: lexicográfica pelo identificador da sessão (nome do diretório), exatamente como fornecida pelo servidor; não representa ordem cronológica.
      </Notice>
      <QueryView query={query} loadingLabel="Carregando sessões…" rows={6} keepPrevious>
        {(page) => (
          <Results
            page={page}
            filtered={filtered}
            onClear={() => params.setFilters({ state: null, reportStatus: null, search: "" })}
            onOffset={params.setOffset}
          />
        )}
      </QueryView>
    </>
  );
}

function Filters({ params }: { params: ReturnType<typeof useSessionParams> }) {
  const ids = { state: useId(), report: useId(), search: useId(), limit: useId(), hint: useId(), error: useId() };
  const [text, setText] = useState(params.rawSearch);
  const [invalid, setInvalid] = useState(false);

  // A URL é a fonte de verdade: ao mudar (voltar, limpar, link), o campo acompanha.
  useEffect(() => {
    setText(params.rawSearch);
    setInvalid(false);
  }, [params.rawSearch]);

  const onSearch = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const normalized = normalizeSearch(text);
    if (!normalized.valid) {
      setInvalid(true);
      return;
    }
    setInvalid(false);
    params.setFilters({ search: normalized.value });
  };

  const { values } = params;
  return (
    <SectionCard title="Filtros" headingLevel="h2" contentClassName="gap-3">
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <div className="flex flex-col gap-1.5">
          <label htmlFor={ids.state} className="text-sm font-medium">
            Estado
          </label>
          <select
            id={ids.state}
            className={SELECT_CLASS}
            value={values.state ?? ""}
            onChange={(event) => params.setFilters({ state: isSessionStateFilter(event.target.value) ? event.target.value : null })}
          >
            <option value="">Todos os estados</option>
            {SESSION_STATE_FILTERS.map((state) => (
              <option key={state} value={state}>
                {state === "invalid" ? "Inválida (manifesto ilegível)" : statusLabel("state", state)}
              </option>
            ))}
          </select>
        </div>
        <div className="flex flex-col gap-1.5">
          <label htmlFor={ids.report} className="text-sm font-medium">
            Relatório
          </label>
          <select
            id={ids.report}
            className={SELECT_CLASS}
            value={values.reportStatus ?? ""}
            onChange={(event) => params.setFilters({ reportStatus: isPairStatus(event.target.value) ? event.target.value : null })}
          >
            <option value="">Todos os estados do par</option>
            {PAIR_STATUSES.map((status) => (
              <option key={status} value={status}>
                {statusLabel("pair", status)}
              </option>
            ))}
          </select>
        </div>
        <div className="flex flex-col gap-1.5">
          <label htmlFor={ids.limit} className="text-sm font-medium">
            Por página
          </label>
          <select
            id={ids.limit}
            className={SELECT_CLASS}
            value={String(values.limit)}
            onChange={(event) => params.setFilters({ limit: Number(event.target.value) })}
          >
            {(LIMIT_OPTIONS as readonly number[]).includes(values.limit) ? null : <option value={String(values.limit)}>{values.limit}</option>}
            {LIMIT_OPTIONS.map((limit) => (
              <option key={limit} value={String(limit)}>
                {limit}
              </option>
            ))}
          </select>
        </div>
        <div className="flex items-end">
          <Button
            variant="outline"
            className="w-full"
            onClick={() => {
              setText("");
              setInvalid(false);
              params.setFilters({ state: null, reportStatus: null, search: "" });
            }}
          >
            Limpar filtros
          </Button>
        </div>
      </div>
      <form role="search" aria-label="Busca no catálogo" onSubmit={onSearch} className="flex flex-col gap-1.5">
        <label htmlFor={ids.search} className="text-sm font-medium">
          Buscar por identificador
        </label>
        <div className="flex flex-col gap-2 sm:flex-row">
          <Input
            id={ids.search}
            value={text}
            invalid={invalid}
            autoComplete="off"
            spellCheck={false}
            maxLength={64}
            aria-describedby={invalid ? `${ids.error} ${ids.hint}` : ids.hint}
            onChange={(event) => setText(event.target.value)}
            className="font-mono"
          />
          <Button type="submit" variant="secondary">
            Buscar
          </Button>
        </div>
        <p id={ids.hint} className="text-xs text-muted-foreground">
          {SEARCH_HINT}
        </p>
        {invalid ? (
          <p id={ids.error} role="alert" className="text-sm font-medium text-danger-text">
            Busca inválida: use somente 0–9, a–f e hífen. Nenhuma consulta foi enviada.
          </p>
        ) : null}
      </form>
    </SectionCard>
  );
}

function Results({
  page,
  filtered,
  onClear,
  onOffset,
}: {
  page: SessionPage;
  filtered: boolean;
  onClear: () => void;
  onOffset: (offset: number) => void;
}) {
  const first = page.offset + 1;
  const last = page.offset + page.items.length;

  let body;
  if (page.items.length === 0) {
    if (page.total > 0) {
      body = (
        <EmptyState
          icon={SearchX}
          title="Página sem resultados"
          description="O deslocamento solicitado está além do total de entradas."
          action={
            <Button variant="outline" size="sm" onClick={() => onOffset(0)}>
              Voltar à primeira página
            </Button>
          }
        />
      );
    } else if (filtered) {
      body = (
        <EmptyState
          icon={SearchX}
          title="Nenhuma sessão corresponde aos filtros"
          description="Altere ou limpe os filtros para ver outras entradas."
          action={
            <Button variant="outline" size="sm" onClick={onClear}>
              Limpar filtros
            </Button>
          }
        />
      );
    } else {
      body = <EmptyState icon={FolderOpen} title="Nenhuma sessão no catálogo" description="A raiz de sessões autorizada não contém entradas." />;
    }
  } else {
    body = <SessionsTable items={page.items} />;
  }

  return (
    <SectionCard title="Resultados" contentClassName="gap-3">
      {page.catalog_truncated ? (
        <Notice tone="warning" title="Catálogo truncado">
          O servidor inspecionou somente parte das entradas da raiz (limite de catálogo); totais e páginas não cobrem as demais.
        </Notice>
      ) : null}
      <p role="status" aria-live="polite" className="text-sm text-muted-foreground">
        {page.items.length > 0
          ? `Exibindo ${formatInteger(first)}–${formatInteger(last)} de ${formatInteger(page.total)} entradas`
          : `Nenhuma entrada exibida de ${formatInteger(page.total)}`}
      </p>
      {body}
      <nav aria-label="Paginação do catálogo" className="flex items-center justify-between gap-2">
        <Button variant="outline" size="sm" disabled={page.offset === 0} onClick={() => onOffset(Math.max(0, page.offset - page.limit))} aria-label="Página anterior">
          <ChevronLeft aria-hidden="true" />
          <span>Anterior</span>
        </Button>
        <Button variant="outline" size="sm" disabled={!page.has_more} onClick={() => onOffset(page.offset + page.limit)} aria-label="Próxima página">
          <span>Próxima</span>
          <ChevronRight aria-hidden="true" />
        </Button>
      </nav>
    </SectionCard>
  );
}

function SessionsTable({ items }: { items: SessionItem[] }) {
  return (
    <Table aria-label="Sessões do catálogo (tabela)" className="min-w-[52rem]">
      <TableCaption>Sessões do catálogo, na ordem do servidor.</TableCaption>
      <TableHeader>
        <TableRow>
          <TableHead>Sessão</TableHead>
          <TableHead>Estado</TableHead>
          <TableHead>Esquema</TableHead>
          <TableHead>Criada em</TableHead>
          <TableHead>Motivo de parada</TableHead>
          <TableHead>Relatório</TableHead>
          <TableHead>Visões</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {items.map((item) => (
          <SessionRow key={item.session_id} item={item} />
        ))}
      </TableBody>
    </Table>
  );
}

function SessionRow({ item }: { item: SessionItem }) {
  const linkable = isSessionId(item.session_id);
  const valid = item.status === "valid";
  const short = linkable ? shortSessionId(item.session_id) : "";
  return (
    <TableRow>
      <TableCell className="font-mono text-xs whitespace-nowrap">
        {linkable ? (
          <Link to={`/sessions/${item.session_id}`} className={LINK_CLASS}>
            {item.session_id}
          </Link>
        ) : (
          formatText(item.session_id)
        )}
      </TableCell>
      <TableCell>
        <div className="flex flex-col items-start gap-1">
          <StatusBadge kind="state" value={valid ? item.state : "invalid"} />
          {!valid ? <span className="max-w-56 text-xs break-words text-muted-foreground">{formatText(item.error) ?? "motivo não informado"}</span> : null}
        </div>
      </TableCell>
      <TableCell>
        <NullableValue value={item.manifest_schema_version} format={(version) => `v${version}`} />
      </TableCell>
      <TableCell className="whitespace-nowrap">
        <NullableValue value={item.created_at} format={formatTimestamp} />
      </TableCell>
      <TableCell>
        <NullableValue value={item.stop_reason} />
      </TableCell>
      <TableCell>
        {item.report_pair_status === null ? <NullableValue value={null} /> : <StatusBadge kind="pair" value={item.report_pair_status} />}
      </TableCell>
      <TableCell>
        {linkable && valid ? (
          <ul className="flex flex-col gap-0.5 text-sm whitespace-nowrap">
            <li>
              <Link to={`/integrity/${item.session_id}`} className={LINK_CLASS} aria-label={`Integridade da sessão ${short}`}>
                Integridade
              </Link>
            </li>
            <li>
              <Link to={`/resources/${item.session_id}`} className={LINK_CLASS} aria-label={`Recursos da sessão ${short}`}>
                Recursos
              </Link>
            </li>
            <li>
              <Link to={`/playback/${item.session_id}`} className={LINK_CLASS} aria-label={`Reprodução da sessão ${short}`}>
                Reprodução
              </Link>
            </li>
          </ul>
        ) : linkable ? (
          <span className="text-xs text-muted-foreground">Somente detalhes</span>
        ) : (
          <NullableValue value={null} reason="identificador fora do padrão UUID v4" />
        )}
      </TableCell>
    </TableRow>
  );
}
