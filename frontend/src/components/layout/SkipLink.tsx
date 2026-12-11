export const MAIN_CONTENT_ID = "conteudo-principal";

/** Primeiro elemento focalizável: salta a navegação e leva ao conteúdo principal. */
export function SkipLink() {
  return (
    <a
      href={`#${MAIN_CONTENT_ID}`}
      className="sr-only rounded-md bg-primary-solid px-4 py-2 text-sm font-medium text-primary-foreground focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-[60]"
    >
      Pular para o conteúdo principal
    </a>
  );
}
