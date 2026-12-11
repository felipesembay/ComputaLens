import { Menu } from "lucide-react";
import { useRef, useState } from "react";

import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogDescription, DialogTitle, DialogTrigger } from "@/components/ui/dialog";

import { Brand } from "./Brand";
import { NavList } from "./NavList";

/**
 * Navegação em telas estreitas: gaveta modal (foco preso, Esc fecha). Após escolher uma seção, a gaveta fecha e o
 * foco segue para o conteúdo principal; ao fechar sem navegar, volta ao botão do menu.
 */
export function MobileNav() {
  const [open, setOpen] = useState(false);
  const navigated = useRef(false);

  const onNavigate = () => {
    navigated.current = true;
    setOpen(false);
  };

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button variant="ghost" size="icon" className="lg:hidden" aria-label="Abrir menu de navegação">
          <Menu aria-hidden="true" />
        </Button>
      </DialogTrigger>
      <DialogContent
        side="left"
        closeLabel="Fechar menu de navegação"
        onCloseAutoFocus={(event) => {
          if (navigated.current) event.preventDefault();
          navigated.current = false;
        }}
      >
        <DialogTitle className="sr-only">Menu de navegação</DialogTitle>
        <DialogDescription className="sr-only">Escolha uma seção do dashboard local.</DialogDescription>
        <Brand onNavigate={onNavigate} className="pr-10" />
        <NavList onNavigate={onNavigate} />
      </DialogContent>
    </Dialog>
  );
}
