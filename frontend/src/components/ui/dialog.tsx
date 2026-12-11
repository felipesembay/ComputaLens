import * as DialogPrimitive from "@radix-ui/react-dialog";
import { cva, type VariantProps } from "class-variance-authority";
import { X } from "lucide-react";
import type { ComponentProps } from "react";

import { cn } from "@/lib/utils";

/** Diálogo modal (Radix): foco preso, Esc fecha, foco devolvido ao gatilho, fundo inerte para tecnologias assistivas. */
export const Dialog = DialogPrimitive.Root;
export const DialogTrigger = DialogPrimitive.Trigger;
export const DialogClose = DialogPrimitive.Close;

const contentVariants = cva(
  "fixed z-50 flex flex-col gap-4 border border-border bg-surface text-foreground shadow-lg focus-visible:outline-none",
  {
    variants: {
      side: {
        center:
          "top-1/2 left-1/2 w-[calc(100%-2rem)] max-w-lg -translate-x-1/2 -translate-y-1/2 rounded-lg p-6 data-[state=open]:animate-scale-in",
        left: "inset-y-0 left-0 h-full w-[min(20rem,85vw)] border-y-0 border-l-0 p-4 data-[state=open]:animate-slide-in-left",
      },
    },
    defaultVariants: { side: "center" },
  },
);

export function DialogContent({
  className,
  children,
  side,
  closeLabel = "Fechar",
  ...props
}: ComponentProps<typeof DialogPrimitive.Content> & VariantProps<typeof contentVariants> & { closeLabel?: string }) {
  return (
    <DialogPrimitive.Portal>
      {/*
        Fundo próprio em vez de DialogPrimitive.Overlay: o Overlay monta react-remove-scroll, que insere um <style> em
        tempo de execução, bloqueado pela CSP (style-src 'self'). A rolagem é travada por regra estática em
        styles/index.css; foco preso, Esc, clique fora e fundo inerte continuam a cargo do Content.
      */}
      <div
        aria-hidden="true"
        data-dialog-overlay=""
        data-state="open"
        className="fixed inset-0 z-50 bg-black/60 data-[state=open]:animate-fade-in"
        style={{ pointerEvents: "auto" }}
      />
      <DialogPrimitive.Content className={cn(contentVariants({ side }), className)} {...props}>
        {children}
        <DialogPrimitive.Close
          className="absolute top-3 right-3 inline-flex size-8 items-center justify-center rounded-md text-muted-foreground hover:bg-surface-muted hover:text-foreground focus-visible:outline-2 focus-visible:outline-ring"
          aria-label={closeLabel}
        >
          <X aria-hidden="true" className="size-4" />
        </DialogPrimitive.Close>
      </DialogPrimitive.Content>
    </DialogPrimitive.Portal>
  );
}

export function DialogTitle({ className, ...props }: ComponentProps<typeof DialogPrimitive.Title>) {
  return <DialogPrimitive.Title className={cn("pr-8 text-base font-semibold", className)} {...props} />;
}

export function DialogDescription({ className, ...props }: ComponentProps<typeof DialogPrimitive.Description>) {
  return <DialogPrimitive.Description className={cn("text-sm text-muted-foreground", className)} {...props} />;
}
