# NeuroPilot — Autorização exclusiva do CP-0 do I5b

- **Proveniência:** autorização fornecida pelo operador humano nesta conversa em 2026-12-11, registrada pelo Codex antes das verificações do CP-0. Este registro consolida o escopo autorizado; não constitui autorização dos checkpoints seguintes.
- **Plano definitivo:** [I5B_PLAN.md](I5B_PLAN.md), especialmente seções 12 (`CP-0`) e 15 (arquivos protegidos).
- **Referências:** [AGENTS.md](../AGENTS.md) e [auditoria final do I5a/I5a.1](I5A_FINAL_AUDIT.md).

## Escopo aprovado

Executar exclusivamente o **CP-0**: confirmar baseline Git, ambiente Python, disponibilidade e versões de Node.js/npm/navegadores, integridade dos arquivos protegidos e reprodução da suíte Python existente. Persistir evidências progressivamente em [I5B_IMPLEMENTATION_REPORT.md](I5B_IMPLEMENTATION_REPORT.md), iniciado antes das verificações.

**CP-1A e todos os checkpoints posteriores permanecem não autorizados.** A aprovação do planejamento não autoriza resolução ou instalação de dependências. Encerrar após o relatório do CP-0 e aguardar autorização humana específica para CP-1A.

## Baseline esperada — referências históricas fornecidas pelo operador

- Branch `main`; HEAD `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`.
- Versão da aplicação `0.5.0`, sem alterar `__init__.py`.
- I5a/I5a.1 auditado (`APPROVED`) e versionado.
- 921 testes Python anteriormente aprovados; `experimental_evaluation = not_evaluated`.
- Node.js anteriormente observado `v22.18.0`; npm `10.9.3`.
- `docs/I5B_PLAN_draft.md` e `docs/I5B_PLAN.md` são arquivos documentais novos esperados, ainda não versionados.

Essas referências não são resultados desta execução. Distinguir alinhamento com `origin/main` local de confirmação direta do servidor remoto; não executar fetch.

## Verificações autorizadas e obrigatórias

```bash
pwd
git status --short
git branch --show-current
git log -1 --oneline
git rev-parse HEAD
git rev-list --left-right --count main...origin/main
git diff --check HEAD
neuropilot/bin/python --version
neuropilot/bin/python -m pip --version
neuropilot/bin/python -m pip check
neuropilot/bin/python -m pip list --format=json
command -v node
node --version
command -v npm
npm --version
command -v google-chrome
google-chrome --version
command -v firefox
firefox --version
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider
```

Conferir ausência de alterações inesperadas, stage vazio, versão da aplicação e integridade de `requirements.txt` e `requirements-dashboard.txt` contra o HEAD. Registrar saídas, códigos de retorno, duração e quantidade de testes. O plano também exige `git status --short --untracked-files=all` e `git diff --check`.

Persistir tabela SHA-256 dos arquivos protegidos para os checkpoints posteriores: ambos os requisitos, `__init__.py`, módulos I1–I4b, módulos existentes do dashboard e CLI, todos os testes Python existentes, auditorias históricas, planejamentos original e definitivo do I5b. Preservar também os demais documentos históricos, configurações públicas e diretórios históricos vazios `src/controller/` e `src/dataset/`.

## Critérios, interrupção e limites da evidência

Aceitação: baseline correspondente, ausência de alterações inesperadas, versão `0.5.0`, dependências preservadas, `pip check` sem conflitos, **921 testes aprovados**, ambiente frontend e navegadores identificados, hashes e evidências completos.

Interromper em HEAD divergente, falha/contagem diferente na suíte, dependências quebradas, launcher indisponível ou alteração inesperada em arquivos protegidos. Existe histórico de travamento do Codex em `test_dashboard_api.py::test_health`, com causa não confirmada. Se reaparecer: registrar comando e estágio, classificar **INCOMPLETE**, não modificar código/testes, não enfraquecer asserções nem desabilitar testes e aguardar decisão humana. Não atribuir conclusivamente a causa ao sandbox, asyncio ou AnyIO.

## Arquivos autorizados e restrições

Criação exclusiva de:

- `docs/I5B_AUTHORIZATION.md`;
- `docs/I5B_IMPLEMENTATION_REPORT.md`.

Nenhum outro arquivo pode ser criado ou modificado intencionalmente. Não iniciar CP-1A; não consultar registro npm, resolver dependências ou executar `npm view`, `npm install`, `npm ci`, `npx` ou equivalentes. Não criar `frontend/` ou `package.json`. Não modificar código, testes, dependências, versão ou sistema operacional. Não acessar dados privados, gravações, credenciais ou configurações privadas. Não executar captura, sensores, FFmpeg/FFprobe nem introduzir análises de gravação, treinamento, controle ou navegação. Não iniciar I6. Não realizar stage, commit, fetch, pull ou push. Trabalhar no sandbox, sem solicitar acesso fora dele.

## Entrega e gate humano

Relatório final: veredito **PASSED**, **FAILED** ou **INCOMPLETE**; baseline observada; Python; Node.js/npm; navegadores; suíte; integridade; arquivos criados/modificados; desvios e bloqueios; evidências persistidas; recomendação sobre CP-1A. Encerrar e aguardar autorização humana específica, sem avançar automaticamente.

## Autorização humana posterior — CP-1A do I5b (2026-12-11)

O operador declarou o CP-0 encerrado como **PASSED** e autorizou exclusivamente **CP-1A: resolução, avaliação e proposta de dependências do frontend**, conforme a seção 12 do plano definitivo. Esta autorização posterior prevalece sobre a proibição de CP-1A nas seções históricas acima, que permanecem integrais. **CP-1B, CP-2 e I6 não estão autorizados.**

### Baseline aprovada pelo operador

`main`, HEAD `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`, aplicação `0.5.0`, Python `3.12.3`, Node.js `22.18.0`, npm `10.9.3`, Chrome `150.0.7871.186`, Firefox `157.0.1`, 921 testes aprovados pelo operador, 70 hashes protegidos e 122 pacotes Python preservados. Não reexecutar pytest neste checkpoint.

### Consultas e avaliação autorizadas

Consultar exclusivamente metadados públicos por `npm view` ou equivalentes somente leitura. Para cada candidato, verificar versão estável, engines, peerDependencies e peers opcionais, dependencies, licença declarada, depreciação e compatibilidade com Node 22.18.0/npm 10.9.3 e com a seleção proposta. Não presumir que latest seja a melhor escolha; não usar beta/RC/experimental sem justificativa explícita. Se o registro estiver bloqueado, registrar a limitação e solicitar autorização apropriada, sem contornar restrições de rede.

Avaliar React/React DOM (18 versus 19), TypeScript, Vite/plugin React, React Router DOM; Tailwind (3 versus 4) e integração com Vite; componentes mínimos shadcn/ui, Radix estritamente necessário, Lucide, utilitários de classes justificados, Recharts somente para estatísticas genéricas consolidadas; Vitest, Testing Library React/DOM/Jest DOM/User Event, ambiente DOM e Playwright condicionado ao Chrome existente. A lista não torna cada candidato obrigatório: justificar dependências diretas e eliminar redundâncias. Não introduzir bibliotecas de estado, cache ou requisições sem necessidade demonstrada.

### Persistência, entrega e gate

Acrescentar evidências progressivamente somente a `docs/I5B_AUTHORIZATION.md` e `docs/I5B_IMPLEMENTATION_REPORT.md`, preservando todos os bytes históricos. Entregar matriz pacote/versão exata/categoria/finalidade/compatibilidade/licença; escolhas, conflitos, alternativas descartadas, opcionais/adiadas, proposta **textual** de package.json e comandos **propostos, não executados**, para CP-1B; política de lockfile e build reprodutível; riscos e integridade protegida.

Distinguir inferência por metadados de compatibilidade comprovada por instalação/execução. Não declarar árvore transitiva validada sem resolução efetiva. **PASSED significa proposta pronta para avaliação humana; não valida instalação ou funcionamento.** Encerrar aguardando autorização humana específica para CP-1B e aprovação das versões exatas.

### Restrições permanentes deste checkpoint

Não executar `npm install`, `npm ci`, `npm exec`, `npx`, scripts de terceiros ou instalações globais; não criar package.json, package-lock.json ou frontend/; não instalar navegadores; não alterar sistema, código, testes, versão 0.5.0 ou dependências Python. Não acessar dados privados, gravações ou credenciais; não criar análises de gravações, séries temporais, treinamento, controle ou navegação. Não realizar stage, commit, fetch, pull ou push. Os demais arquivos, planos e históricos permanecem protegidos.

## Autorização humana posterior — CP-1B do I5b (2026-12-11)

**Operador: Felipe Sembay.** CP-1A aprovado; autorizada exclusivamente a execução de **CP-1B**, com 28 dependências diretas e package.json propostos no CP-1A, decisões D01–D05 e ajustes B01–B05. A autorização atual prevalece somente para este checkpoint sobre os gates históricos acima, preservados integralmente. CP-2 e todos os checkpoints posteriores, inclusive I6, permanecem não autorizados.

### Decisões aprovadas

- **D01:** manter exatamente as 12 dependências diretas de produção aprovadas.
- **D02:** manter exatamente as 16 dependências diretas de desenvolvimento aprovadas.
- **D03:** criar package.json exatamente conforme a proposta textual do CP-1A.
- **D04:** preservar Node.js 22.18.0 e npm 10.9.3.
- **D05:** Playwright condicionado ao Chrome existente, sem download de navegadores; configurar PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1.

Nenhuma dependência direta pode ser substituída, atualizada, removida ou acrescentada sem autorização humana.

### Subetapas e ajustes obrigatórios

1. **CP-1B.0 — pré-instalação:** confirmar main/HEAD c641e562f3e42ca2d0ca48f87420d1d9e6f5e274, NeuroPilot 0.5.0, Node/npm aprovados, 70 hashes protegidos, 122 pacotes Python, pip check, stage vazio e ausência de alterações inesperadas; persistir snapshot antes de prosseguir. Os 921 testes do CP-0 são evidência anterior.
2. **CP-1B.1 — resolução transitiva:** criar frontend/package.json aprovado e adicionar somente as seis exclusões frontend previstas no plano ao .gitignore, preservando as regras existentes. Gerar package-lock.json com --package-lock-only --ignore-scripts --strict-peer-deps --engine-strict --no-audit --no-fund, usando exclusivamente registro npm público e configurações sem exposição de credenciais. Não criar node_modules nesta subetapa.
3. **B01 — inspeção transitiva:** persistir quantidades de diretas, entradas do lockfile, transitivas, opcionais, plataformas, engines, conflitos de peers, depreciações e lifecycle scripts identificáveis; entradas do lockfile não equivalem a pacotes instaláveis nesta plataforma.
4. **B02 — integridade do lockfile:** conferir package.json, pins diretos, resolved/integrity aplicáveis, origens, referências Git/locais/registros inesperados. Não aceitar referências inesperadas nem declarar autenticidade absoluta pelos hashes.
5. **CP-1B.2 / B03 — auditoria:** executar npm --prefix frontend audit --package-lock-only --json; registrar retorno/disponibilidade, severidades, afetados e diretas/transitivas. Não executar audit fix. Interromper antes da instalação em vulnerabilidade alta/crítica, conflito ou ocorrência relevante para decisão humana. Serviço indisponível => INCOMPLETE e aguardar decisão; ausência de alertas não garante segurança.
6. **CP-1B.3 / B04 — instalação:** somente após satisfação das etapas anteriores, npm ci local em frontend com --ignore-scripts --strict-peer-deps --engine-strict --no-audit --no-fund e PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1. Registrar duração, retorno, avisos e quantidade instalada. Não habilitar scripts/rebuild automaticamente; se necessários, identificar pacote/versão/comando e parar para autorização específica. Sem --force, --legacy-peer-deps, downloads de navegador, pacotes globais ou sistema.
7. **CP-1B.4 — ambiente instalado:** conferir 28 diretas versus instaladas, npm ls, inválidas/ausentes, preservação do lockfile após ci, executáveis locais, carregamento básico de build/testes e componentes nativos verificáveis sem implementação. Não usar npx/npm exec que possam instalar. Build/testes frontend/Playwright efetivos permanecem reservados aos checkpoints posteriores.
8. **CP-1B.5 / B05 — Python:** inventário 122 idêntico, pip check, requisitos/código/testes/versionamento preservados; comparar 70 hashes, classificando o .gitignore como única diferença autorizada esperada. Executar PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider. Se ausência prolongada de progresso: preservar saída/tempo/retorno, INCOMPLETE, não corrigir/repetir indefinidamente; solicitar validação pelo operador no terminal nativo. Causa das interrupções anteriores não confirmada.

### Arquivos autorizados e restrições

Criar somente frontend/package.json, frontend/package-lock.json e frontend/node_modules/ como artefato local ignorado; modificar somente .gitignore (exclusões do plano), este documento e docs/I5B_IMPLEMENTATION_REPORT.md. Nenhum outro arquivo versionável, planejamento, backend, teste existente, dependência Python, Node/npm ou versão 0.5.0 pode mudar. Não implementar frontend/configurações/componentes/fixtures; não alterar sistema, acessar dados privados/gravações/credenciais, executar captura/sensores/FFmpeg/FFprobe ou criar análise de gravações, treinamento, controle ou navegação. Preservar experimental_evaluation = not_evaluated. Não realizar stage, commit, fetch, pull ou push.

### Encerramento

Emitir PASSED/FAILED/INCOMPLETE por subetapa e consolidado, sem aprovação integral com verificações obrigatórias pendentes. Relatar diretas aprovadas/instaladas, entradas resolvidas/instaladas, auditoria, SHA-256 do lock, scripts bloqueados, executáveis/nativos, Python/suíte/hashes, arquivos/desvios/evidências e recomendação sobre CP-2. Encerrar aguardando autorização humana específica para CP-2.

## Autorização humana posterior — CP-2 do I5b (2026-12-11)

**Proveniência:** texto fornecido pelo operador humano nesta conversa, extraído do registro da sessão sem redigitação; somente os níveis dos títulos foram rebaixados em dois para caber neste documento (espaços finais removidos). Registrado pelo Claude Code antes de qualquer alteração de código. Prevalece apenas para o CP-2 sobre os gates anteriores, preservados integralmente acima.

### NeuroPilot — Autorização CP-2 do I5b

#### 1. Autorização e objetivo

Está autorizada exclusivamente a implementação do CP-2 — integração estática do dashboard administrativo local, conforme o planejamento definitivo do I5b.

CP-0, CP-1A e CP-1B encontram-se encerrados como PASSED.

CP-3, CP-4, CP-5, AUDIT, CLOSE e I6 permanecem não autorizados.

#### 2. Progressive Disclosure

Leia inicialmente:

- AGENTS.md
- docs/I5B_PLAN.md
- docs/I5B_AUTHORIZATION.md
- Seção CP-1B e encerramento consolidado de docs/I5B_IMPLEMENTATION_REPORT.md

Consulte seletivamente:

- docs/I5A_FINAL_AUDIT.md
- src/neuropilot_local/dashboard_api.py
- src/neuropilot_local/dashboard_server.py
- src/neuropilot_local/cli.py
- Testes existentes pertinentes à integração.

Não carregue integralmente todos os documentos históricos sem necessidade.

O planejamento definitivo é a fonte de verdade. Caso exista conflito entre esta autorização e o plano, interrompa e solicite decisão humana.

#### 3. Baseline aprovada

- Branch: main.
- HEAD: c641e562f3e42ca2d0ca48f87420d1d9e6f5e274.
- NeuroPilot: 0.5.0.
- Python: 3.12.3.
- Node.js: 22.18.0.
- npm: 10.9.3.
- 921 testes Python aprovados pelo operador em 8.82s.
- 122 pacotes Python preservados.
- 28 dependências diretas frontend instaladas.
- Auditoria npm sem vulnerabilidades reportadas.
- Lifecycle scripts bloqueados.
- Nenhum navegador adicional instalado.

SHA-256 aprovado de frontend/package-lock.json:

b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a

A execução original do pytest pelo Codex no CP-1B permanece INCOMPLETE. A validação complementar do operador foi PASSED. A causa raiz da interrupção não foi confirmada.

#### 4. Persistência e verificação inicial

Antes de implementar:

- Acrescente a autorização específica do CP-2 a docs/I5B_AUTHORIZATION.md.
- Abra a seção CP-2 em docs/I5B_IMPLEMENTATION_REPORT.md.
- Preserve integralmente os registros anteriores.
- Confirme HEAD, versão, estado Git, dependências e lockfile.
- Registre hashes dos arquivos protegidos.
- Reproduza a baseline de 921 testes.

Comando:

PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider

Não avance diante de regressões ou divergências não autorizadas.

#### 5. Escopo de implementação

Implemente exclusivamente a integração estática genérica prevista no CP-2 do planejamento definitivo:

- Disponibilização opcional de artefatos estáticos locais.
- Configuração explícita do diretório estático.
- Preservação do comportamento existente quando o diretório não for informado.
- Suporte às rotas administrativas autorizadas pelo planejamento.
- Separação entre rotas da API e rotas da interface.
- Preservação dos contratos HTTP existentes.
- Preservação das restrições de acesso local.
- Política de segurança de conteúdo adequada ao tipo de resposta.
- Tratamento consistente de arquivos ausentes e erros.
- Preservação da natureza somente leitura do dashboard.

Não desenvolva as páginas React definitivas.

Utilize somente fixtures estáticas sintéticas e genéricas para validar a integração.

Não introduza novas funcionalidades de análise ou processamento de gravações.

#### 6. Metodologia TDD

##### RED

Crie testes específicos para os comportamentos autorizados no CP-2.

Demonstre falhas relacionadas às funcionalidades ainda não implementadas.

Preserve os 921 testes anteriores.

##### GREEN

Implemente a menor alteração necessária para satisfazer os novos testes e o planejamento aprovado.

##### REFACTOR

Revise duplicações, legibilidade, responsabilidades, tratamento de erros e manutenção dos contratos existentes.

Não amplie o escopo durante a refatoração.

Persista as evidências das três fases, incluindo comandos, resultados e limitações.

#### 7. Arquivos autorizados

Modificações localizadas, conforme o plano:

- src/neuropilot_local/dashboard_api.py
- src/neuropilot_local/dashboard_server.py
- src/neuropilot_local/cli.py
- docs/I5B_AUTHORIZATION.md
- docs/I5B_IMPLEMENTATION_REPORT.md

Criação:

- tests/test_dashboard_static.py

Caso o planejamento definitivo exija algum arquivo adicional indispensável ao CP-2, apresente a necessidade antes de modificá-lo.

Preserve os módulos de serviço, schemas, armazenamento, gravação, monitoramento, qualidade e relatórios.

Preserve todos os testes anteriores.

#### 8. Dependências congeladas

Não modifique:

- frontend/package.json
- frontend/package-lock.json
- requirements.txt
- requirements-dashboard.txt
- Inventário Python.
- Dependências Node.js instaladas.

Não execute npm install, npm ci, npm update, npm audit fix, npm rebuild ou instalação de navegadores.

Não habilite lifecycle scripts.

Não introduza novas dependências.

#### 9. Validação final

Execute:

- Novos testes específicos do CP-2.
- Suíte Python completa, com warnings tratados como erros.
- Comparação dos hashes protegidos.
- Verificação do SHA-256 do lockfile.
- pip check.
- Comparação do inventário Python.
- git diff --check HEAD.
- Verificação de arquivos modificados e stage.

Diferencie resultados observados diretamente de evidências históricas.

Não declare build React, acessibilidade ou Playwright validados neste checkpoint.

Caso a suíte Python seja interrompida sem resultado conclusivo, preserve a evidência como INCOMPLETE e solicite validação complementar. Não altere testes para contornar a interrupção.

#### 10. Restrições

- Não inicie CP-3 ou checkpoints posteriores.
- Não desenvolva páginas definitivas ou novas visualizações.
- Não acesse gravações reais, dados privados ou credenciais.
- Não execute captura, sensores, FFmpeg ou FFprobe.
- Não introduza treinamento, controle autônomo ou navegação.
- Não modifique o sistema operacional.
- Não altere a versão 0.5.0.
- Preserve experimental_evaluation = not_evaluated.
- Não realize stage, commit, fetch, pull ou push.

#### 11. Relatório final

Apresente:

1. Veredito: PASSED, FAILED ou INCOMPLETE.
2. Funcionalidades implementadas.
3. Arquivos criados e modificados.
4. Evidências RED, GREEN e REFACTOR.
5. Quantidade de testes anteriores preservados.
6. Quantidade de novos testes.
7. Resultado da suíte completa.
8. Integridade dos arquivos protegidos.
9. Preservação das dependências e do lockfile.
10. Decisões técnicas tomadas.
11. Desvios, limitações e débitos técnicos.
12. Evidências persistidas.
13. Recomendação para CP-3.

Encerre a execução e aguarde autorização humana específica para o próximo checkpoint.

## Autorização humana posterior — CP-3 do I5b (2026-12-11)

**Proveniência:** texto fornecido pelo operador humano nesta conversa, transcrito sem alteração de conteúdo; somente os níveis dos títulos foram rebaixados em dois para caber neste documento. Registrado pelo Claude Code antes de qualquer criação de arquivo frontend. Prevalece apenas para o CP-3 sobre os gates anteriores, preservados integralmente acima.

### NeuroPilot — Autorização CP-3 do I5b

#### 1. Objetivo

Implementar exclusivamente o CP-3 — Fundação UI/UX do dashboard administrativo local.

CP-0, CP-1A e CP-1B estão encerrados como PASSED.

CP-2 está encerrado como APPROVED WITH DOCUMENTED LIMITATIONS.

CP-4, CP-5, AUDIT, CLOSE e I6 permanecem não autorizados.

#### 2. Progressive Disclosure

Leia inicialmente:

- AGENTS.md
- docs/I5B_PLAN.md
- docs/I5B_AUTHORIZATION.md
- Seções CP-2 e encerramento arquitetural de docs/I5B_IMPLEMENTATION_REPORT.md
- frontend/package.json

Consulte seletivamente os contratos da API e os arquivos pertinentes à integração estática.

Não carregue todos os documentos históricos indiscriminadamente.

O planejamento definitivo é a fonte de verdade. Em caso de conflito, solicite decisão humana.

#### 3. Baseline

- Branch main.
- HEAD c641e562f3e42ca2d0ca48f87420d1d9e6f5e274.
- NeuroPilot 0.5.0.
- 1037 testes Python aprovados pelo implementador do CP-2.
- 921 testes anteriores e 116 novos testes.
- 122 pacotes Python.
- 28 dependências diretas frontend.
- Node.js 22.18.0.
- npm 10.9.3.

SHA-256 aprovado do lockfile:

b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a

Antes da implementação:

- Persista esta autorização em docs/I5B_AUTHORIZATION.md.
- Abra a seção CP-3 em docs/I5B_IMPLEMENTATION_REPORT.md.
- Verifique a baseline.
- Registre hashes dos arquivos protegidos.
- Preserve integralmente o histórico anterior.

#### 4. Identidade visual

Nome: NeuroPilot — Local Observability Studio.

Direção estética:

- Interface administrativa profissional.
- Visual contemporâneo, sóbrio e consistente.
- Hierarquia tipográfica clara.
- Densidade informacional equilibrada.
- Espaçamento e alinhamento sistemáticos.
- Sem excesso de gradientes, sombras ou elementos decorativos.
- Ícones Lucide consistentes.
- Fontes locais ou system fonts.
- Nenhum recurso externo.

Paleta escura de referência:

- Background: #0B1120
- Surface: #111827
- Primary: #6366F1
- Success: #22C55E
- Warning: #F59E0B
- Error: #EF4444

Crie tokens semânticos equivalentes para o tema claro.

Ajustes de tonalidade são permitidos para atender contraste e acessibilidade. Documente essas decisões.

#### 5. Fundação técnica

Utilize exclusivamente as dependências aprovadas no CP-1B.

Implemente, conforme o planejamento:

- React e TypeScript em modo estrito.
- Configuração Vite.
- Tailwind CSS.
- Componentes selecionados no padrão shadcn/ui, construídos localmente.
- Configuração Vitest e React Testing Library.
- Estrutura modular de diretórios.
- Design tokens e estilos globais.
- Roteamento administrativo.
- App shell reutilizável.
- Cliente HTTP genérico para os contratos existentes da API.
- Tratamento de erros e cancelamento de requisições.

Não utilize shadcn CLI nem geradores que instalem dependências.

Não introduza bibliotecas adicionais.

#### 6. Layout e navegação

Implemente:

- Sidebar desktop.
- Navegação responsiva para telas menores.
- Header.
- Breadcrumbs.
- Área principal de conteúdo.
- Seletor de tema claro, escuro e sistema.
- Indicação da rota ativa.
- Estados de foco visíveis.
- Navegação por teclado.
- Estrutura acessível de landmarks.

Prepare as rotas previstas no planejamento com placeholders administrativos mínimos.

Não implemente as páginas definitivas do CP-4.

Não invente métricas, relatórios ou resultados para preencher a interface.

Dados fictícios são permitidos exclusivamente em fixtures e testes.

#### 7. Componentes reutilizáveis

Implemente os componentes fundamentais necessários ao planejamento:

- Button.
- Card.
- Badge.
- Input.
- Select.
- Dialog.
- Tooltip.
- Skeleton.
- EmptyState.
- ErrorState.
- LoadingState.
- PageHeader.
- Componentes básicos de tabela.
- Formatação genérica de valores ausentes.

Valores ausentes devem permanecer distintos de zero.

Não implemente gráficos ou novas funcionalidades analíticas neste checkpoint.

#### 8. Acessibilidade

Adote WCAG 2.1 AA como objetivo de projeto, sem declarar conformidade integral antes das verificações necessárias.

Valide:

- Contraste.
- Navegação por teclado.
- Foco.
- Labels acessíveis.
- Estados de interação.
- Hierarquia semântica.
- Responsividade a partir de 360 px.
- Preferência por movimento reduzido.

Utilize testes automatizados com as dependências existentes, incluindo axe-core quando pertinente.

Diferencie resultados automatizados de verificações manuais.

#### 9. Integração estática

Preserve integralmente o backend do CP-2.

Configure o build conforme os contratos aprovados:

- Base /.
- Saída em frontend/dist.
- Artefatos públicos em assets/.
- Favicon local dentro de assets/.
- Sem scripts inline.
- Sem CDN ou serviços externos.
- Sem descoberta automática do diretório estático.

O diretório estático deve conter exclusivamente artefatos públicos de build, separado da raiz de sessões e sem vínculos com dados privados.

Preserve as limitações documentadas do CP-2.

Caso exista incompatibilidade entre o build e os contratos existentes, documente e solicite autorização antes de alterar o backend.

#### 10. TDD

Execute RED, GREEN e REFACTOR.

Crie testes para a fundação visual, componentes, navegação, temas, estados genéricos, acessibilidade e contratos administrativos pertinentes.

Utilize somente fixtures sintéticas genéricas.

Registre evidências de cada fase.

Não modifique testes Python anteriores.

#### 11. Validação

Execute, conforme aplicável:

- npm run typecheck.
- npm test.
- npm run build.
- Verificações automatizadas de acessibilidade.
- Inspeção dos artefatos gerados.
- Validação básica da interface estática com fixtures sintéticas.
- Verificações de compatibilidade com os contratos do CP-2.
- Suíte Python completa.

Comando Python:

PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider

Utilize exclusivamente executáveis locais.

Se uma validação em navegador for necessária, utilize somente o Chrome existente, dentro do escopo autorizado pelo planejamento. Não instale navegadores.

Não antecipe a suíte integrada completa do CP-5.

Não declare ausência de conexões externas em runtime apenas pela inspeção estática do bundle.

Não declare conformidade integral de acessibilidade ou segurança apenas por testes automatizados.

#### 12. Arquivos autorizados

Criação e modificação:

- Arquivos frontend estritamente necessários à fundação CP-3.
- Configurações frontend previstas no planejamento.
- Testes frontend correspondentes.
- docs/I5B_AUTHORIZATION.md.
- docs/I5B_IMPLEMENTATION_REPORT.md.

Artefatos de build e caches devem permanecer ignorados.

Preserve:

- Todo o backend Python.
- Todos os testes Python anteriores.
- frontend/package.json.
- frontend/package-lock.json.
- requirements.txt.
- requirements-dashboard.txt.
- Planejamentos e auditorias anteriores.

#### 13. Restrições

- Não implemente CP-4 ou checkpoints posteriores.
- Não introduza novas funcionalidades de análise de gravações.
- Não implemente séries temporais de gravações ou processamento de frames.
- Não acesse dados privados ou gravações reais.
- Não execute captura, sensores, FFmpeg ou FFprobe.
- Não introduza treinamento, controle autônomo ou navegação.
- Não instale dependências adicionais.
- Não execute npm install, npm ci, npm rebuild ou instalação de navegadores.
- Não altere o sistema operacional.
- Não altere a versão 0.5.0.
- Preserve experimental_evaluation = not_evaluated.
- Não realize stage, commit, fetch, pull ou push.

#### 14. Relatório final

Persista progressivamente as evidências e apresente:

1. Veredito PASSED, FAILED ou INCOMPLETE.
2. Estrutura frontend implementada.
3. Design System e decisões visuais.
4. Componentes reutilizáveis.
5. Evidências RED, GREEN e REFACTOR.
6. Testes frontend e Python, contabilizados separadamente.
7. Resultado do typecheck.
8. Resultado do build.
9. Evidências de acessibilidade.
10. Compatibilidade com a integração estática.
11. Integridade dos arquivos protegidos.
12. Preservação das dependências e lockfile.
13. Arquivos criados e modificados.
14. Desvios, limitações e débitos técnicos.
15. Recomendação para CP-4.

Encerre a execução e aguarde autorização humana específica para CP-4.

## Autorização humana posterior — CP-4 do I5b (2026-12-11)

**Proveniência:** texto fornecido pelo operador humano nesta conversa, transcrito sem alteração de conteúdo; somente os níveis dos títulos foram rebaixados em dois para caber neste documento. Registrado pelo Claude Code antes de qualquer alteração de arquivo frontend. Prevalece apenas para o CP-4 sobre os gates anteriores, preservados integralmente acima.

### NeuroPilot — Autorização CP-4 do I5b

#### 1. Objetivo

Implementar exclusivamente o CP-4 — Páginas administrativas do dashboard local, utilizando a fundação UI/UX concluída no CP-3 e os contratos existentes da API.

CP-0, CP-1A e CP-1B estão encerrados como PASSED.

CP-2 e CP-3 estão encerrados como APPROVED WITH DOCUMENTED LIMITATIONS.

CP-5, AUDIT, CLOSE e I6 permanecem não autorizados.

#### 2. Progressive Disclosure

Leia inicialmente:

- AGENTS.md
- docs/I5B_PLAN.md
- docs/I5B_AUTHORIZATION.md
- Seções CP-3 e encerramento arquitetural de docs/I5B_IMPLEMENTATION_REPORT.md
- frontend/package.json

Consulte seletivamente:

- Contratos existentes da API.
- Componentes e hooks implementados no CP-3.
- Testes frontend pertinentes.
- Decisões arquiteturais CP3-D01 a CP3-D08.
- Limitações documentadas do CP-2.

Não carregue indiscriminadamente todos os documentos históricos.

O planejamento definitivo permanece como fonte de verdade. Em caso de conflito, interrompa e solicite decisão humana.

#### 3. Baseline

- Branch main.
- HEAD c641e562f3e42ca2d0ca48f87420d1d9e6f5e274.
- NeuroPilot 0.5.0.
- Python: 1037 testes aprovados.
- Frontend: 321 testes aprovados.
- Total histórico: 1358 testes.
- 122 pacotes Python.
- 28 dependências diretas frontend.
- Node.js 22.18.0.
- npm 10.9.3.

SHA-256 aprovado do lockfile:

b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a

Antes da implementação:

- Persista a autorização em docs/I5B_AUTHORIZATION.md.
- Abra a seção CP-4 em docs/I5B_IMPLEMENTATION_REPORT.md.
- Verifique a baseline.
- Registre hashes dos arquivos protegidos.
- Reproduza os testes Python e frontend.
- Preserve integralmente o histórico anterior.

#### 4. Identidade visual

Preserve a identidade visual aprovada no CP-3:

- NeuroPilot — Local Observability Studio.
- Design tokens existentes.
- Paleta clara e escura.
- Tipografia.
- Logotipo.
- Componentes reutilizáveis.
- Estrutura de navegação.
- Idioma pt-BR.
- Responsividade.

Não reconstrua o Design System.

Não introduza estilos inconsistentes entre páginas.

Utilize a fundação existente e amplie componentes somente quando necessário.

#### 5. Melhorias de UX autorizadas

UX-01:

Simplifique a apresentação das informações técnicas no cabeçalho.

Apresente rótulos amigáveis, como Ambiente local, Somente leitura e Não avaliado, mantendo os valores técnicos originais acessíveis por informações complementares.

Preserve experimental_evaluation = not_evaluated.

UX-03:

Reduza a ocupação vertical do cabeçalho em dispositivos móveis, sem ocultar informações essenciais.

UX-04:

Utilize estados visuais consistentes de carregamento, ausência de dados, indisponibilidade e erro.

Preserve os contratos HTTP existentes. Não altere o backend para transformar respostas JSON 404 em páginas HTML.

UX-07:

Preserve a identidade visual aprovada.

A sidebar recolhível permanece fora do escopo.

#### 6. Páginas administrativas

Implemente exclusivamente as páginas e rotas previstas no planejamento definitivo.

##### Visão geral

Apresente os indicadores administrativos disponibilizados pelos endpoints existentes.

Diferencie relatórios disponíveis, indisponíveis e estados desconhecidos.

Não invente indicadores ou resultados.

##### Sessões e detalhes

Implemente o catálogo administrativo com os filtros, pesquisa e paginação suportados pela API.

Preserve a ordenação efetivamente fornecida pelo backend.

Não apresente a ordenação lexicográfica como cronológica.

Utilize navegação consistente entre catálogo e detalhes.

##### Integridade

Apresente exclusivamente os resultados técnicos de integridade já consolidados e disponibilizados pela API.

Preserve a distinção entre resultados aprovados, reprovados, inconclusivos e indisponíveis.

Não execute novas análises nem derive novas métricas.

##### Recursos

Apresente exclusivamente as estatísticas computacionais consolidadas existentes.

Preserve a distinção entre escopos, unidades, disponibilidade e valores ausentes.

Não introduza coleta de recursos, séries temporais de gravações ou processamento adicional.

##### Reprodução

Disponibilize reprodução manual de mídia compatível, conforme os contratos existentes.

Utilize controles nativos do navegador.

Trate formatos incompatíveis e indisponibilidade de forma clara.

Não implemente transcodificação, extração de frames ou processamento de mídia.

##### Sobre

Apresente versão, esquemas, limites, informações do ambiente e limitações disponibilizadas pelos contratos existentes.

Não declare garantias que não tenham sido demonstradas.

#### 7. Integração com a API

Utilize os clientes, hooks, tipos e validadores implementados no CP-3.

Preserve:

- Requisições same-origin.
- Métodos autorizados.
- Cancelamento de requisições.
- Tratamento de erros.
- Validação de respostas.
- Paginação e filtros suportados.
- Ausência de polling automático.
- Ausência de conexões externas.

Não crie novos endpoints.

Não exponha relatórios brutos, caminhos privados ou dados fora das projeções autorizadas.

Não substitua dados ausentes por zero.

Não apresente dados fictícios na interface operacional.

Utilize fixtures sintéticas exclusivamente nos testes.

#### 8. Componentes e acessibilidade

Prefira select nativo para filtros administrativos simples.

Preserve os componentes Radix existentes.

Não flexibilize a CSP preventivamente.

Utilize tabelas semânticas, labels acessíveis, estados de foco e navegação por teclado.

Preserve a responsividade a partir de 360 px.

Aplique axe-core aos novos cenários pertinentes.

Não declare conformidade integral WCAG com base exclusivamente em testes automatizados.

#### 9. TDD

Execute RED, GREEN e REFACTOR.

Preserve os 321 testes frontend anteriores e os 1037 testes Python.

Acrescente testes pertinentes para:

- Renderização das páginas.
- Integração com contratos existentes.
- Estados de carregamento, ausência e erro.
- Filtros e paginação.
- Navegação administrativa.
- Valores nulos e indisponíveis.
- Respostas inválidas.
- Cancelamento de requisições.
- Reprodução manual compatível.
- Acessibilidade.

Não estabeleça quantidade artificial de testes.

Registre evidências de cada fase.

#### 10. Build e integração estática

Execute:

- npm run typecheck.
- npm test.
- npm run build.
- Inspeção dos artefatos gerados.
- Verificação básica de integração com o DashboardServer sobre fixtures sintéticas.

Preserve a configuração de build aprovada no CP-3.

Reavalie o bundle após a incorporação do cliente HTTP.

As 25 URLs textuais anteriormente classificadas como namespaces, mensagens de diagnóstico e licenças foram aceitas arquiteturalmente.

Novas ocorrências devem ser classificadas e documentadas.

Não remova strings indiscriminadamente.

Não declare ausência de conexões externas em runtime com base apenas na inspeção estática.

A validação integrada completa permanece reservada ao CP-5.

#### 11. Preservação do backend

Todo o backend Python permanece protegido.

Não modifique:

- dashboard_api.py.
- dashboard_server.py.
- dashboard_service.py.
- dashboard_schemas.py.
- cli.py.
- Módulos de armazenamento, gravação, monitoramento, qualidade e relatórios.
- Testes Python existentes.

Caso identifique incompatibilidade que exija alteração de backend, documente e solicite autorização humana.

#### 12. Dependências congeladas

Preserve:

- frontend/package.json.
- frontend/package-lock.json.
- requirements.txt.
- requirements-dashboard.txt.
- Inventário Python.
- Dependências Node.js instaladas.

Não instale novas dependências.

Não execute npm install, npm ci, npm rebuild, npm audit fix ou instalação de navegadores.

Não habilite lifecycle scripts.

#### 13. Validação final

Execute a suíte Python:

PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider

Execute os testes frontend e o typecheck.

Confirme:

- 1037 testes Python preservados.
- 321 testes frontend anteriores preservados.
- Novos testes aprovados.
- Build funcional.
- Hashes dos arquivos protegidos.
- SHA-256 do lockfile.
- Inventário Python preservado.
- pip check aprovado.
- git diff --check HEAD.
- HEAD e versão preservados.
- Stage vazio.

Diferencie evidências observadas diretamente de resultados históricos.

#### 14. Arquivos autorizados

Criação e modificação:

- Arquivos frontend necessários às páginas administrativas do CP-4.
- Componentes e hooks existentes, quando indispensável.
- Testes frontend pertinentes.
- docs/I5B_AUTHORIZATION.md.
- docs/I5B_IMPLEMENTATION_REPORT.md.

Preserve os testes anteriores.

Artefatos de build e caches devem permanecer ignorados.

Não altere planejamentos ou auditorias anteriores.

#### 15. Restrições

- Não inicie CP-5, AUDIT, CLOSE ou I6.
- Não introduza funcionalidades analíticas adicionais.
- Não acesse gravações reais, dados privados ou credenciais.
- Não execute captura, sensores, FFmpeg ou FFprobe.
- Não implemente processamento de frames ou séries temporais de gravações.
- Não introduza treinamento, controle autônomo ou navegação.
- Não altere o sistema operacional.
- Não altere a versão 0.5.0.
- Preserve experimental_evaluation = not_evaluated.
- Não realize stage, commit, fetch, pull ou push.

#### 16. Relatório final

Persista progressivamente as evidências.

Apresente:

1. Veredito PASSED, FAILED ou INCOMPLETE.
2. Páginas implementadas.
3. Contratos da API utilizados.
4. Melhorias de UX realizadas.
5. Evidências RED, GREEN e REFACTOR.
6. Testes Python e frontend, contabilizados separadamente.
7. Resultado do typecheck.
8. Resultado do build.
9. Evidências de acessibilidade.
10. Integração estática.
11. Inspeção do bundle.
12. Integridade dos arquivos protegidos.
13. Preservação das dependências.
14. Arquivos criados e modificados.
15. Desvios, limitações e débitos técnicos.
16. Recomendação para CP-5.

Encerre a execução e aguarde autorização humana específica para CP-5.

## Autorização humana posterior — CP-5 do I5b (2026-12-11)

O operador autorizou exclusivamente a validação integrada CP-5. CP-0, CP-1A e CP-1B estão encerrados como PASSED. CP-2, CP-3 e CP-4 estão encerrados como APPROVED WITH DOCUMENTED LIMITATIONS. AUDIT, CLOSE e I6 continuam fora da autorização.

- **CP-5.0** — Registrar Git, hashes, inventários e integridade antes das suítes. Baseline `main`, `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`, versão 0.5.0, 1037 testes Python, 476 frontend, total 1513, 122 pacotes Python, 28 dependências diretas, Node 22.18.0, npm 10.9.3, lockfile SHA-256 `b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a`. Executar typecheck e testes frontend; para Python, usar `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider`. Em caso de travamento, registrar INCOMPLETE e solicitar complemento no terminal nativo.
- **CP-5.1** — Dois builds com dependências existentes, hashes, tamanhos, allowlist, scripts inline, source maps e referências externas. São aceitas as 25 ocorrências classificadas no CP-3 e a ocorrência adicional do React Router no CP-4. Revisar apenas `inspect-dist.mjs` com critérios restritos, testes positivos e negativos, preservando resultados históricos FAILED, strings e detecção de ocorrências desconhecidas. Inspeção estática não substitui observação de rede.
- **CP-5.2** — Playwright instalado e Chrome existente, perfil temporário, DashboardServer em loopback, diretório público de build separado das sessões, exclusivamente fixtures sintéticas genéricas. Verificar dez padrões de rota, navegação, temas, catálogo, filtros, paginação, carregamento, ausência, indisponibilidade, erro, payload inválido, cancelamento, acesso direto, atualização, 404, valores ausentes e mídia indisponível. Sem fixture de mídia previamente autorizada e compatível, registrar reprodução efetiva como não validada.
- **CP-5.3** — Preservar CSP e contratos Host, Origin, Sec-Fetch-Site, GET/HEAD e no-store. Coletar console, exceções, violações CSP, requisições e respostas. Interceptar, registrar e bloquear rede externa, distinguindo tentativa, bloqueio e conclusão e documentando a cobertura. Exercitar Dialog, Tooltip e Select se usados na interface e registrar componentes inacessíveis. Incompatibilidades exigem evidência reproduzível e autorização para correção.
- **CP-5.4** — Temas claro e escuro a 360, 640, 768, 1024, 1280 e 1366 px, menu móvel, teclado, foco, Escape, retorno de foco, rótulos, landmarks, zoom e reflow, contraste renderizado, movimento reduzido, erro e indisponibilidade. Distinguir rolagem da tabela e transbordamento da página. Capturas sintéticas, axe-core e registro da disponibilidade de leitor de tela. Sem declaração integral WCAG.
- **CP-5.5** — Contabilizar separadamente Python, frontend, classificador, Playwright, cenários axe-core e verificações manuais, sem duplicação. Conferir hashes, inventários, pip check, Git, versão, stage, encerramento dos processos e fixtures.

Alterações permitidas em `frontend/playwright.config.ts`, testes E2E, fixtures genéricas necessárias, `frontend/scripts/inspect-dist.mjs`, testes de regressão do classificador e nos dois registros do I5b. Resultados temporários fora do conjunto versionável. Preservar backend, frontend funcional, testes anteriores, dependências, versão, documentação de planejamento e auditorias. Sem instalações ou lifecycle scripts, rede externa, captura, sensores, dados privados, FFmpeg, FFprobe, mídia nova, alterações de CSP ou do sistema e operações de stage, commit, fetch, pull ou push. `experimental_evaluation = not_evaluated`.

Persistir evidências, vereditos geral e por etapa, defeitos reproduzíveis com severidade, arquivos, limitações e recomendação para auditoria independente. Não emitir aprovação independente nem PASSED com critérios obrigatórios pendentes. Em conflito com o planejamento definitivo, interromper para decisão humana. Encerrar e aguardar decisão humana.

## Autorização humana posterior — CP-5H do I5b: hardening da interface administrativa (2026-12-11)

O operador autorizou exclusivamente o diagnóstico e a correção dos problemas genéricos de acessibilidade e apresentação da interface administrativa encontrados no CP-5. Os registros anteriores permanecem válidos, incluindo o resultado INCOMPLETE da execução no sandbox e o FAILED da execução nativa.

- **Achados no escopo:** CP5-F01 (estilos incompatíveis com a CSP, sem presumir origem sem evidência), CP5-F02 (`label-content-name-mismatch`) e CP5-F03 (investigar os três erros adicionais de console e distinguir falhas induzidas de defeitos).
- **Baseline fornecida:** Python 1037, frontend 476, classificador 13, Playwright 19 aprovados e 12 reprovados (1545/1557), HEAD `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`, versão 0.5.0. Evidências sintéticas em `/tmp/neuropilot-cp5-native.EQOMT0`.
- **Método:** RED → GREEN → REFACTOR, preservando os 476 testes frontend e os 31 casos Playwright; testes novos contabilizados separadamente.
- **Verificações:** testes frontend, typecheck, build, inspeção estática do bundle, testes do classificador e Chrome com a configuração e as fixtures sintéticas existentes. Impedimento do ambiente: registrar INCOMPLETE e fornecer comandos para o operador, sem contornar o sandbox.
- **Restrições:** preservar integralmente CSP, backend, contratos da API, dependências e lockfile; não suprimir eventos CSP, desabilitar regras axe-core ou enfraquecer asserções; sem gravações reais, dados privados, captura, vídeo, novas análises ou controle; sem alterações no sistema, mudança de versão, stage, commit ou push; sem AUDIT, CLOSE ou I6. Alteração arquitetural, dependência nova ou mudança de política de segurança exigem interrupção e nova autorização.
- **Documentação:** este registro, `docs/I5B_HARDENING_REPORT.md` e uma referência em `docs/I5B_IMPLEMENTATION_REPORT.md`. Encerrar com PASSED, FAILED ou INCOMPLETE e aguardar decisão humana.

## Decisão humana — CLOSE documental do I5b

O operador aceitou o parecer independente **APPROVED** e autorizou exclusivamente o encerramento documental do I5b nos onze documentos previstos. A versão permanece 0.5.0. Código, testes, CSP, dependências e artefatos privados ficam fora do escopo; I6 e operações de versionamento continuam sujeitos a autorização específica.

| Achado | Decisão humana |
| --- | --- |
| I5B-01 | Resolver por reconciliação dos documentos vigentes, preservando os estados históricos e a cronologia TDD parcialmente documentada. |
| I5B-02 | Aceitar como dívida técnica. O Radix Select ainda não utilizado pode inserir estilos em runtime incompatíveis com a CSP vigente caso seja incorporado. |
| I5B-03 | Aceitar como dívida técnica não bloqueadora. Inclui polimento do espaçamento da marca e do comentário/classe do diálogo, sem alteração funcional nesta etapa. |
| I5B-04 | Aceitar os limites de acessibilidade, amostragem de contraste e reprodução de mídia descritos na auditoria. |
| I5B-05 | Preservar as premissas operacionais do CP-2 e o alcance limitado da observação de rede. |

Auditoria com **0 CRITICAL, 0 HIGH, 0 MEDIUM, 3 LOW e 2 INFORMATIONAL**, sem bloqueadores. O auditor reproduziu diretamente **1.530 testes**: Python **1.037/1.037**, frontend **480/480** e classificador **13/13**. O operador executou **32/32 Playwright** em Chrome, em 14,006 s, com artefatos inspecionados pelo auditor. O executável Chrome estava indisponível no sandbox da auditoria. **Total acumulado: 1.562 aprovações**, sem duplicação dos cenários axe-core. Typecheck, inspeção estática e reprodutibilidade de quatro artefatos foram verificados pelo auditor. [Auditoria independente](I5B_AUDIT.md).

## Decisão humana — metadados finais 0.6.0 do I5b

O operador aprovou o CLOSE documental e autorizou a elevação dos metadados vigentes de 0.5.0 para 0.6.0. Inventário pré-alteração:

- `src/neuropilot_local/__init__.py` (`__version__` utilizada dinamicamente pelo backend), `frontend/package.json` (`version`) e `frontend/package-lock.json` (`version` raiz e `packages[""].version`). Os demais campos do manifesto e lockfile, inclusive as versões, integridades e origens das dependências, devem permanecer idênticos.
- Reconciliar a versão vigente em `AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/ARCHITECTURE.md` e `docs/REQUIREMENTS.md`. Registrar a decisão neste documento e a transição em `docs/DEVELOPMENT_LOG.md`, `docs/I5B_PLAN.md` e `docs/I5B_IMPLEMENTATION_REPORT.md`.
- As versões 0.5.0 dos checkpoints, evidências, auditorias e CLOSE documental são históricas. `tests/test_report.py` contém uma asserção fixa de 0.5.0; continua protegida pela autorização. O incremento I6 e operações Git de stage, commit, push ou tag ficam fora desta autorização.
