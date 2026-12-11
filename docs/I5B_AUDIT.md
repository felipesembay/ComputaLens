# NeuroPilot — Relatório de Auditoria Independente do I5b (Interface Administrativa Local)

- **Data da auditoria:** 2026-12-11.
- **Papel:** Auditor sênior independente (segurança web, React, TypeScript, acessibilidade e qualidade de software).
- **Escopo auditado:** interface administrativa local **I5b** (`frontend/**`), integração estática opcional e controles HTTP/CSP do backend ([dashboard_api.py](../src/neuropilot_local/dashboard_api.py), [dashboard_server.py](../src/neuropilot_local/dashboard_server.py), [cli.py](../src/neuropilot_local/cli.py), [.gitignore](../.gitignore)), suítes de testes genéricos sintéticos ([test_dashboard_static.py](../tests/test_dashboard_static.py), `frontend/tests/**`, `frontend/scripts/inspect-dist*.mjs`), evidências nativas pré-hardening (`/tmp/neuropilot-cp5-native.EQOMT0`) e pós-hardening (`/tmp/neuropilot-cp5h-native.KJeAcv`) e documentação de governança ([AGENTS.md](../AGENTS.md), [I5B_PLAN.md](I5B_PLAN.md), [I5B_AUTHORIZATION.md](I5B_AUTHORIZATION.md), [I5B_IMPLEMENTATION_REPORT.md](I5B_IMPLEMENTATION_REPORT.md), [I5B_HARDENING_REPORT.md](I5B_HARDENING_REPORT.md)).
- **Natureza da auditoria:** estritamente administrativa e somente leitura. Nenhum arquivo de código, teste, CSP, configuração, versão ou dependência foi alterado; nenhum dado privado (`data/sessions/`, `configs/local/`, `.aws/`, credenciais), gravação real, captura, sensor, FFmpeg/FFprobe ou serviço externo foi acessado; nenhuma operação de `git add`, `commit`, `fetch`, `pull` ou `push` foi realizada.

---

## 1. Resumo executivo e veredito

**Veredito:** **`APPROVED`**

A interface administrativa local **I5b** e sua rodada de hardening **CP-5H** atendem integralmente ao planejamento consolidado ([I5B_PLAN.md](I5B_PLAN.md): decisões `D-I5B-01` a `D-I5B-08` e ajustes `A01` a `A07`) e às autorizações sequenciais por checkpoint ([I5B_AUTHORIZATION.md](I5B_AUTHORIZATION.md): `CP-0` a `CP-5H`).

- **Contagem de achados por severidade:**
  - **`CRITICAL`:** `0`
  - **`HIGH`:** `0`
  - **`MEDIUM`:** `0`
  - **`LOW`:** `3` (**não bloqueadores**: `I5B-01` reconciliação documental pós-execução nativa para `CLOSE`; `I5B-02` defesa em profundidade sobre primitivo `ui/select.tsx` não utilizado e eliminado por *tree-shaking*; `I5B-03` polimento opcional de espaço entre `<span>` na variante desktop de `Brand.tsx` e comentário/classe em `dialog.tsx`).
  - **`INFORMATIONAL`:** `2` (`I5B-04` fronteiras de cobertura `axe-core` em navegador, amostragem de cor em `layout.json` e reprodução de mídia não validada; `I5B-05` premissa operacional do diretório estático herdada do `CP-2` e limites da observação de rede do Playwright).

Todas as três ocorrências do `CP-5` foram adequadamente tratadas sem flexibilizar a Content-Security-Policy (`style-src 'self'` e `script-src 'self'` permanecem estritos, sem `'unsafe-inline'`):
1. **`CP5-F01` (`RESOLVED`):** remoção de `DialogPrimitive.Overlay` (`react-remove-scroll-bar`, que injetava `<style>` dinâmico) em favor de overlay próprio decorativo e regra estática `html:has([data-dialog-overlay])` em [globals.css](../frontend/src/styles/globals.css#L160-L164), zerando as violações `style-src-elem` (`6 → 0`) e preservando integralmente o comportamento modal acessível.
2. **`CP5-F02` (`RESOLVED`):** derivação do nome acessível pelo texto visível + sufixo `.sr-only` na variante desktop de [Brand.tsx](../frontend/src/components/layout/Brand.tsx#L15-L34) e preservação de `aria-label` explícito na variante compacta, zerando as violações `label-content-name-mismatch` (`6 → 0`).
3. **`CP5-F03` (`CONFIRMED`):** confirmação direta nos registros `observacao.json` de que as únicas `3` mensagens de erro de console remanescentes nos `32` testes E2E decorrem exclusivamente dos três cenários negativos induzidos (`ERR_FAILED`, `503` sintético e rota inexistente `404`).

---

## 2. Separação de categorias de evidência

Em conformidade com [AGENTS.md](../AGENTS.md) e com as regras desta auditoria, todas as conclusões distinguem rigorosamente quatro origens:

1. **Inspeção estática direta pelo auditor:** leitura integral linha a linha dos módulos backend modificados no `CP-2` (`dashboard_api.py`, `dashboard_server.py`, `cli.py`, `.gitignore`), de todos os arquivos de `frontend/src/**`, configurações (`package.json`, `vite.config.ts`, `vitest.config.ts`, `tsconfig.json`, `playwright.config.ts`, `index.html`), scripts (`inspect-dist.mjs`, `inspect-dist.test.mjs`), fixtures e testes (`tests/test_dashboard_static.py`, `frontend/tests/**`), além de inspeção direta de `frontend/node_modules/@radix-ui/react-select/dist/index.mjs`.
2. **Reprodução independente executada pelo auditor (no sandbox padrão, somente leitura):**
   - Verificação Git (`HEAD`, `status`, `diff --cached`, `diff --check HEAD`), conferência de **73/73 hashes SHA-256** protegidos e verificação de vacuidade de `src/controller/` e `src/dataset/`.
   - Verificação de dependências Python (`pip check`, `pip list --format=json` com `122` pacotes) e Node.js (`npm --offline --ignore-scripts ls --depth=0` com `28` diretas e `240` manifestos em `node_modules/`).
   - Reprodução integral da suíte Python: **`1037 passed in 9.74s`** (`921 passed in 8.32s` pré-I5b isolados + `116 passed in 2.46s` de `test_dashboard_static.py`), com `-W error -p no:cacheprovider` e `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`.
   - Reprodução integral do frontend offline: `typecheck` (**código 0**), Vitest **`24 passed (24)` / `480 passed (480)` em `22.57s`**, inspeção estática `inspect-dist.mjs` (**`PASSED`**, `0` falhas, `28` ocorrências textuais classificadas), regressão do classificador `inspect-dist.test.mjs` (**`13/13` em `80,74 ms`**) e build reprodutível em diretório temporário (`/tmp/neuropilot-audit-dist`, removido em seguida) com **4/4 hashes SHA-256 idênticos byte a byte** a `frontend/dist/`.
   - Reprodução independente da fixture sintética E2E (`dashboard_fixture.populate`) servida por instância real de `DashboardServer` em `127.0.0.1` porta `0` em `/tmp`, comprovando respostas `200`, ausência de caminhos locais nas respostas e imutabilidade SHA-256 da árvore sintética (`6` entradas inalteradas antes e depois).
   - Verificação automatizada de higiene textual (`109` arquivos I5b sem CRLF, sem espaços finais e com `\n` final) e integridade de `97/97` links Markdown relativos nos documentos do I5b.
   - **Limitação explícita do sandbox registrada na reprodução E2E:** a tentativa de executar `npm --prefix frontend --offline --ignore-scripts run test:e2e` dentro do sandbox falhou imediatamente nos `32` casos com `Error: browserType.launch: Failed to launch chromium because executable doesn't exist at /usr/bin/google-chrome` (o destino de `/usr/bin/google-chrome` em `/opt/google/chrome/` não está montado dentro do sandbox). Em respeito às restrições, o sandbox não foi contornado e a execução do Playwright não é atribuída ao auditor.
3. **Evidência produzida pelo operador humano (inspecionada diretamente pelo auditor):** artefatos nativos em `/tmp/neuropilot-cp5-native.EQOMT0` (pré-hardening: `results.json`, `.last-run.json` e `12` `error-context.md`, `19` aprovados / `12` falhos em `28,16 s`) e `/tmp/neuropilot-cp5h-native.KJeAcv` (pós-hardening: `results.json` e `.last-run.json`, **`32` aprovados / `0` falhos em `14,01 s`**, incluindo todos os anexos embutidos `observacao.json`, `axe.json`, `layout.json` e `24` capturas PNG).
4. **Relatado historicamente pelos agentes implementadores:** fases intermediárias de TDD (`RED → GREEN → REFACTOR`) documentadas em [I5B_IMPLEMENTATION_REPORT.md](I5B_IMPLEMENTATION_REPORT.md) e resultados intermediários relatados pelo Sonnet em [I5B_HARDENING_REPORT.md](I5B_HARDENING_REPORT.md) (cuja etapa `RED` não teve log literal persistido).

---

## 3. Verificação da baseline, dependências e arquivos protegidos (Item 8)

Todos os itens da baseline reportada foram conferidos diretamente pelo auditor:

| Verificação | Esperado (baseline reportada) | Observado independentemente pelo auditor | Origem | Estado |
| --- | --- | --- | --- | --- |
| Branch / `git rev-parse HEAD` | `main` / `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274` | `main` / `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274` | Reprodução independente | OK |
| Stage (`git diff --cached --name-only`) | Vazio | Vazio (`0` arquivos) | Reprodução independente | OK |
| Higiene Git (`git diff --check HEAD`) | Sem erros | Código `0`, sem saída (`109` não rastreados também limpos) | Reprodução independente | OK |
| Versão (`src/neuropilot_local/__init__.py`) | `0.5.0` | `__version__ = "0.5.0"` (SHA-256 `be38ad2e…baad`) | Inspeção + hash | OK |
| `requirements.txt` | Intacto | SHA-256 `e80abf64f95c89a7c2835209d5f009ccf752aed5eca9d8d8a6573e14c4bd0688` | Reprodução independente | OK |
| `requirements-dashboard.txt` | Intacto | SHA-256 `562538142fa0c4a79f64cd42568a1a6aa0dc8c3cb2f6bf3217ffa9de66812329` | Reprodução independente | OK |
| `pip check` / inventário Python | Sem inconsistências / `122` pacotes | `No broken requirements found.` / `122` pacotes idênticos ao `CP-0` | Reprodução independente | OK |
| `frontend/package.json` | `a1f13b6b…84ab826a` | `a1f13b6bbde211f163c3bb44232e5a6cb52953e3b560525ec8ddf43b84ab826a` | Reprodução independente | OK |
| `frontend/package-lock.json` | `b2bd0ea5…c6f5ef3a` | `b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a` | Reprodução independente | OK |
| Dependências diretas Node (`npm ls --depth=0`) | `28` (`12` prod + `16` dev) | `28` exatas, `overridden: false`, `240` manifestos em `node_modules/` | Reprodução independente | OK |
| Arquivos protegidos (`73` hashes do snapshot `CP-3.0`) | `73/73` preservados | `73/73` idênticos (`0` divergências); `src/controller/` e `src/dataset/` vazios | Reprodução independente | OK |
| Suíte Python pré-I5b (`16` arquivos intactos) | `921` aprovados | **`921 passed in 8.32s`** (`-W error -p no:cacheprovider`) | Reprodução independente | OK |
| Suíte Python `CP-2` (`test_dashboard_static.py`) | `116` aprovados | **`116 passed in 2.46s`** (`-W error -p no:cacheprovider`) | Reprodução independente | OK |
| Suíte Python combinada | `1037` aprovados | **`1037 passed in 9.74s`** (`-W error -p no:cacheprovider`) | Reprodução independente | OK |
| Typecheck (`tsc --noEmit`) | Aprovado | Código `0`, `0` erros | Reprodução independente | OK |
| Testes frontend (`vitest run`) | `480/480` | **`24 passed (24)`, `480 passed (480)` em `22.57s`** | Reprodução independente | OK |
| Build (`vite build`) e reprodutibilidade | Aprovado | `313 ms`; **4/4 artefatos byte a byte idênticos** a `frontend/dist/` | Reprodução independente | OK |
| Inspeção estática (`inspect-dist.mjs`) | Aprovada | `verdict: "PASSED"`, `failures: []`, `28` URLs textuais classificadas | Reprodução independente | OK |
| Testes do classificador (`inspect-dist.test.mjs`) | `13/13` | **`13/13` aprovados em `80,74 ms`** | Reprodução independente | OK |
| Playwright E2E (`Chrome 150.0.7871.186`) | `32/32` em `14 s` | Bloqueado no sandbox (`/usr/bin/google-chrome` ausente no mount); confirmado **`32/32` em `14,006 s`** em `/tmp/neuropilot-cp5h-native.KJeAcv/results.json` | Evidência do operador auditada | OK |

**Hashes SHA-256 do build auditado em `frontend/dist/` (idênticos aos servidos no `CP-5H` e reproduzidos pelo auditor):**
- `index.html` (`691` bytes): `24d5ec9568a34bf0ffec908624fbc1e3c30c7f50b062940be8621f83b15e951e`
- `assets/favicon.svg` (`423` bytes): `75b13c063fa610e5b73f3bc7950e2aef12eba367a793b8787718e6a228f21732`
- `assets/index-1N3Qy3Yr.js` (`450.699` bytes): `bad8def013132d6c0b904906c53fad30ffed52b94d1a5e1330bfb7d9d603eb93`
- `assets/index-BowSCAs4.css` (`28.437` bytes): `d1b8f57486a72d78b7ca142d0ee11f801cd008079f7c3727380d1aaa760b71bb`

**Decomposição auditada dos `480` testes frontend (`24` arquivos):** `311` testes do `CP-3` preservados byte a byte + `10` casos de [routes.test.tsx](../frontend/tests/components/routes.test.tsx) adaptados mediante autorização humana expressa (`CP-4.0a` / `CP4-D01`) + `136` testes de páginas em `tests/pages/*.test.tsx` + `19` casos parametrizados gerados automaticamente por [contracts.test.ts](../frontend/tests/contracts/contracts.test.ts#L102-L115) sobre os novos módulos de `src/` + `4` testes de regressão em [hardening.test.tsx](../frontend/tests/components/hardening.test.tsx).

---

## 4. Aderência ao planejamento e às autorizações (Item 1)

A inspeção estática confirma aderência estrita às decisões `D-I5B-01` a `D-I5B-08`, aos ajustes `A01` a `A07` e às regras permanentes do MVP ([AGENTS.md](../AGENTS.md)):

1. **Escopo estritamente administrativo, local e somente leitura (`A01`, MVP):**
   - A interface consome exclusivamente os **6 endpoints existentes** do I5a em [endpoints.ts](../frontend/src/api/endpoints.ts): `/api/v1/health`, `/api/v1/about`, `/api/v1/overview`, `/api/v1/sessions`, `/api/v1/sessions/{id}` e `/api/v1/sessions/{id}/media` (este último apenas como `src` de `<video controls preload="metadata">`).
   - Nenhum endpoint novo foi criado; `/api/v1/sessions/{id}/resources/series` e `/api/v1/sessions/{id}/report/markdown` permanecem inexistentes. Não há controle autônomo, injeção/captura de eventos, invocação de FFmpeg/FFprobe, transcodificação, extração de quadros, séries temporais ou polling automático.
2. **Fidelidade epistêmica e de apresentação (`A01`, `CP-4`):**
   - `experimental_evaluation: not_evaluated` permanece visível no cabeçalho ([EnvironmentStatus.tsx](../frontend/src/components/layout/EnvironmentStatus.tsx#L31-L37), com rótulo amigável `"Não avaliado"` em tom neutro — nunca verde — conforme `UX-01`, mantendo o token literal acessível para leitores de tela e em `Tooltip`), em [SessionDetailPage.tsx](../frontend/src/pages/SessionDetailPage.tsx#L80-L82) e em [AboutPage.tsx](../frontend/src/pages/AboutPage.tsx#L69-L74). Adicionalmente, [validate.ts](../frontend/src/api/validate.ts#L20) rejeita como fora de contrato qualquer resposta cujo `experimental_evaluation !== "not_evaluated"`.
   - Vereditos técnicos de `quality.json` são acompanhados de advertência explícita em [OverviewPage.tsx](../frontend/src/pages/OverviewPage.tsx#L179) e [IntegrityPage.tsx](../frontend/src/pages/IntegrityPage.tsx#L22-L23) (*"não equivale a critérios CA-* nem a avaliação experimental"*).
   - Ausência nunca é convertida em zero: [format.ts](../frontend/src/lib/format.ts) retorna `null` para `null`/`undefined`/`NaN` e [NullableValue.tsx](../frontend/src/components/domain/NullableValue.tsx) renderiza `—` + selo `"Indisponível"` + motivo opcional, enquanto `0` numérico é exibido como zero formatado.
   - Os grupos `host_global` (*"Máquina (global)"*), `neuropilot_tree` (*"Árvore NeuroPilot"*), `video_growth` (*"Crescimento do vídeo"*), `final_sample` (*"Amostra final (fora das estatísticas)"*) e `storage` (*"Configurado"* vs *"Observado"*) permanecem visual e estruturalmente separados em [ResourcesPage.tsx](../frontend/src/pages/ResourcesPage.tsx#L23-L39).
   - A ordenação lexicográfica por identificador UUID de `/api/v1/sessions` é preservada e declarada expressamente como não cronológica em [SessionsPage.tsx](../frontend/src/pages/SessionsPage.tsx#L61-L63) e [SessionPicker.tsx](../frontend/src/components/domain/SessionPicker.tsx#L94-L100).
3. **Integração estática explícita e mínima (`D-I5B-01`, `D-I5B-02`):**
   - Somente os 3 módulos Python autorizados (`dashboard_api.py`, `dashboard_server.py`, `cli.py`) e `.gitignore` foram modificados em relação ao `HEAD c641e56`.
   - `--static-dir` / `static_dir` não possui descoberta implícita de `frontend/dist`; quando omitido (`None`), o servidor entrega exatamente o `INDEX_HTML` e a CSP estrita do I5a.
   - A importação tardia das dependências opcionais em `_dashboard` ([cli.py](../src/neuropilot_local/cli.py#L97-L105)) permanece preservada, mantendo os outros 7 subcomandos independentes de FastAPI/Pydantic/Uvicorn, e `_dashboard_error` redige tanto `--root` quanto `--static-dir` em mensagens de erro.
4. **Governança de dependências e documentação (`D-I5B-04`, `D-I5B-05`, `D-I5B-06`, `D-I5B-08`, `A03`):**
   - Resolução (`CP-1A`), aprovação humana e instalação local sem scripts (`CP-1B`, `--ignore-scripts --strict-peer-deps --engine-strict`) foram executadas em checkpoints distintos; Playwright usa exclusivamente `/usr/bin/google-chrome` pré-existente; os 6 documentos vigentes foram preservados intactos para reconciliação exclusiva no `CLOSE` (`D-I5B-08`).

---

## 5. Auditoria de CSP, controles HTTP e acesso exclusivamente local (Item 2)

A auditoria linha a linha de [dashboard_api.py](../src/neuropilot_local/dashboard_api.py), [dashboard_server.py](../src/neuropilot_local/dashboard_server.py), [vite.config.ts](../frontend/vite.config.ts) e [client.ts](../frontend/src/api/client.ts) confirma a preservação integral do perímetro de segurança local:

1. **Acesso exclusivamente em loopback e proteção anti-DNS rebinding / anti-CSRF:**
   - `validate_server_config` resolve `"localhost"` localmente para `"127.0.0.1"` sem consultar o resolvedor do sistema e exige `ipaddress.ip_address(host).is_loopback` e porta `0` ou `1024..65535`.
   - `LocalSecurityMiddleware` valida `Host` (exatamente 1 cabeçalho, insensível a caixa ASCII, restrito a `127.0.0.1`, `localhost`, `[::1]` e ao IP loopback vinculado na porta efetiva; caso contrário `400 host_not_allowed`), `Origin` (ausente ou `http://<host_permitido>:<porta>`; caso contrário `403 origin_not_allowed`) e `Sec-Fetch-Site` (`same-origin` ou `none`; `cross-site` e `same-site` recusados com `403`).
   - Apenas `GET` e `HEAD` são aceitos (`405 method_not_allowed` com `Allow: GET, HEAD`); `HEAD` é envolvido por `_without_body` em todas as respostas e recusas; conexões WebSocket são encerradas imediatamente com código `1008`; cabeçalhos `Access-Control-*` são filtrados e jamais emitidos.
   - Em atendimento a `A02`, [vite.config.ts](../frontend/vite.config.ts#L29-L30) vincula `server` e `preview` a `127.0.0.1` (`strictPort: true`) **sem proxy** que remova ou reescreva `Origin` ou `Sec-Fetch-Site`.
2. **Política de `Content-Security-Policy` e cabeçalhos de segurança por tipo de rota (`D-I5B-03`, `D-I5B-07`):**
   - Todas as respostas HTTP recebem os 7 cabeçalhos gerenciados pelo middleware: `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`, `Cache-Control: no-store`, `Cross-Origin-Resource-Policy: same-origin` e `Cross-Origin-Opener-Policy: same-origin`.
   - O middleware só permite substituição de `Content-Security-Policy` quando o valor emitido pela rota pertence ao conjunto fechado `ROUTE_POLICIES` (`dashboard_api.py:49, 208–209`):
     - **Rotas da API (`/api/v1/*`, `/api/v1/openapi.json`), `/assets/*`, fallback `/` sem `static_dir` e todas as respostas de erro (`4xx`/`5xx`):** `default-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'`.
     - **Mídia (`/api/v1/sessions/{id}/media` `200`/`206` somente quando `static_dir` está ativo):** `default-src 'none'; media-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'` (erros `404`/`409`/`416` mantêm `default-src 'none'`).
     - **Allowlist das 10 rotas HTML da SPA (`INTERFACE_ROUTES` com `static_dir` ativo):** `default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; media-src 'self'; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'`. **Nenhuma diretiva contém `'unsafe-inline'`, `'unsafe-eval'`, hashes liberados ou origens remotas.**
3. **Confinamento estrito de arquivos estáticos e ausência de catch-all:**
   - `_add_static_routes` registra apenas as 10 rotas de `INTERFACE_ROUTES` e `/assets/{asset_path:path}`, além de rotas explícitas de bloqueio (`/{rota}/{rest:path}` e `/assets`) que garantem `404 not_found` em JSON (evitando redirecionamentos `307` em barras finais como `/files/`).
   - `_read_static` valida `reject_symlinks(directory)` a cada leitura, percorre segmento a segmento via descritores `dir_fd` com `O_RDONLY | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK` (+ `O_DIRECTORY` nos intermediários), exige `S_ISREG` no descritor aberto e limita a leitura a `16 MiB` (`500 response_too_large`), combinado com `ASSET_SEGMENT` (`[A-Za-z0-9_-][A-Za-z0-9._-]{0,127}`), `MAX_ASSET_DEPTH = 8` e `ASSET_TYPES` (`.js`, `.css`, `.svg`, `.png`, `.woff2`, `.ico`).
4. **Segurança no cliente React/TypeScript:**
   - [client.ts](../frontend/src/api/client.ts) aceita apenas caminhos relativos casados por `/^\/api\/v1(?:\/[A-Za-z0-9_-]+)+$/`, envia somente `GET` com `credentials: "same-origin"`, `cache: "no-store"`, `redirect: "error"` e `referrerPolicy: "no-referrer"`, sanitiza textos de erro (`sanitizeMessage`, removendo caracteres de controle e limitando a `300` caracteres) e propaga `AbortSignal`.
   - Zero ocorrências de `dangerouslySetInnerHTML`, `eval(`, `new Function(`, `sessionStorage` ou URLs externas em `frontend/src/**` (auditado estaticamente e garantido por `contracts.test.ts`); `localStorage` armazena exclusivamente a chave `neuropilot.theme` (`"light"` | `"dark"`). Identificadores `:sessionId` fora do formato UUID v4 canônico nunca são ecoados na trilha de navegação ou título, nem disparam requisições HTTP.

---

## 6. Auditoria das correções do hardening CP-5H (Itens 3, 4 e 5)

### 6.1 `CP5-F01` — Eliminação de estilos `<style>` injetados e preservação do menu móvel acessível (Item 3)

- **Causa raiz confirmada nas evidências do `CP-5` (`/tmp/neuropilot-cp5-native.EQOMT0`):** os 6 cenários móveis (`{360, 640, 768}px × {Claro, Escuro}`) falharam ao abrir o `MobileNav` com 6 eventos `securitypolicyviolation` idênticos (`effectiveDirective: "style-src-elem"`, `blockedURI: "inline"`, `disposition: "enforce"`) e mensagem de console bloqueando o hash `'sha256-nzTgYzXYDNe6BAHiiI7NNlfK8n/auuOAhh2t92YvuXo='` — correspondente à folha `<style>` criada em runtime por `react-remove-scroll-bar` dentro de `DialogPrimitive.Overlay` (`@radix-ui/react-dialog`).
- **Correção auditada no código:**
  - Em [dialog.tsx](../frontend/src/components/ui/dialog.tsx#L35-L58), `DialogPrimitive.Overlay` foi substituído por um `<div aria-hidden="true" data-dialog-overlay="" data-state="open" className="fixed inset-0 z-50 bg-black/60 data-[state=open]:animate-fade-in" style={{ pointerEvents: "auto" }} />` dentro de `DialogPrimitive.Portal`, mantendo `DialogPrimitive.Content` e `DialogPrimitive.Close` intactos. *(Nota técnica: o React aplica `style={{ pointerEvents: "auto" }}` via mutação de propriedade CSSOM `element.style.pointerEvents = "auto"`, que sobrepõe `pointer-events: none` herdado de `document.body` sem criar elementos `<style>` nem atributos HTML `style="..."`, não acionando `style-src-elem` nem `style-src-attr`; ver polimento opcional `I5B-03`.)*
  - Em [globals.css](../frontend/src/styles/globals.css#L160-L164), o bloqueio de rolagem da página passou para a regra estática `html:has([data-dialog-overlay]) { overflow: hidden; overscroll-behavior: contain; scrollbar-gutter: stable; }`, servida pelo arquivo CSS same-origin sob `style-src 'self'`.
- **Preservação do comportamento acessível verificada (Vitest + Chrome nativo `CP-5H`):**
  - **Zero elementos `<style>` injetados e zero violações de CSP:** confirmado por `hardening.test.tsx:20–24` (`document.querySelectorAll("style")` constante) e, em navegador real (`CP-5H`), tanto no caso dedicado `CP-5H: menu móvel bloqueia a rolagem sem estilos injetados e fecha pelo fundo` (`styles: 0` fechado, aberto e após fechar; `overflowY`: `"visible" → "hidden" → "visible"`; `window.scrollY === 0` após `mouse.wheel(0, 600)`) quanto nos 6 cenários móveis `UX e axe-core` (`0` eventos `CSP` em toda a suíte).
  - **Semântica modal, foco e teclado:** `DialogPrimitive.Content` preserva `role="dialog"`, nome acessível `"Menu de navegação"` (`DialogTitle`), descrição `"Escolha uma seção do dashboard local."` (`DialogDescription`), inertização da página ao fundo (`aria-hidden`), captura de foco com `Tab` (`dashboard.spec.ts:257–258`), fechamento por `Escape` devolvendo o foco ao botão `"Abrir menu de navegação"` (`dashboard.spec.ts:260–261`), fechamento por clique no fundo (`mouse.click(350, 250)` à direita da gaveta de `85vw`, `dashboard.spec.ts:326–329` e `hardening.test.tsx:26–34`) devolvendo foco ao gatilho, transferência de foco ao `<main>` ao selecionar um destino de navegação (`MobileNav.tsx:18–21, 33–36`), e **`0` violações `axe-core`** com a gaveta aberta em Chrome (`dashboard.spec.ts:320–324`).

### 6.2 `CP5-F02` — Nomes acessíveis da identidade visual nas variantes desktop e compacta (Item 4)

- **Causa raiz confirmada nas evidências do `CP-5`:** nos 6 cenários desktop (`{1024, 1280, 1366}px × {Claro, Escuro}`), `axe-core` reportou violação `serious` da regra `label-content-name-mismatch` (WCAG 2.1 SC 2.5.3) no link `<a href="/">` da barra lateral, pois `aria-label="NeuroPilot — Local Observability Studio: ir para a visão geral"` continha um travessão (`" — "`) ausente da concatenação do texto visível (`"NeuroPilot"` + `"Local Observability Studio"`).
- **Correção auditada em [Brand.tsx](../frontend/src/components/layout/Brand.tsx#L15-L34):**
  - **Variante desktop / completa (`compact = false`, usada na `Sidebar` `≥ 1024 px` e dentro da gaveta aberta `MobileNav`):** `aria-label` é omitido (`undefined`), de modo que o nome acessível é derivado diretamente do próprio conteúdo textual (`{APP_NAME}`, `{APP_TAGLINE}` e `<span className="sr-only">: ir para a visão geral</span>`), garantindo inclusão literal de todo o texto visível no nome acessível.
  - **Variante compacta (`compact = true`, usada no cabeçalho móvel `< 1024 px`):** não renderiza texto visível (apenas o ícone `<Radar aria-hidden="true" />`) e preserva explicitamente `aria-label="NeuroPilot — Local Observability Studio: ir para a visão geral"`.
- **Verificação:** aprovada nos 2 testes unitários de regressão ([hardening.test.tsx](../frontend/tests/components/hardening.test.tsx#L37-L49), reproduzidos pelo auditor) e nos 13 cenários `axe-core` em Chrome real no `CP-5H` (`6` cenários desktop com `Brand` completo na `Sidebar`, `6` cenários móveis com `Brand compact` no cabeçalho e `1` cenário móvel com a gaveta aberta exibindo ambas as instâncias — **`0` violações**). *(Ver observação não bloqueadora `I5B-03` sobre espaço literal entre os `<span>` da variante desktop.)*

### 6.3 `CP5-F03` — Confirmação da classificação dos registros de console (Item 5)

A inspeção direta de todos os `32` anexos `observacao.json` de `/tmp/neuropilot-cp5h-native.KJeAcv/results.json` (comparados aos `31` anexos de `/tmp/neuropilot-cp5-native.EQOMT0/results.json`) **confirma integralmente** a classificação de `CP5-F03`:

| Caso de teste Playwright (`CP-5H`) | Nível | Mensagem literal capturada em `observacao.json` | Origem verificada em `dashboard.spec.ts` | Classificação |
| --- | --- | --- | --- | --- |
| `catálogo com resposta offline` | `error` | `Failed to load resource: net::ERR_FAILED` | Linha `179`: `route.abort("failed")` induzido sobre `/api/v1/sessions` para testar `ErrorState` de rede indisponível | **Esperado (falha induzida pelo teste)** |
| `catálogo com resposta http-error` | `error` | `Failed to load resource: the server responded with a status of 503 (Service Unavailable)` | Linhas `181–183`: `route.fulfill({ status: 503, ... })` sintético sobre `/api/v1/sessions` para testar `ErrorState` HTTP | **Esperado (falha induzida pelo teste)** |
| `contratos HTTP em loopback e rota inexistente` | `error` | `Failed to load resource: the server responded with a status of 404 (Not Found)` | Linha `195`: `page.goto(new URL("/inexistente", dashboard).href)` para validar recusa `404` JSON fora da allowlist SPA | **Esperado (falha induzida pelo teste)** |

Nos demais **29 casos de teste** do `CP-5H` (incluindo carregamento direto e `reload()` das 10 rotas da SPA, paginação/filtros/navegação, cancelamento `AbortController`, resposta vazia, contrato inválido, temas/Tooltip, reflow a `320 px`, os `12` cenários `UX e axe-core` e o novo teste do menu móvel), houve **`0` mensagens de console** em qualquer nível (`error`, `warning`, `info`, `log`). As `6` mensagens de console de bloqueio CSP presentes no `CP-5` desapareceram por completo.

---

## 7. Inspeção dos 13 cenários `axe-core` em navegador e consolidação de eventos runtime (Itens 6 e 7)

### 7.1 Os 13 cenários `axe-core` em navegador real (`Chrome 150.0.7871.186`)

O `axe-core 4.14.1` local (`node_modules/axe-core/axe.min.js`) é avaliado via protocolo de depuração (`page.evaluate`) sem enfraquecer a CSP da página nem injetar tags `<script>` externas:

| # | Teste em `dashboard.spec.ts` | Rota / Estado do DOM auditado pelo `axe.run()` | Viewport | Tema | Anexo `axe.json` | Violações (`CP-5` → `CP-5H`) |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `UX e axe-core: 360px, Claro` | `/files` (catálogo com 3 entradas; após abrir/fechar gaveta) | `360×900` | Claro (`light`) | `[]` | `0 → 0` (no `CP-5` falhou por CSP) |
| 2 | `UX e axe-core: 360px, Escuro` | `/files` (catálogo com 3 entradas; após abrir/fechar gaveta) | `360×900` | Escuro (`dark`) | `[]` | `0 → 0` (no `CP-5` falhou por CSP) |
| 3 | `UX e axe-core: 640px, Claro` | `/files` (catálogo com 3 entradas; após abrir/fechar gaveta) | `640×900` | Claro (`light`) | `[]` | `0 → 0` (no `CP-5` falhou por CSP) |
| 4 | `UX e axe-core: 640px, Escuro` | `/files` (catálogo com 3 entradas; após abrir/fechar gaveta) | `640×900` | Escuro (`dark`) | `[]` | `0 → 0` (no `CP-5` falhou por CSP) |
| 5 | `UX e axe-core: 768px, Claro` | `/files` (catálogo com 3 entradas; após abrir/fechar gaveta) | `768×900` | Claro (`light`) | `[]` | `0 → 0` (no `CP-5` falhou por CSP) |
| 6 | `UX e axe-core: 768px, Escuro` | `/files` (catálogo com 3 entradas; após abrir/fechar gaveta) | `768×900` | Escuro (`dark`) | `[]` | `0 → 0` (no `CP-5` falhou por CSP) |
| 7 | `UX e axe-core: 1024px, Claro` | `/files` (catálogo + `Sidebar` desktop visível) | `1024×900` | Claro (`light`) | `[]` | `1` (`label-content-name-mismatch`) `→ 0` |
| 8 | `UX e axe-core: 1024px, Escuro` | `/files` (catálogo + `Sidebar` desktop visível) | `1024×900` | Escuro (`dark`) | `[]` | `1` (`label-content-name-mismatch`) `→ 0` |
| 9 | `UX e axe-core: 1280px, Claro` | `/files` (catálogo + `Sidebar` desktop visível) | `1280×900` | Claro (`light`) | `[]` | `1` (`label-content-name-mismatch`) `→ 0` |
| 10 | `UX e axe-core: 1280px, Escuro` | `/files` (catálogo + `Sidebar` desktop visível) | `1280×900` | Escuro (`dark`) | `[]` | `1` (`label-content-name-mismatch`) `→ 0` |
| 11 | `UX e axe-core: 1366px, Claro` | `/files` (catálogo + `Sidebar` desktop sem rolagem horizontal) | `1366×900` | Claro (`light`) | `[]` | `1` (`label-content-name-mismatch`) `→ 0` |
| 12 | `UX e axe-core: 1366px, Escuro` | `/files` (catálogo + `Sidebar` desktop sem rolagem horizontal) | `1366×900` | Escuro (`dark`) | `[]` | `1` (`label-content-name-mismatch`) `→ 0` |
| 13 | `CP-5H: menu móvel bloqueia a rolagem sem estilos injetados e fecha pelo fundo` | `/about` **com diálogo modal do menu móvel aberto** (`Brand` completo + `NavList` + fundo inerte) | `360×500` | Sistema | Asserção direta `expect(...).toEqual([])` (sem anexo `axe.json`) | `(novo no CP-5H) → 0` |

Em todos os 12 anexos `layout.json` do `CP-5H`, `page === viewport` (`360`, `640`, `768`, `1024`, `1280` e `1366 px`, comprovando ausência de transbordamento horizontal do documento; a rolagem horizontal fica contida na região focável da tabela de `360` a `1280 px` e zera em `1366 px`) e `reduce === true` (`prefers-reduced-motion: reduce` ativo com `transitionDuration <= 0.00001 s`). No teste 31, o reflow a `320 px` CSS em `/sessions/{id}` também confirmou `[scrollWidth, clientWidth] == [320, 320]`.

### 7.2 Consolidação dos eventos observados de CSP, exceções JS e tráfego de rede (Item 7)

Dados extraídos diretamente pelo auditor de todos os anexos `observacao.json` em `/tmp/neuropilot-cp5-native.EQOMT0/results.json` (`31` testes) e `/tmp/neuropilot-cp5h-native.KJeAcv/results.json` (`32` testes):

| Métrica / Evento instrumentado | Pré-hardening (`CP-5`, 31 testes) | Pós-hardening (`CP-5H`, 32 testes) | Observação auditada |
| --- | ---: | ---: | --- |
| Violações de CSP (`securitypolicyviolation` / `event: "CSP"`) | `6` | **`0`** | Zero violações de CSP em todas as rotas, viewports, temas e interações |
| Exceções JavaScript não tratadas (`pageerror`) | `0` | **`0`** | Zero exceções em runtime |
| Mensagens de console (`event: "console"`) | `9` (`6` CSP + `3` induzidas) | **`3`** (`0` CSP + `3` induzidas) | Apenas os 3 erros induzidos da Seção 6.3; zero `warning`/`log`/`info` |
| Requisições externas **tentadas** (`externalAttempts` / `external-attempt`, HTTP + WS) | `0` | **`0`** | Interceptadores `context.route("**/*")` e `context.routeWebSocket("**/*")` |
| Requisições externas **bloqueadas** (`external-blocked`, HTTP + WS) | `0` | **`0`** | Nenhum bloqueio acionado porque nenhuma tentativa externa ocorreu |
| Requisições externas **concluídas** (`finished` com origem `!= http://127.0.0.1:<porta>`) | `0` | **`0`** | `100%` dos eventos de URL pertencem a `http://127.0.0.1:43999` (`CP-5H`) |
| Requisições same-origin registradas (`request`, método `GET`) | `226` | **`231`** | Exclusivamente `GET` para rotas da SPA, `/assets/*` e `/api/v1/*` |
| Respostas same-origin registradas (`response`) | `218` (`216×200`, `1×404`, `1×503`) | **`227`** (`225×200`, `1×404`, `1×503`) | `404` de `/inexistente` e `503` sintético do teste `http-error` |
| Requisições same-origin concluídas (`finished`) | `196` | **`201`** | Todas em `http://127.0.0.1` |
| Falhas/cancelamentos same-origin (`failed`) | `10` (`9×ERR_ABORTED`, `1×ERR_FAILED`) | **`10`** (`9×ERR_ABORTED`, `1×ERR_FAILED`) | `8` `ERR_ABORTED` de `favicon.svg` durante `page.reload()`, `1` `ERR_ABORTED` do teste de cancelamento ao sair de `/files` e `1` `ERR_FAILED` do teste offline induzido |

---

## 8. Integridade das fixtures administrativas sintéticas (Item 10)

A auditoria das três camadas de fixtures confirma conformidade integral com `A07` e ausência de dados reais ou efeitos colaterais:

1. **Fixtures Python ([tests/test_dashboard_static.py](../tests/test_dashboard_static.py#L41-L80)):** HTML e assets sintéticos escritos à mão em `tmp_path` (`app.js`, `app.css`, `icon.svg`, `pixel.png`, `font.woff2`, `favicon.ico`, `chunks/page-Ab_1.js` e sentinelas `SEGREDO-SINTETICO-FORA-DE-ASSETS` para testes negativos de travessia/symlink/FIFO), combinados com a fábrica sintética `Session` sob as barreiras `forbid_external_activity` e `forbid_tools_and_sensors`. `test_static_requests_have_no_side_effects` comprova `tree_snapshot(tmp_path)` inalterado após `GET` e `HEAD`.
2. **Fixtures Vitest ([api.ts](../frontend/tests/fixtures/api.ts), [pages.ts](../frontend/tests/fixtures/pages.ts), [server.ts](../frontend/tests/fixtures/server.ts)):** UUIDs exclusivamente artificiais (`00000000-0000-4000-8000-000000000001`, `...000a`–`...000d`, `...00ee`, `...00ff` e `entrada-sintetica`), datas `2000-01-01...`, versões `0.0.0-synthetic`, codecs/ferramentas sintéticos e digests repetidos (`sha256:aaaa...`). A rede real permanece bloqueada por padrão em [setup.ts](../frontend/tests/setup.ts#L77-L80), e [contracts.test.ts](../frontend/tests/contracts/contracts.test.ts#L24-L45) valida automaticamente que os literais TypeScript (`ErrorCode`, `PairStatus`, `Availability`, `Verdict`, `SessionState`) e `ROUTE_PATTERNS` coincidem com o código-fonte Python do backend. *(Detalhe menor informativo: em `api.ts:80–92`, `sessionDetailFallback` traz `status: "valid"` com `manifest: null` para testes isolados de fallback do `CP-3`, enquanto `detailFallback` em `pages.ts:362–384` modela o `manifest` v2 completo conforme o backend real.)*
3. **Fixture Playwright E2E ([dashboard_fixture.py](../frontend/tests/e2e/dashboard_fixture.py)):** cria diretório descartável em `/tmp` usando as funções reais `validate_config`, `new_manifest` e `validate_manifest` (`2` sessões `v1` em estado `created` com UUIDs `...0001` e `...0002`, mais `1` diretório `...0003` com `manifest.json` contendo `"{"` inválido, sem mídia e sem captura/FFmpeg). Em [dashboard.spec.ts](../frontend/tests/e2e/dashboard.spec.ts#L50-L60), o teardown do worker compara o snapshot recursivo SHA-256 da raiz antes e depois de toda a suíte (`expect(await snapshot(root), "integridade das fixtures").toEqual(before)`) e remove o diretório temporário. O auditor também reproduziu essa verificação em Python com `DashboardServer` real em loopback (`6` entradas com SHA-256 idênticos antes e depois e zero vazamento de caminhos do host).

---

## 9. Achados classificados, limitações da instrumentação e lacunas documentais (Item 9)

Não foram encontrados achados `CRITICAL`, `HIGH`, `MEDIUM` ou `LOW` bloqueadores. Os achados abaixo documentam lacunas documentais pós-consolidação, oportunidades opcionais de defesa em profundidade/polimento e fronteiras metodológicas da instrumentação:

### `I5B-01` — `LOW` (não bloqueador · Documental)
**Título:** Relatórios `I5B_HARDENING_REPORT.md` e `I5B_IMPLEMENTATION_REPORT.md` permanecem no estado pré-execução nativa do `CP-5H` (`INCOMPLETE`), e a etapa `RED` do `CP-5H` tem cronologia TDD parcialmente documentada.
- **Evidência:** [I5B_HARDENING_REPORT.md](I5B_HARDENING_REPORT.md#L3) (`L3`, `L13-L38`) e [I5B_IMPLEMENTATION_REPORT.md](I5B_IMPLEMENTATION_REPORT.md#L8870-L8872) foram gravados antes da execução nativa final do operador (`/tmp/neuropilot-cp5h-native.KJeAcv`, iniciada em `2026-12-11T12:38:41.313Z`) e ainda registram `Veredito CP-5H: INCOMPLETE`, com os resultados E2E pós-correção residindo em `/tmp/neuropilot-cp5h-native.KJeAcv/results.json` (diretório temporário volátil). Adicionalmente, conforme já apontado em `I5B_HARDENING_REPORT.md:15`, a execução intermediária pelo Sonnet que criou `hardening.test.tsx` (4 casos) e o 32º caso de `dashboard.spec.ts` não deixou log literal persistido da falha `RED` anterior à edição do código. Outrossim, [AGENTS.md](../AGENTS.md#L7) e [ROADMAP.md](../ROADMAP.md) conservam referências históricas pré-`c641e56` (intencionalmente não tocadas durante o I5b por serem arquivos protegidos reservados ao `CLOSE` segundo `D-I5B-08`).
- **Impacto:** Baixo e exclusivamente documental/histórico. A comprovação técnica pós-hardening está integralmente suprida pela evidência nativa do operador auditada nesta revisão (`32/32` em `14,01 s`) e pelas reproduções independentes do auditor (`1037/1037` Python, `480/480` Vitest, `13/13` classificador, `typecheck` e `build` reprodutível), ora persistidas permanentemente neste `docs/I5B_AUDIT.md`. A cronologia TDD parcial do `CP-5H` não afeta a validade funcional nem a cobertura de regressão atual.
- **Recomendação:** Preservar explicitamente a cronologia TDD parcialmente documentada do `CP-5H` como limitação histórica conhecida (sem reconstituição artificial) e, na etapa `CLOSE` (quando autorizada pelo operador humano, `D-I5B-08`), reconciliar os seis documentos vigentes referenciando os resultados finais auditados neste `docs/I5B_AUDIT.md`.

### `I5B-02` — `LOW` (não bloqueador · Defesa em profundidade / CSP)
**Título:** Primitivo não utilizado `frontend/src/components/ui/select.tsx` encapsula `@radix-ui/react-select`, que injeta `<style>` em runtime e violaria `style-src 'self'` caso importado no futuro.
- **Evidência:** [select.tsx](../frontend/src/components/ui/select.tsx#L1-L73) exporta `SelectContent` sobre `@radix-ui/react-select@2.4.4`. A inspeção direta pelo auditor em `frontend/node_modules/@radix-ui/react-select/dist/index.mjs` confirmou a presença tanto de `dangerouslySetInnerHTML` (injeção de `<style>` para ocultar barras de rolagem de `[data-radix-select-viewport]`) quanto de `RemoveScroll` (`react-remove-scroll-bar`, mesmo mecanismo causador do `CP5-F01`). Como as páginas operacionais adotaram `<select>` nativo (`CP3-D05` em `SessionsPage.tsx` e `SessionPicker.tsx`), o Vite elimina `select.tsx` por *tree-shaking* do bundle final (`dist/assets/index-1N3Qy3Yr.js`), não havendo qualquer impacto ou violação atual. Paralelamente, 3 dependências diretas aprovadas no `CP-1B` (`@radix-ui/react-select`, `recharts`, `react-is`) e o componente [ExperimentalBanner.tsx](../frontend/src/components/domain/ExperimentalBanner.tsx) permanecem sem uso operacional (`CP4-D04`, `CP4-D09`).
- **Impacto:** Zero impacto no build ou na execução atual; risco latente apenas para manutenções futuras, pois `tests/components/ui.test.tsx` exercita `ui/select.tsx` em `jsdom` (onde a CSP não é aplicada), podendo induzir um desenvolvedor futuro a reutilizá-lo sem perceber a incompatibilidade com `style-src 'self'`.
- **Recomendação:** Tratar como dívida técnica opcional não bloqueadora; em eventual manutenção futura autorizada do frontend, adicionar comentário explícito de restrição CSP em `select.tsx` (ou remover primitivos/dependências sem uso operacional).

### `I5B-03` — `LOW` (não bloqueador · Acessibilidade e polimento de código)
**Título:** Ausência de espaço literal entre elementos `<span>` irmãos na variante desktop de `Brand.tsx` e detalhe menor de estilo/comentário em `dialog.tsx`.
- **Evidência:** Em [Brand.tsx](../frontend/src/components/layout/Brand.tsx#L27-L31), os três elementos `<span>` (`{APP_NAME}`, `{APP_TAGLINE}` e `: ir para a visão geral`) são adjacentes no JSX sem `{" "}` separador (ao contrário de [EnvironmentStatus.tsx](../frontend/src/components/layout/EnvironmentStatus.tsx#L57), que inclui espaço explícito entre `<span>{label}</span>` e `<span className="sr-only">{technical}</span>`). No cálculo DOM de nome acessível sem inserção de espaço por layout, as palavras colam como `"NeuroPilotLocal Observability Studio: ir para a visão geral"` (evidenciado pela regex `\s*` em [hardening.test.tsx](../frontend/tests/components/hardening.test.tsx#L42)). Em [dialog.tsx](../frontend/src/components/ui/dialog.tsx#L39-L46), o comentário cita `styles/index.css` em vez de `styles/globals.css`, e o overlay usa `style={{ pointerEvents: "auto" }}` (mutação CSSOM permitida por `style-src 'self'`, porém substituível pela classe utilitária estática `pointer-events-auto`).
- **Impacto:** Cosmético/baixo. O `axe-core` aprova sem violações (`0` nos 13 cenários em Chrome e em toda a suíte `jsdom`) e a CSP não é violada em navegador real, mas tecnologias assistivas podem pronunciar `"NeuroPilotLocal"` como vocábulo único na variante desktop.
- **Recomendação:** Dívida técnica opcional não bloqueadora; caso haja ciclo futuro de manutenção frontend autorizado, inserir `{" "}` entre os `<span>` de `Brand.tsx`, atualizar o nome do arquivo CSS no comentário e substituir `style={{ pointerEvents: "auto" }}` por `pointer-events-auto` em `dialog.tsx`.

### `I5B-04` — `INFORMATIONAL` (Instrumentação de acessibilidade e mídia)
**Título:** Escopo das rotas auditadas por `axe-core` em navegador real, temporização da amostra de cores em `layout.json` e reprodução efetiva de mídia não validada.
- **Evidência:**
  1. Em [dashboard.spec.ts](../frontend/tests/e2e/dashboard.spec.ts#L219-L273), os 13 cenários `axe-core` em Chrome real executam sobre `/files` (12 cenários, após fechar o menu móvel, com anexo `axe.json`) e `/about` com o menu móvel aberto (1 cenário, `360×500`, asserção direta sem anexo `axe.json`), utilizando a fixture mínima de [dashboard_fixture.py](../frontend/tests/e2e/dashboard_fixture.py) (apenas manifestos `v1` `created` e `{` inválido, sem `report.json` consistente). As visões ricas de dados consolidados (`/`, `/sessions/:id` com `report_projection`, `/integrity/:id`, `/resources/:id` e `/playback/:id` com `<video>`) são auditadas por `axe-core` em `jsdom` ([tests/pages/a11y.test.tsx](../frontend/tests/pages/a11y.test.tsx), `28` cenários, onde `color-contrast` permanece desativada e complementada pelos `58` testes algébricos de [contrast.test.ts](../frontend/tests/unit/contrast.test.ts)).
  2. Em `layout.json` do `CP-5H`, 4 dos 6 cenários `Escuro` (`768px`, `1024px`, `1280px` e `1366px`) registraram `foreground: "rgb(15, 23, 42)"` e `background: "rgb(248, 250, 252)"` (cores do tema claro) em `getComputedStyle(document.body)` imediatamente após pressionar `Space` no rádio de tema sob `prefers-reduced-motion: reduce` (`transition-duration: 0.01ms !important` em `globals.css:207`), embora `html[data-theme="dark"]` estivesse ativo e as etapas seguintes (`catalogo.png` e `axe.run()`) operassem sobre o tema escuro aplicado.
  3. Sem fixture sintética de vídeo na suíte E2E, a reprodução efetiva de mídia em navegador (`<video>`, streaming `206 Range` sob `MEDIA_SECURITY_POLICY` e decodificação de contêiner/codec pelo Chrome/Firefox) permanece **não validada** em navegador real (coberta apenas em nível de contrato HTTP em `test_dashboard_static.py` e simulação DOM em `tests/pages/playback.test.tsx`).
  4. Leitor de tela real (Orca), zoom nativo do navegador (200%–400%, aproximado por reflow a `320 px` CSS) e dicas `Tooltip` em dispositivos exclusivamente sensíveis ao toque (`CP4-D05`, cujos valores técnicos permanecem disponíveis em `/about` e para leitores de tela) não foram validados manualmente.
- **Impacto:** Informativo. Todas essas fronteiras respeitam estritamente as autorizações do I5b, que vedam gerar mídia real/FFmpeg e proíbem declarar conformidade integral WCAG 2.1 AA apenas com base em verificações automatizadas.
- **Recomendação:** Manter essas limitações explicitamente documentadas no encerramento do I5 (`CLOSE`), sem declarar conformidade integral WCAG 2.1 AA nem validação de reprodução real de vídeo em navegador.

### `I5B-05` — `INFORMATIONAL` (Premissas operacionais e fronteiras de observação de rede)
**Título:** Limitações conhecidas de confinamento estático (`CP-2`) e alcance dos interceptadores de rede em navegador (`CP-5`).
- **Evidência:**
  1. Conforme registrado e aceito arquiteturalmente no encerramento do `CP-2` (`CP2-01` e `CP2-02`), `_read_static` ([dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L110-L132)) impede symlinks e FIFOs abaixo de `static_dir` via `O_NOFOLLOW | O_NONBLOCK` + `S_ISREG`, porém: (a) os diretórios ancestrais de `static_dir` dependem de `reject_symlinks(directory)` antes de `os.open`, restando janela TOCTOU nos ancestrais; (b) `validate_server_config` não verifica sobreposição entre `--root` e `--static-dir`; (c) `_read_static` não verifica `st_nlink == 1` contra hard links dentro de `assets/`.
  2. Em [dashboard.spec.ts](../frontend/tests/e2e/dashboard.spec.ts#L68-L112), a observação de rede cobre requisições HTTP(S) e WebSocket do contexto Playwright (reforçada por `serviceWorkers: "block"`, `--disable-background-networking` e `--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1`), mas não substitui captura de pacotes no nível do sistema operacional; além disso, as 6 verificações HTTP negativas via `node:http.request` (`L198-L216`) são validadas por asserções diretas fora de `observacao.json`, e o inspetor estático `inspect-dist.mjs` analisa apenas literais textuais no bundle.
- **Impacto:** Informativo e controlado pela premissa operacional obrigatória aprovada no `CP-2` (*"`--static-dir` deve conter exclusivamente artefatos públicos de build, ser separado da raiz de sessões e não conter arquivos privados nem vínculos com dados privados"*).
- **Recomendação:** Na consolidação documental do `CLOSE`, documentar expressamente no `README.md` e em `docs/ARCHITECTURE.md` a premissa operacional obrigatória de uso de `--static-dir`.

---

## 10. Limitações conhecidas preservadas

Ficam integralmente preservadas, sem reinterpretação ou promoção indevida:

1. **`experimental_evaluation = "not_evaluated"`:** o I5b é exclusivamente interface administrativa local somente leitura; nenhum critério experimental `CA-*` foi avaliado (CA-04 integral, experimento de 600 s e generalização de CA-07 permanecem pendentes de fases futuras autorizadas).
2. **Reprodução efetiva de mídia em navegador não validada:** validada apenas a interface de indisponibilidade/bloqueio em navegador real, o tratamento DOM de `MediaError` (`1..4`) em Vitest e o cabeçalho `MEDIA_SECURITY_POLICY` (`200`/`206`) em `pytest`; nenhum vídeo real ou sintético foi reproduzido em navegador, e a compatibilidade nativa com MKV/H.264 depende do navegador do operador (sem remux ou transcodificação).
3. **Cronologia TDD parcialmente documentada no `CP-5H`** e histórico **`INCOMPLETE` das execuções pytest do Codex no sandbox** (supridas por execuções nativas do operador e, nesta auditoria, pela reprodução independente de `1037 passed in 9.74s` pelo auditor) e do **Checkpoint A do I5a** (`Historical evidence unavailable`, aceito em `D01`).
4. **Acessibilidade:** WCAG 2.1 AA permanece objetivo de projeto com ampla verificação automatizada (`58` pares de contraste algébrico, `28` + `24` cenários `axe-core` em `jsdom` e `13` cenários `axe-core` em Chrome real sem violações), **sem declaração de conformidade integral WCAG 2.1 AA** (pendentes leitor de tela real, zoom nativo 200%–400% e amostragem abrangente de contraste renderizado).
5. **Limitações herdadas de incrementos anteriores e do `CP-2`:** `I4B-06` (`SessionStorage.read` sem limite próprio e janela TOCTOU residual entre leituras), página mínima `INDEX_HTML` sem `--static-dir` mantendo texto histórico do I5a, e premissa operacional de separação e ausência de hard links em `--static-dir`.

---

## 11. Conclusão e próximos passos condicionados à decisão humana

Com **0 achados bloqueadores** (`0 CRITICAL`, `0 HIGH`, `0 MEDIUM` e `0 LOW` bloqueadores), preservação comprovada dos **73 hashes protegidos**, das dependências congeladas (`requirements*.txt`, `package.json`, `package-lock.json`), da versão `0.5.0`, da CSP estrita (`script-src 'self'; style-src 'self'`) e aprovação verificada em todas as suítes (`1037/1037` Python, `480/480` Vitest, `13/13` classificador, `typecheck`, `build` reprodutível e `32/32` Playwright em evidência nativa do operador), o auditor independente emite o veredito **`APPROVED`** para a interface administrativa local **I5b**.

**Gate humano obrigatório:** nenhuma alteração adicional, consolidação documental (`CLOSE`), alteração de versão (`0.5.0 → 0.6.0`), operação Git (`stage`/`commit`/`push`) ou abertura do `I6` foi iniciada. Aguarda-se decisão e autorização específica do operador humano para qualquer etapa posterior.

## Registro posterior — decisão humana de encerramento

Este adendo registra o aceite humano do parecer **APPROVED**. As observações e conclusões acima permanecem como emitidas na auditoria independente. I5B-01 foi tratado por reconciliação documental; I5B-02 e I5B-03 são dívidas técnicas aceitas; I5B-04 e I5B-05 permanecem como limitações e premissas aceitas. A aprovação cobre 1.530 testes reproduzidos pelo auditor e 32 Playwright do operador inspecionados pelo auditor. [Decisão e disposições](I5B_AUTHORIZATION.md#decisão-humana--close-documental-do-i5b) · [Encerramento](I5B_IMPLEMENTATION_REPORT.md#estado-vigente--close-documental-do-i5b).
