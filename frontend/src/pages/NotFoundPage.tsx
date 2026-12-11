import { NotFoundState } from "@/components/domain/RoutePlaceholder";
import { PageHeader } from "@/components/layout/PageHeader";

/** Rota fora da allowlist em navegação interna do cliente; o servidor responde 404 JSON a esses caminhos. */
export function NotFoundPage() {
  return (
    <>
      <PageHeader title="Página não encontrada" description="O endereço solicitado não corresponde a nenhuma página do dashboard." />
      <NotFoundState />
    </>
  );
}
