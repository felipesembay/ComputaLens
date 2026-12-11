# NeuroPilot — Consolidação do CP-5H

**Veredito intermediário CP-5H: INCOMPLETE.** O [estado final auditado](#estado-final-do-cp-5h) está registrado ao fim deste documento. A consolidação reúne a inspeção direta do material disponível e os resultados intermediários relatados pelo Sonnet. A execução original do CP-5 no sandbox permanece **INCOMPLETE** e a execução nativa anterior às correções permanece **FAILED**. A autorização está em [I5B_AUTHORIZATION.md](I5B_AUTHORIZATION.md#autorização-humana-posterior--cp-5h-do-i5b-hardening-da-interface-administrativa-2026-12-11).

| Achado | Evidência verificada nesta consolidação | Correção ou diagnóstico registrado |
| --- | --- | --- |
| CP5-F01 | Os seis erros CSP do CP-5 nativo registram o mesmo hash. A função `getStyles` da dependência instalada `react-remove-scroll-bar`, avaliada isoladamente com espaçamentos zero, modo `margin`, posição relativa e `!important`, produziu SHA-256 Base64 `nzTgYzXYDNe6BAHiiI7NNlfK8n/auuOAhh2t92YvuXo=`, idêntico ao do console. A cadeia `DialogOverlay → RemoveScroll → RemoveScrollBar` está no código instalado. | O diálogo atual usa fundo próprio e uma regra estática `html:has([data-dialog-overlay])` em `globals.css` para bloquear a rolagem. O conteúdo continua usando Radix Dialog. A confirmação em Chrome sobre o build final permanece pendente. |
| CP5-F02 | Os seis anexos axe do CP-5 nativo identificam `label-content-name-mismatch` no link desktop de identidade visual. No código atual, o link com texto visível deriva o nome do conteúdo. A variante compacta conserva o nome explícito. | Há dois testes de regressão para as variantes. A reprodução independente dos resultados pós-correção permanece pendente. |
| CP5-F03 | Nos anexos do CP-5 nativo, os três erros de console além dos seis de CSP correspondem ao erro de rede induzido (`ERR_FAILED`), à resposta sintética 503 e à navegação para a rota inexistente (404). | A classificação decorre dos cenários e dos eventos capturados. O E2E atual continua registrando mensagens de console. A execução final deve verificar se toda mensagem de erro restante tem essa origem esperada. |

A comparação com o snapshot do CP-5 anterior ao hardening identificou quatro arquivos existentes alterados pelo Sonnet (`Brand.tsx`, `dialog.tsx`, `globals.css` e `dashboard.spec.ts)) e a nova suíte `frontend/tests/components/hardening.test.tsx`. A inspeção constatou quatro casos unitários novos, dois do diálogo e dois do nome acessível, e um caso E2E novo que exercita a trava de rolagem, ausência de elementos `style`, axe-core, fechamento pelo fundo e retorno de foco. A consolidação não executou essas suítes. Os hashes dos arquivos preexistentes de backend, dos testes Python e dos requisitos conferiram com o snapshot. `package.json` e lockfile conferiram com os hashes aprovados. HEAD `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`, versão 0.5.0 e stage vazio verificados.

## Execuções e proveniência

- **Relatado pelo Sonnet:** frontend GREEN 480/480 e Playwright GREEN intermediário 32/32. As contagens são compatíveis com a inspeção dos casos adicionados. Não foi encontrado, nos registros do CP-5 consultados, log ou JSON pós-correção que confirme esses resultados. Os JSON disponíveis registram o CP-5 anterior ao hardening. Não há evidência suficiente para confirmar a cronologia RED → GREEN → REFACTOR ou emitir um veredito final.
- **Verificado nesta retomada:** correspondência do hash CSP, correções presentes no código, classificação dos três erros esperados e preservação dos arquivos protegidos comparados. Nenhuma execução de frontend, navegador, build ou pytest foi feita nesta retomada.

## Verificações finais no terminal nativo

Executar a partir da raiz, com as dependências e o Chrome existentes. Guardar as saídas literais e o diretório de evidências usado no Playwright.

```bash
cd frontend
npm --offline --ignore-scripts run typecheck
npm --offline --ignore-scripts test
npm --offline --ignore-scripts run build
node scripts/inspect-dist.mjs
node scripts/inspect-dist.test.mjs
NEUROPILOT_E2E_OUTPUT="$(mktemp -d /tmp/neuropilot-cp5h-native.XXXXXX)" npm --offline --ignore-scripts run test:e2e
cd ..
git diff --check HEAD
git diff --cached --exit-code --name-only
git rev-parse HEAD
sha256sum frontend/package.json frontend/package-lock.json
```

Registrar 480 casos frontend e 32 Playwright, com preservação dos 476 e 31 preexistentes, e verificar os 13 casos do classificador. Conferir no JSON final os casos de menu móvel e identidade visual, os 13 cenários axe-core em navegador previstos pelos testes atuais, a ausência de violações CSP e exceções JS observadas e as contagens separadas de tentativas, bloqueios e conclusões externas. Conferir a origem de cada erro de console e a integridade das fixtures pela verificação do fixture E2E. A evidência nativa anterior de 1037 testes Python continua atribuída ao operador do CP-5. A autorização vigente do CP-5H especifica as suítes frontend e navegador e a preservação do backend, conferida aqui por hashes.

Aguardar os resultados finais e decisão humana. Auditoria e encerramento do I5b permanecem fora desta etapa.

## Estado final do CP-5H

**PASSED**, conforme auditoria independente **APPROVED** e aceite humano para o CLOSE documental do I5b. Os resultados GREEN intermediários e a cronologia TDD parcial permanecem registrados nas seções acima.

O auditor reproduziu diretamente **1.530 testes**: Python **1.037/1.037**, frontend **480/480** e classificador **13/13**. O operador executou **32/32 Playwright** em Chrome, em 14,006 s, com artefatos inspecionados pelo auditor. O executável Chrome estava indisponível no sandbox da auditoria. **Total acumulado: 1.562 aprovações**, sem duplicação dos cenários axe-core. Typecheck, inspeção estática e reprodutibilidade de quatro artefatos foram verificados pelo auditor.

A evidência nativa pós-hardening foi registrada em `/tmp/neuropilot-cp5h-native.KJeAcv/results.json`. O auditor confirmou CP5-F01 resolvido com a CSP preservada, CP5-F02 resolvido nos cenários axe-core e CP5-F03 confirmado como três mensagens induzidas pelos testes. Nenhum evento CSP, exceção JavaScript ou requisição externa tentada, bloqueada ou concluída foi observado no contexto instrumentado. Os 13 cenários axe-core em Chrome não detectaram violações no escopo exercitado. Reprodução efetiva, leitor de tela, zoom nativo e inspeção abrangente de contraste continuam sem validação integral. A cobertura não sustenta uma declaração integral de conformidade WCAG. Consulte as [limitações e decisões de encerramento](I5B_IMPLEMENTATION_REPORT.md#estado-vigente--close-documental-do-i5b) e a [auditoria](I5B_AUDIT.md).
