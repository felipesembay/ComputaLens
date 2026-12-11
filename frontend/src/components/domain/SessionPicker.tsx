import { FolderOpen } from "lucide-react";
import { useId, useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";

import { getSessions } from "@/api/endpoints";
import type { SessionItem, SessionPage } from "@/api/types";
import { Button, buttonVariants } from "@/components/ui/button";
import { useQuery } from "@/hooks/useQuery";
import { formatInteger } from "@/lib/format";
import { MAX_LIMIT, isSessionId } from "@/lib/guards";

import { EmptyState } from "./EmptyState";
import { QueryView, RefreshButton } from "./QueryView";
import { SectionCard } from "./SectionCard";
import { statusLabel } from "./StatusBadge";

/** Primeira página do catálogo, no tamanho máximo aceito pela API (sem filtros e sem paginação adicional). */
const PICKER_QUERY = { state: null, reportStatus: null, search: "", limit: MAX_LIMIT, offset: 0 } as const;

function optionLabel(item: SessionItem): string {
  const schema = item.manifest_schema_version === null ? "esquema —" : `v${item.manifest_schema_version}`;
  return `${item.session_id} · ${statusLabel("state", item.state)} · ${schema} · relatório: ${statusLabel("pair", item.report_pair_status)}`;
}

/**
 * Escolha de sessão para as visões de integridade, recursos e reprodução: `<select>` nativo com as sessões de
 * manifesto válido da primeira página do catálogo (ordem do servidor) e botão explícito "Abrir".
 */
export function SessionPicker({ basePath, purpose }: { basePath: string; purpose: string }) {
  const query = useQuery((signal) => getSessions(PICKER_QUERY, signal), []);
  return (
    <SectionCard title="Escolher sessão" description={purpose} actions={<RefreshButton onClick={query.reload} />}>
      <QueryView query={query} loadingLabel="Carregando sessões…">
        {(page) => <PickerForm page={page} basePath={basePath} />}
      </QueryView>
    </SectionCard>
  );
}

function PickerForm({ page, basePath }: { page: SessionPage; basePath: string }) {
  const navigate = useNavigate();
  const selectId = useId();
  const options = page.items.filter((item) => item.status === "valid" && isSessionId(item.session_id));
  const [selected, setSelected] = useState("");

  if (options.length === 0) {
    return (
      <EmptyState
        icon={FolderOpen}
        headingLevel="h3"
        title="Nenhuma sessão disponível"
        description="O catálogo não contém sessões com manifesto válido nesta página."
        action={
          <Link to="/files" className={buttonVariants({ variant: "outline", size: "sm" })}>
            Abrir o catálogo de sessões
          </Link>
        }
      />
    );
  }

  const value = options.some((item) => item.session_id === selected) ? selected : options[0]!.session_id;
  const onSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (isSessionId(value)) navigate(`${basePath}/${value}`);
  };

  return (
    <form onSubmit={onSubmit} className="flex flex-col gap-3">
      <div className="flex flex-col gap-1.5">
        <label htmlFor={selectId} className="text-sm font-medium">
          Sessão
        </label>
        <div className="flex flex-col gap-2 sm:flex-row">
          <select
            id={selectId}
            value={value}
            onChange={(event) => setSelected(event.target.value)}
            className="h-9 w-full min-w-0 rounded-md border border-input bg-surface px-2 font-mono text-xs text-foreground focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-ring sm:text-sm"
          >
            {options.map((item) => (
              <option key={item.session_id} value={item.session_id}>
                {optionLabel(item)}
              </option>
            ))}
          </select>
          <Button type="submit" className="sm:w-auto">
            Abrir
          </Button>
        </div>
      </div>
      {page.has_more ? (
        <p className="text-sm text-muted-foreground">
          {`Lista limitada às primeiras ${formatInteger(page.limit)} de ${formatInteger(page.total)} entradas do catálogo, na ordem lexicográfica do servidor. `}
          <Link to="/files" className="rounded-sm text-link underline focus-visible:outline-2 focus-visible:outline-ring">
            Abrir o catálogo de sessões
          </Link>
        </p>
      ) : (
        <p className="text-sm text-muted-foreground">Somente sessões com manifesto válido são listadas, na ordem lexicográfica do servidor.</p>
      )}
    </form>
  );
}
