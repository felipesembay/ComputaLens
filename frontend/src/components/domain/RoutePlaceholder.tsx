import { FileQuestion } from "lucide-react";
import { Link } from "react-router-dom";

import { buttonVariants } from "@/components/ui/button";

import { EmptyState } from "./EmptyState";

/** Rota fora da allowlist (navegação interna do cliente): orienta de volta à visão geral, sem consultar a API. */
export function NotFoundState() {
  return (
    <EmptyState
      icon={FileQuestion}
      title="Endereço sem página correspondente"
      description="Use a navegação principal para escolher uma seção do dashboard."
      action={
        <Link to="/" className={buttonVariants({ variant: "outline", size: "sm" })}>
          Ir para a visão geral
        </Link>
      }
    />
  );
}
