import { Component, type ErrorInfo, type ReactNode } from "react";

import { Button } from "@/components/ui/button";

interface State {
  failed: boolean;
}

/** Evita tela branca diante de erro de renderização; nenhum detalhe interno (mensagem, pilha, caminho) é exibido. */
export class ErrorBoundary extends Component<{ children: ReactNode }, State> {
  override state: State = { failed: false };

  static getDerivedStateFromError(): State {
    return { failed: true };
  }

  override componentDidCatch(_error: Error, _info: ErrorInfo): void {
    // Sem telemetria nem envio externo: o erro fica apenas no console do navegador local.
  }

  override render(): ReactNode {
    if (!this.state.failed) return this.props.children;
    return (
      <div role="alert" className="mx-auto flex max-w-lg flex-col items-start gap-3 px-6 py-16">
        <p className="text-base font-semibold">A interface encontrou um erro inesperado.</p>
        <p className="text-sm text-muted-foreground">Nenhum dado foi alterado. Recarregue a página para tentar novamente.</p>
        <Button variant="outline" onClick={() => window.location.reload()}>
          Recarregar
        </Button>
      </div>
    );
  }
}
