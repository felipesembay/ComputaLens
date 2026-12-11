import { getAbout, getHealth } from "@/api/endpoints";
import type { About, Health } from "@/api/types";
import { FieldList } from "@/components/domain/FieldList";
import { NullableValue } from "@/components/domain/NullableValue";
import { QueryView, RefreshButton } from "@/components/domain/QueryView";
import { SectionCard } from "@/components/domain/SectionCard";
import { PageHeader } from "@/components/layout/PageHeader";
import { Table, TableBody, TableCaption, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { useQuery, type QueryState } from "@/hooks/useQuery";

export function AboutPage() {
  const about = useQuery((signal) => getAbout(signal), []);
  const health = useQuery((signal) => getHealth(signal), []);
  const reload = () => {
    about.reload();
    health.reload();
  };
  return (
    <>
      <PageHeader
        title="Sobre"
        description="Versão, esquemas, limites e limitações informados pela instância local em execução; nenhuma garantia adicional é declarada."
        actions={<RefreshButton onClick={reload} />}
      />
      <QueryView query={about} loadingLabel="Carregando informações da instância…" rows={6}>
        {(data) => <AboutContent about={data} health={health} />}
      </QueryView>
    </>
  );
}

function HealthStatus({ health }: { health: QueryState<Health> }) {
  if (health.status === "success" && health.data) return <span>{health.data.status}</span>;
  if (health.status === "error") return <NullableValue value={null} reason="falha ao consultar /api/v1/health" />;
  return <span className="text-muted-foreground">Consultando…</span>;
}

function AboutContent({ about, health }: { about: About; health: QueryState<Health> }) {
  const schemas: Array<[string, string]> = [
    ["manifest", about.schemas.manifest.join(", ")],
    ["quality", String(about.schemas.quality)],
    ["resources", String(about.schemas.resources)],
    ["report", String(about.schemas.report)],
  ];
  return (
    <>
      <SectionCard title="Versão e ambiente">
        <dl className="grid grid-cols-1 gap-3 text-sm sm:grid-cols-2 xl:grid-cols-3">
          <div className="flex flex-col gap-0.5">
            <dt className="text-xs text-muted-foreground">Versão do ComputaLens</dt>
            <dd className="font-mono">{about.version}</dd>
          </div>
          <div className="flex flex-col gap-0.5">
            <dt className="text-xs text-muted-foreground">Python do servidor</dt>
            <dd className="font-mono">{about.python}</dd>
          </div>
          <div className="flex flex-col gap-0.5">
            <dt className="text-xs text-muted-foreground">Servidor local</dt>
            <dd>
              <HealthStatus health={health} />
            </dd>
          </div>
          <div className="flex flex-col gap-0.5">
            <dt className="text-xs text-muted-foreground">Somente leitura</dt>
            <dd>
              Sim <code className="font-mono text-xs text-muted-foreground">{`(read_only: ${String(about.read_only)})`}</code>
            </dd>
          </div>
          <div className="flex flex-col gap-0.5">
            <dt className="text-xs text-muted-foreground">Avaliação experimental</dt>
            <dd>
              Não avaliado <code className="font-mono text-xs text-muted-foreground">{`experimental_evaluation: ${about.experimental_evaluation}`}</code>
            </dd>
          </div>
        </dl>
      </SectionCard>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <SectionCard title="Esquemas" description="Versões de esquema que esta instância lê.">
          <Table aria-label="Esquemas suportados (tabela)">
            <TableCaption>Esquemas suportados por artefato.</TableCaption>
            <TableHeader>
              <TableRow>
                <TableHead>Artefato</TableHead>
                <TableHead>Versões</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {schemas.map(([name, versions]) => (
                <TableRow key={name}>
                  <TableHead scope="row" className="font-mono text-xs tracking-normal normal-case">
                    {name}
                  </TableHead>
                  <TableCell>{versions}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </SectionCard>

        <SectionCard title="Limites" description="Categorias distintas de limite: bytes lidos por arquivo, entradas inspecionadas, tamanho da resposta e paginação.">
          <h3 className="text-sm font-semibold">Leitura por arquivo</h3>
          <FieldList data={{ ...about.limits.read_limits }} />
          <h3 className="text-sm font-semibold">Catálogo</h3>
          <FieldList data={{ ...about.limits.catalog_limits }} />
          <h3 className="text-sm font-semibold">Resposta</h3>
          <FieldList data={{ ...about.limits.response_limits }} />
          <h3 className="text-sm font-semibold">Paginação</h3>
          <FieldList data={{ ...about.limits.pagination }} />
        </SectionCard>
      </div>

      <SectionCard title="Limitações conhecidas" description="Limitações declaradas pela instância local.">
        <TextList items={about.known_limitations} empty="Nenhuma limitação informada." />
      </SectionCard>
      <SectionCard title="Advertências" description="Advertências gerais declaradas pela instância local.">
        <TextList items={about.warnings_and_limitations} empty="Nenhuma advertência informada." />
      </SectionCard>
    </>
  );
}

function TextList({ items, empty }: { items: string[]; empty: string }) {
  if (items.length === 0) return <p className="text-sm text-muted-foreground">{empty}</p>;
  return (
    <ul className="list-disc space-y-1.5 pl-5 text-sm">
      {items.map((item, index) => (
        <li key={index} className="break-words">
          {item}
        </li>
      ))}
    </ul>
  );
}
