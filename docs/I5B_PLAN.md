# NeuroPilot — Plano Técnico Consolidado do I5b: Frontend do Dashboard Local

- **Natureza deste documento:** planejamento técnico definitivo e consolidado do **I5b (Frontend do Dashboard Local)**, incorporando integralmente as oito decisões arquiteturais aprovadas (**`D-I5B-01` a `D-I5B-08`**), os sete ajustes obrigatórios (**`A01` a `A07`**) e a sequência definitiva de checkpoints (**`CP-0`** a **`CLOSE`**) sobre o rascunho histórico preservado intacto em [I5B_PLAN_draft.md](I5B_PLAN_draft.md) e em consonância com [I5_PLAN.md](I5_PLAN.md) e [I5A_FINAL_AUDIT.md](I5A_FINAL_AUDIT.md).
- **Estado de autorização:** **exclusivamente consolidação documental do planejamento.** A aprovação deste plano **não autoriza automaticamente** a execução do `CP-0`, nenhuma instalação de dependências, nenhuma modificação de código/testes/outros documentos nem operações Git. Cada checkpoint ou bloco autorizado exigirá autorização humana específica conforme a Seção 12.
- **Escopo estrito (`A01`, `A07`):** interface web administrativa genérica de observabilidade local, 100% offline e somente leitura sobre os contratos já entregues e auditados no **I5a / I5a.1**, utilizando exclusivamente fixtures genéricas sintéticas, preservando `__version__ = "0.5.0"` durante todo o I5b (elevação para `0.6.0` reservada ao encerramento final do I5), `experimental_evaluation = "not_evaluated"`, [requirements.txt](../requirements.txt) e [requirements-dashboard.txt](../requirements-dashboard.txt).

---

## 1. Baseline de referência e proveniência

### 1.1 Baseline de referência preservada

- **Branch:** `main`.
- **HEAD:** `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274` (`feat(dashboard): implement local backend and security hardening`).
- **Versão da aplicação:** `0.5.0` ([__init__.py](../src/neuropilot_local/__init__.py#L3)).
- **Suíte anterior:** `921` testes Python anteriormente aprovados (`-W error -p no:cacheprovider`).
- **Estado do I5a/I5a.1:** concluído, auditado independentemente com parecer **`APPROVED`** ([I5A_FINAL_AUDIT.md](I5A_FINAL_AUDIT.md): `4/4 RESOLVED`, `0` novos achados) e versionado em `c641e56`.
- **Avaliação experimental:** `experimental_evaluation = "not_evaluated"`.

### 1.2 Separação de categorias de evidência

- **Observado diretamente pelo agente nesta sessão (leitura de arquivos):**
  - `.git/HEAD` aponta para `refs/heads/main`; `.git/refs/heads/main` e `.git/refs/remotes/origin/main` apontam ambos para `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`.
  - `__version__ = "0.5.0"` em [__init__.py](../src/neuropilot_local/__init__.py#L3); [requirements-dashboard.txt](../requirements-dashboard.txt) contém 10 pacotes fixados (`fastapi==0.167.0`, `pydantic==2.14.4`, `uvicorn==0.56.0`, `starlette==1.10.0` e transitivas); [requirements.txt](../requirements.txt) intacto.
  - [I5A_FINAL_AUDIT.md](I5A_FINAL_AUDIT.md) registra parecer `APPROVED` e `921 passed in 8.69s` reproduzidos pelo auditor independente.
  - Desvio documental pré-commit observado em [AGENTS.md](../AGENTS.md#L7) e [ROADMAP.md](../ROADMAP.md#L158) (*"Versionamento do I5a/I5a.1 permanece pendente de aprovação humana"*), anterior ao commit `c641e56`, cuja reconciliação foi aprovada em `D-I5B-08` para execução no checkpoint autorizado.
  - [I5B_PLAN_draft.md](I5B_PLAN_draft.md) preservado integralmente sem modificações.
- **Evidências históricas fornecidas pelo operador humano (não reproduzidas pelo agente nesta sessão):**
  - `working tree clean` antes da criação dos arquivos de planejamento do I5b; alinhamento `main` / `origin/main`; `921 passed` (`9.10s` no terminal nativo); `Node.js v22.18.0`, `npm 10.9.3`, `/usr/bin/google-chrome` e `/usr/bin/firefox` disponíveis.
- **Limitação ambiental conhecida e preservada (bloqueio do launcher do Antigravity):**
  - Nesta sessão do agente, a execução de comandos via shell no sandbox permanece indisponível antes do spawn (`fork/exec /home/felipe/.local/bin/agy.1796901864526454472.old: no such file or directory`).
  - Por esse motivo, **nenhuma** verificação via shell (`git status`, `git diff --check`, `git rev-parse HEAD`, `pytest`, `node`, `npm`, `pip check`) foi executada nesta sessão.
  - A confirmação viva da baseline, dos hashes dos arquivos protegidos, do estado do Git, das versões de runtime e da reprodução integral dos **921 testes Python** (`A06`) é responsabilidade obrigatória do **`CP-0`**.
- **Limitação histórica preservada (Codex em I5a.1):**
  - A execução anterior do Codex em I5a.1 permanece classificada como `INCOMPLETE` (interrupção após 57 aprovações em `test_health`, causa raiz não confirmada, não reproduzida em terminal nativo).

---

## 2. Contratos disponíveis no backend (verificados no código real do I5a/I5a.1)

Contratos verificados diretamente em [dashboard_schemas.py](../src/neuropilot_local/dashboard_schemas.py), [dashboard_api.py](../src/neuropilot_local/dashboard_api.py), [dashboard_service.py](../src/neuropilot_local/dashboard_service.py), [dashboard_server.py](../src/neuropilot_local/dashboard_server.py) e [cli.py](../src/neuropilot_local/cli.py):

### 2.1 Rotas efetivamente existentes (`GET` e `HEAD` apenas; demais métodos retornam `405`)

| Rota | Modelo de resposta | Regras e detalhes reais do código |
| --- | --- | --- |
| `/api/v1/health` | `Health` | `{status: "ok", read_only: true, version: str, experimental_evaluation: "not_evaluated"}` |
| `/api/v1/about` | `About` | `{version, python, read_only: true, schemas: {manifest: [1,2,3], quality: 1, resources: 1, report: 1}, limits: {read_limits, catalog_limits, response_limits, pagination}, known_limitations: string[], warnings_and_limitations: string[], experimental_evaluation: "not_evaluated"}` |
| `/api/v1/overview` | `Overview` | `{total_entries, valid_entries, invalid_entries, catalog_truncated, max_catalog_entries, by_state, report_pair, reports_considered, inconsistencies_total, technical_integrity_only: true, technical_verdicts: Record<"integrity"\|"completeness"\|"conformance"\|"reproducibility", VerdictCounts>, note, experimental_evaluation}` |
| `/api/v1/sessions` | `SessionPage` | Query params estritos (sem chaves duplicadas ou extras): `state` (`created\|recording\|stopping\|completed\|failed\|interrupted\|invalid`), `report_status` (`absent\|missing_json\|missing_markdown\|invalid_json\|invalid_markdown\|mismatch\|consistent`), `search` (`^[0-9a-f-]{1,36}$` — **somente minúsculas hex/hífen**), `limit` (`1..200`, padrão `50`), `offset` (`>= 0`, padrão `0`). **Ordem real:** lexicográfica por nome do diretório (`_names()`), não por `created_at`. |
| `/api/v1/sessions/{session_id}` | `SessionDetail` | Valida UUID v4 (`400 invalid_session_id`, `404 session_not_found`). Retorna `200` mesmo para sessão com `status: "invalid"` (manifesto corrompido). `report_projection` só vem preenchido quando `report_pair.status == "consistent"` e o `report.json` revalidado pertence à sessão; caso contrário vem `null` com `report_unavailable_reason` e `fallback_note`. |
| `/api/v1/sessions/{session_id}/media` | `StreamingResponse` | `200`, `206 Partial Content`, `416 Range Not Satisfiable`, `409 session_active`, `404 media_not_available`. Extensões suportadas: `.mkv` (`video/x-matroska`), `.mp4` (`video/mp4`), `.webm` (`video/webm`). Chunks de `128 KiB`, `Accept-Ranges: bytes`, `Cache-Control: no-store`. |
| `/api/v1/openapi.json` | JSON OpenAPI | Gerado pelo FastAPI; `/docs` e `/redoc` desabilitados (zero CDN). |
| `/` | HTML mínimo (`INDEX_HTML`) | Sem `<script>` e com `default-src 'none'` quando `static_dir=None`; preservado para `test_index_page_is_minimal_and_offline` em [test_dashboard_api.py](../tests/test_dashboard_api.py#L196-L202). |

- **Explicitamente ausentes no backend e proibidos no I5b (`A01`):** `/api/v1/sessions/{id}/resources/series` (`404`) e `/api/v1/sessions/{id}/report/markdown` (`404`). Toda a UI consome **exclusivamente** as 6 rotas `/api/v1/*` acima, sem adicionar análises de gravações, extração de frames ou visualizações temporais de sessões.
- **Envelope de erro padronizado (`ErrorEnvelope`):** `{error: {code: ErrorCode, message: string}}` (16 códigos estáveis em [dashboard_schemas.py](../src/neuropilot_local/dashboard_schemas.py#L15-L20)).
- **Projeção `ReportProjection` (`REPORT_SPEC` em [dashboard_service.py](../src/neuropilot_local/dashboard_service.py#L153-L216)):** expõe `provenance`, `artifacts`, `quality` (`origin`, `checks`, `summary` incluindo `temporal.intervals_ms` e `temporal.histogram`), `resources` (`origin`, `sampling`, `host`, `gpu`, `metrics` separado em `host_global`/`neuropilot_tree`/`video_growth`, `final_sample`), `storage` (`configured`, `observed`), `missing_information`, `inconsistencies`, `warnings_and_limitations`, `projection_notes`, `execution`.

---

## 3. Arquitetura consolidada (Frontend)

### 3.1 Estrutura de diretórios (`frontend/`)

```text
frontend/
├── package.json
├── package-lock.json              # Lockfile versionado após CP-1B (Q5, D-I5B-05)
├── tsconfig.json                  # strict: true, noUncheckedIndexedAccess: true
├── vite.config.ts                 # Build estático offline (sem enfraquecer cabeçalhos de segurança — A02)
├── vitest.config.ts               # jsdom, setup RTL + axe
├── playwright.config.ts           # Condicional (D-I5B-06 / Q6), loopback-only com /usr/bin/google-chrome
├── index.html                     # Sem CDN, sem fontes externas, lang="pt-BR"
├── src/
│   ├── main.tsx
│   ├── App.tsx                    # Router + ThemeProvider + ErrorBoundary + AppShell
│   ├── api/
│   │   ├── types.ts               # Contratos TS espelhando dashboard_schemas.py + REPORT_SPEC
│   │   ├── client.ts              # Fetch same-origin, AbortController, parsing de ErrorEnvelope
│   │   └── endpoints.ts           # getHealth, getAbout, getOverview, getSessions, getSessionDetail, mediaUrl
│   ├── hooks/
│   │   ├── useQuery.ts            # Fetch leve com abort, reload, estados loading/error/data
│   │   ├── useTheme.ts            # dark/light + prefers-color-scheme + localStorage (sem rede)
│   │   └── useSessionParams.ts    # Sincronização de filtros/paginação/sessionId via URL
│   ├── lib/
│   │   ├── format.ts              # Formatação de bytes, segundos, percentuais, timestamps, null -> "—"
│   │   ├── utils.ts               # cn() (clsx + tailwind-merge)
│   │   └── guards.ts              # Validação leve de UUID/search hex antes de enviar à API
│   ├── styles/
│   │   └── globals.css            # Tokens CSS (light/dark), fontes do sistema, tabular-nums
│   ├── components/
│   │   ├── ui/                    # Primitivos shadcn/ui seletivos (Card, Badge, Table, Tabs, Select, Tooltip, Button, Alert)
│   │   ├── layout/                # AppShell, Sidebar, TopBar, MobileNav, SkipLink
│   │   └── domain/                # ExperimentalBanner, StatusBadge, NullableValue, ArtifactAvailabilityTable,
│   │                              # InconsistenciesTable, MissingInfoTable, FallbackNotice,
│   │                              # LoadingState, EmptyState, ErrorState, ChartCard (com alternativa tabular)
│   └── pages/
│       ├── OverviewPage.tsx       # /
│       ├── SessionsPage.tsx       # /files (Catálogo paginado + filtros)
│       ├── SessionDetailPage.tsx  # /sessions/:sessionId (hub administrativo)
│       ├── IntegrityPage.tsx      # /integrity e /integrity/:sessionId
│       ├── ResourcesPage.tsx      # /resources e /resources/:sessionId
│       ├── PlaybackPage.tsx       # /playback e /playback/:sessionId
│       ├── AboutPage.tsx          # /about
│       └── NotFoundPage.tsx       # Fallback interno de rota SPA
└── tests/
    ├── setup.ts                   # jest-dom + matchers axe + limpeza DOM
    ├── fixtures/                  # Exclusivamente payloads sintéticos genéricos (A07)
    ├── unit/                      # format.ts, guards.ts, client.ts (erros/abort)
    ├── components/                # NullableValue, StatusBadge, ChartCard, Theme, AppShell
    ├── pages/                     # Testes RTL + a11y das páginas em todos os estados
    └── e2e/                       # Playwright condicional (D-I5B-06), CSP real (A04) e tráfego externo (A05)
```

### 3.2 Roteamento, camada de API, estado e tratamento de erros

- **Rotas SPA explícitas:**
  - `/` — Overview
  - `/files` — Catálogo de sessões (query params sincronizados na URL: `?state=&report_status=&search=&limit=&offset=`)
  - `/sessions/:sessionId` — Visão administrativa consolidada da sessão (com acesso direto a Integrity, Resources e Playback)
  - `/integrity` e `/integrity/:sessionId` — Integridade técnica reproduzida de `report.json`
  - `/resources` e `/resources/:sessionId` — Estatísticas computacionais consolidadas e armazenamento (sem séries temporais — `A01`)
  - `/playback` e `/playback/:sessionId` — Reprodução manual de mídia compatível
  - `/about` — Versão dinâmica, schemas, limites (`A06` do I5), limitações conhecidas (`I4B-06`) e advertências
- **Camada de acesso à API (`src/api/client.ts`):**
  - Usa exclusivamente caminhos relativos same-origin (`/api/v1/...`), **nunca** URLs absolutas hardcoded.
  - Suporta `AbortSignal` em toda chamada para evitar *race conditions* ao trocar filtros ou sessão rapidamente.
  - Interpreta `ErrorEnvelope` (`{error: {code, message}}`) e diferencia falhas de rede/servidor indisponível (`network_error`) de recusas tipadas (`400`, `403`, `404`, `409`, `500`, `503`).
  - No filtro `search` de `/api/v1/sessions`, normaliza para minúsculas (`trim().toLowerCase()`) e valida contra `^[0-9a-f-]{0,36}$` no cliente com feedback imediato antes de disparar `400 invalid_parameter`.
- **Gerenciamento de estado:** enxuto, sem Redux/Zustand/TanStack Query:
  - **Navegação e filtros:** URL (`react-router-dom` `useSearchParams` / `useParams`).
  - **Leitura assíncrona:** hook leve `useQuery` com `AbortController` e botão explícito `Atualizar`, sem *polling* em segundo plano.
  - **Estado global mínimo:** apenas `ThemeContext` (`light` / `dark`) e seleção da sessão ativa.
- **Tratamento de erros:** `ErrorBoundary` de topo impedindo tela branca, `ErrorState` por seção com código de erro sanitizado e botão "Tentar novamente", e tratamento dedicado de `HTMLMediaElement.error` no player.

---

## 4. Design system e UI/UX

- **Linguagem visual:** observabilidade técnica limpa, alta legibilidade de dados, fontes nativas do sistema (`system-ui`, `ui-monospace` para UUIDs, hashes SHA-256 e códigos), números tabulares (`font-variant-numeric: tabular-nums`) em tabelas e KPIs.
- **Dark mode e light mode:** tokens semânticos em CSS custom properties (`--bg`, `--surface`, `--surface-elevated`, `--border`, `--text-primary`, `--text-muted`, `--accent`, `--status-passed`, `--status-failed`, `--status-inconclusive`, `--status-unavailable`, `--status-warning`), inicializados por `prefers-color-scheme` com alternador persistido somente em `localStorage`.
- **Diferenciação epistêmica obrigatória na UI (`A01`):**
  1. **Selo permanente no cabeçalho:** `Somente leitura · Loopback` + **`experimental_evaluation: not_evaluated`** (nunca verde de "aprovado").
  2. **Integridade técnica ≠ avaliação experimental:** vereditos `passed`/`failed`/`inconclusive` de `quality.json` exibem sempre o rótulo explícito *"Integridade técnica (reproduzida de quality.json) — não equivale a critério CA-*"*.
  3. **`null` ≠ `0`:** componente dedicado `<NullableValue>` renderiza `null`/`undefined` como `—` + badge `Indisponível` (com motivo em tooltip/subtexto), enquanto `0` numérico renderiza `0` com unidade explícita (`0 bytes`, `0.0%`).
  4. **Separação visual de grupos de recursos:** seções/cartões distintos para **Máquina (global — inclui outros processos)**, **Árvore NeuroPilot (FFmpeg incluído)**, **Crescimento do vídeo**, **Amostra final (fora das estatísticas)** e **Armazenamento**.
- **Estados obrigatórios:** `LoadingState` (skeletons sem layout shift), `EmptyState`, `UnavailableState` (`report_projection === null` exibindo `report_unavailable_reason` + `fallback_note` com comando CLI `report`, sem fabricar métricas) e `ErrorState` (código + mensagem sanitizada + recarregar).
- **Responsividade e acessibilidade (WCAG 2.1 AA):**
  - Layout fluido de 360 px até 1920 px+, sidebar fixa em desktop e drawer acessível com foco preso/ESC em viewports estreitas.
  - Contraste ≥ 4,5:1 em ambos os temas, link "Pular para o conteúdo principal", landmarks (`<header>`, `<nav>`, `<main>`), `aria-live="polite"`, ícones/textos redundantes em badges (nunca apenas cor) e **alternativa tabular acessível** para todos os gráficos Recharts.

---

## 5. Mapa de páginas e componentes

| Página | Rota | Endpoints consumidos | Componentes principais |
| --- | --- | --- | --- |
| **Overview** | `/` | `GET /api/v1/overview`, `GET /api/v1/health` | `KpiGrid` (total, válidas, inválidas, relatórios consistentes, inconsistências), `StateDistributionChart` (Recharts barras por `by_state`), `ReportPairSummary` (`report_pair`), `TechnicalVerdictsChart` (Recharts barras de `technical_verdicts` com nota `technical_integrity_only`), alerta de `catalog_truncated`, atalhos para `/files`. |
| **Catálogo (Files)** | `/files` | `GET /api/v1/sessions` | `SessionsFilterBar` (`state`, `report_status`, `search` hex prefixo, `limit` 25/50/100/200), aviso explícito de ordenação por UUID e de `catalog_truncated`, `SessionsTable` (`valid` e `invalid` com `error` sanitizado, badges de estado e `report_pair_status`, links para Detalhe/Integrity/Resources/Playback), `PaginationBar` (`offset`, `total`, `has_more`). |
| **Detalhes Administrativos** | `/sessions/:sessionId` | `GET /api/v1/sessions/{id}` | `SessionHeader` (UUID, schema v1/v2/v3, estado, `created_at`, navegação para Integrity/Resources/Playback), `ManifestSummaryCard` (`configuration` sem `sessions_root`, `versions`, `recording`, `monitoring`), `ArtifactAvailabilityTable` (`manifest`, `quality`, `resources`, `video`), `ReportPairCard` (`status` + `reason`), `FallbackNotice` quando `report_projection == null`, `ProvenanceTable`, `MissingInfoTable`, `InconsistenciesTable`, `ProjectionNotesAlert`. |
| **Integridade** | `/integrity/:sessionId?` | `GET /api/v1/sessions` (seletor) + `GET /api/v1/sessions/{id}` | `SessionPicker`, `FallbackNotice` se sem `report_projection`, `QualityOriginBanner` (`analysis_digest`, `reproduced_without_reinterpretation`), `VerdictCards` (integridade, completude, conformidade, reprodutibilidade + justificativas/notas), `ConformanceItemsTable` (`codec`, `resolution`, `duration`), `ContainerStreamSummary`, `PacketsVsDecodePanel` (separação explícita + `dts_missing` informativo), `IntervalHistogramChart` (Recharts sobre `temporal.histogram` já consolidado + tabela) e `IntervalStatsTable` (`min`–`max`, `mean`, `stdev`). |
| **Recursos** | `/resources/:sessionId?` | `GET /api/v1/sessions` (seletor) + `GET /api/v1/sessions/{id}` | `SessionPicker`, `FallbackNotice` se sem `report_projection`, `SamplingSummaryCards` (`status`, `expected/attempted/written`, `missed`, `temporal_coverage`, `collector_errors`, `errors_by_source`), `HostGpuInfoCards`, 3 blocos isolados (`host_global`, `neuropilot_tree`, `video_growth`) com `ResourceMetricsTable` (unidade, válidas, ausentes, disponibilidade, cobertura efetiva, `min`/`p50`/`p95`/`p99`/`max`, motivos de ausência) + gráficos Recharts **exclusivamente consolidados** (`A01`, sem séries temporais), `FinalSampleCard` (separado das estatísticas) e `StorageCard` (`configured` vs `observed`, `storage_guard`, `budget`). |
| **Reprodução (Playback)** | `/playback/:sessionId?` | `GET /api/v1/sessions` (seletor) + `GET /api/v1/sessions/{id}` + `<video src="/api/v1/sessions/{id}/media">` | `SessionPicker`, `MediaCompatibilityBanner` (`media_info.compatibility_note` sempre visível), `MediaBlockedCard` quando `!playable_allowed` (`blocked_reason` ou `409 session_active`), `VideoPlayerCard` (`<video controls preload="metadata">`, tratamento de erro `HTMLMediaElement` explicando incompatibilidade de MKV/H.264 sem remux), `MediaMetadataPanel` (`artifact_name`, `size_bytes`, `media_type`, resumo de `video_stream` se houver relatório). |
| **About** | `/about` | `GET /api/v1/about`, `GET /api/v1/health` | `VersionCard` (`version` dinâmica, Python, `read_only`), `SupportedSchemasTable`, `LimitsCards` (`read_limits`, `catalog_limits`, `response_limits` + `applies_to`, `pagination` + `note`), `KnownLimitationsList` (incluindo `I4B-06` e MKV/H.264), `WarningsList` e declaração `experimental_evaluation: not_evaluated`. |

---

## 6. Fluxos de interação

1. **Entrada em Overview (`/`):** carrega `/api/v1/overview` e `/api/v1/health`. Se `total_entries === 0`, exibe `EmptyState`; se `catalog_truncated === true`, exibe alerta explícito com `max_catalog_entries`. Clicar em um estado ou atalho navega para `/files` com filtro pré-aplicado.
2. **Busca, filtro e paginação em Files (`/files`):** alterar `state`, `report_status` ou `search` reseta `offset=0` e atualiza a query string da URL; `search` aceita apenas prefixo hex/hífen minúsculo (caracteres inválidos mostram aviso inline sem disparar erro `400`). Clicar numa sessão `valid` ou `invalid` abre `/sessions/:id`.
3. **Sessão sem relatório consistente (Fallback Q3):** quando `report_pair.status !== "consistent"`, a UI exibe metadados administrativos seguros de `manifest`, `artifacts_availability`, o estado exato de `report_pair` e `fallback_note` (orientando o comando CLI `report`), sem fabricar métricas.
4. **Inspeção de Integrity e Resources (`A01`):** com `report_projection` presente, o usuário navega entre sessões pelo `SessionPicker` ou alterna entre Detalhe, Integridade, Recursos e Playback. Valores `null` exibem `— (Indisponível)` com motivo; gráficos Recharts (somente consolidados) possuem alternativa tabular acessível.
5. **Reprodução manual em Playback (`/playback/:id`):** consulta `media_info` antes de montar `<video>`. Se `playable_allowed === false`, bloqueia o player e exibe `blocked_reason`. Se `true`, monta `<video src="/api/v1/sessions/{id}/media" controls preload="metadata">` (consumindo `206 Partial Content` via `Range`). Em `onError`, exibe diagnóstico transparente preservando o arquivo original sem remux.
6. **Alternância de tema e About:** alternador no cabeçalho muda `data-theme="dark"|"light"` localmente sem recarregar dados; `/about` mostra versão dinâmica e limites reais da instância conectada.

---

## 7. Dependências propostas e política de resolução/instalação (`D-I5B-04`, `D-I5B-05`, `A03`)

- **Python (`requirements.txt` e `requirements-dashboard.txt`):** **zero novas dependências Python**; ambos os arquivos permanecem intactos durante todo o I5b.
- **Separação estrita em checkpoints (`D-I5B-04`, `D-I5B-05`, `A03`):**
  1. **CP-1A (Resolução e proposta):** verificar compatibilidade real em `Node.js v22.18.0` / `npm 10.9.3` (sem instalar pacotes nem alterar `node_modules/`), propor a lista fechada de pacotes e versões exatas com `peerDependencies` livres de conflitos (sem `--legacy-peer-deps` e sem `--force`) e **parar para aprovação humana**.
  2. **Aprovação humana explícita:** o operador aprova formalmente o conjunto de pacotes e versões propostas.
  3. **CP-1B (Instalação local e lockfile):** instalar exclusivamente em `frontend/node_modules/` (sem `npm -g`), gerar `frontend/package-lock.json`, atualizar `.gitignore`, verificar zero alterações em `requirements*.txt` e reproduzir os **921 testes Python** (`A06`).

| Categoria | Pacotes candidatos (versões exatas a definir no `CP-1A`) | Justificativa técnica | Verificação obrigatória no `CP-1A` |
| --- | --- | --- | --- |
| **Runtime SPA** | `react`, `react-dom` | Base aprovada (`Q1`) para componentes tipados e testes RTL. | Definir major (`18.3.x` vs `19.x`) compatível com `recharts` e `@radix-ui/*` sem conflito de peerDependencies. |
| **Roteamento** | `react-router-dom` | Rotas explícitas, `useSearchParams` e navegação SPA acessível. | Alinhar major com React selecionado. |
| **Gráficos** | `recharts` | Gráficos declarativos aprovados (`Q1`) apenas para estatísticas consolidadas (`A01`). | Compatibilidade direta sem warnings nem `--legacy-peer-deps`. |
| **UI / Ícones** | `lucide-react`, `clsx`, `tailwind-merge` + primitivos mínimos `@radix-ui/react-tabs`, `@radix-ui/react-select`, `@radix-ui/react-tooltip`, `@radix-ui/react-dialog` | Subconjunto enxuto de shadcn/ui (`Q1`) com acessibilidade WAI-ARIA. | Checar peerDependencies com React selecionado e necessidade técnica de estilos inline (`D-I5B-03`). |
| **Build / TS / CSS** | `typescript`, `vite`, `@vitejs/plugin-react`, `tailwindcss` (+ integração CSS compatível), `@types/react`, `@types/react-dom` | Compilação tipada estrita e bundle estático 100% offline. | Compatibilidade com Node 22.18 e Tailwind v3/v4. |
| **Testes unitários/UI** | `vitest`, `jsdom`, `@testing-library/react`, `@testing-library/user-event`, `@testing-library/jest-dom`, `vitest-axe` (ou `axe-core`) | Testes offline de unidade, componentes, navegação, estados e acessibilidade. | Alinhar Vitest com Vite. |
| **E2E (condicional `D-I5B-06`)** | `@playwright/test` | Validação E2E em navegador real, incluindo CSP real (`A04`) e verificação de tráfego externo (`A05`). | Avaliar primeiro `/usr/bin/google-chrome` existente (`executablePath` / `channel: "chrome"`); se incompatível, parar e pedir autorização humana antes de baixar qualquer navegador. |

---

## 8. Integração frontend / backend (`D-I5B-01`, `D-I5B-02`, `A02`)

1. **Extensão mínima e controlada nos 3 módulos previstos do I5a (`D-I5B-02`):** [dashboard_api.py](../src/neuropilot_local/dashboard_api.py), [dashboard_server.py](../src/neuropilot_local/dashboard_server.py) e [cli.py](../src/neuropilot_local/cli.py), preservando `dashboard_service.py`, `dashboard_schemas.py` e todos os módulos protegidos I1–I4b intactos:
   - **`D-I5B-01` (Opção A — `--static-dir` estritamente explícito, sem descoberta automática):**
     - `create_app(service, *, port, host="127.0.0.1", static_dir: Path | None = None)` e `cli.py dashboard --root <raiz> [--static-dir <caminho>]`:
     - Quando `--static-dir` / `static_dir` **não é informado** (`None`, padrão único): comportamento **100% idêntico ao I5a** (`/` devolve `INDEX_HTML` mínimo sem `<script>` e com `default-src 'none'`; `/files` e `/assets/...` devolvem `404 not_found`). **Nenhuma descoberta automática** de `frontend/dist` é realizada.
     - Quando `--static-dir <caminho>` **é informado explicitamente**: valida o diretório via `normalize_root` + `reject_symlinks` + existência de `index.html` regular sem symlink; caso inválido, recusa o início de forma segura e sanitizada (sem expor caminhos do host).
     - Serve arquivos estáticos exclusivamente sob `/assets/{asset_path}` confinados a `static_dir / "assets"`, abertos com `O_RDONLY | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK`, checagem `S_ISREG`, limite explícito de leitura por asset (ex.: `16 MiB`) e allowlist de extensões (`.js`, `.css`, `.svg`, `.png`, `.woff2`, `.ico`).
     - Serve `static_dir / "index.html"` apenas nas **rotas SPA explicitamente listadas** (`/`, `/files`, `/about`, `/sessions/{session_id}`, `/integrity`, `/integrity/{session_id}`, `/resources`, `/resources/{session_id}`, `/playback`, `/playback/{session_id}`).
     - **Nunca** usa wildcard cego que absorva `/api/*`, `/docs`, `/redoc` ou caminhos arbitrários: qualquer rota fora de `/api/v1/*` e fora da allowlist SPA continua retornando `404` com `ErrorEnvelope` JSON.
2. **Fluxo de desenvolvimento preservando controles de segurança HTTP (`A02`):**
   - `LocalSecurityMiddleware` permanece **100% intacto** quanto à validação estrita de `Host`, `Origin`, `Sec-Fetch-Site`, métodos `GET`/`HEAD`, bloqueio de WebSockets (`1008`) e ausência total de cabeçalhos `Access-Control-*`.
   - **Proibição explícita (`A02`):** o proxy de desenvolvimento do Vite **não** pode remover ou reescrever indiscriminadamente `Origin`, `Sec-Fetch-Site` ou outros cabeçalhos de segurança para contornar o middleware.
   - **Fluxo recomendado de desenvolvimento e validação:** compilar o bundle estático (`npm --prefix frontend run build` ou `vite build --watch`) e servir same-origin diretamente pelo `DashboardServer` em loopback (`dashboard --root <tmp_sintetico> --static-dir frontend/dist`), garantindo paridade absoluta com os controles HTTP de produção. Se o servidor Vite for usado para visualização isolada de componentes, vinculá-lo estritamente a `127.0.0.1` (`strictPort: true`) sem remover/reescrever cabeçalhos de segurança.

---

## 9. Segurança e privacidade (`D-I5B-03`, `D-I5B-07`, `A02`, `A04`, `A05`)

### 9.1 Content-Security-Policy e `Cache-Control` por tipo de rota

Em atendimento a [I5A_FINAL_AUDIT.md](I5A_FINAL_AUDIT.md#L146), **`D-I5B-03`** (estilos inline somente mediante necessidade técnica comprovada) e **`D-I5B-07`** (`Cache-Control: no-store` global):

| Tipo de rota | `Content-Security-Policy` | `Cache-Control` | Regra consolidada |
| --- | --- | --- | --- |
| **API JSON (`/api/v1/*`, `/api/v1/openapi.json`, recusas 4xx/5xx)** | `default-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'` | `no-store` | **Idêntico ao I5a**; preserva 100% dos testes de cabeçalhos de segurança existentes. |
| **Mídia (`/api/v1/sessions/{id}/media`)** | `default-src 'none'; media-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'` | `no-store` | Mantém `default-src 'none'`, permite reprodução same-origin, impede scripts/framing e não armazena vídeo em cache. |
| **HTML mínimo fallback (`/` com `static_dir=None`)** | `default-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'` | `no-store` | **Idêntico ao I5a**. |
| **SPA HTML (`index.html` com `--static-dir` ativo)** | Base alvo: `default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; media-src 'self'; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'`. **Exceção condicionada (`D-I5B-03`):** `'unsafe-inline'` em `style-src` **somente** se comprovadamente exigido por Radix UI/Recharts em teste real no navegador (`CP-5`), documentando o componente causador; jamais flexibilizar `script-src` ou demais diretivas. | `no-store` | **`script-src 'self'`** sempre estrito (zero `'unsafe-inline'`, zero `'unsafe-eval'`, zero CDN/HTTPS). Validado obrigatoriamente em navegador real (`A04`). |
| **Assets estáticos (`/assets/*`)** | `default-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'` | `no-store` (`D-I5B-07`) | Sem execução direta como documento; `X-Content-Type-Options: nosniff`; uniformidade máxima com `no-store`. |

### 9.2 Garantias adicionais de segurança e privacidade

- **Controles HTTP preservados (`A02`):** `Host`, `Origin`, `Sec-Fetch-Site`, `GET`/`HEAD` apenas, bloqueio de WebSockets (`1008`) e zero cabeçalhos CORS preservados sem flexibilização.
- **Confinamento de `static_dir` (`D-I5B-01`, `D-I5B-02`):** `normalize_root` + `reject_symlinks` + `resolved.is_relative_to(root)` + abertura não bloqueante `O_NOFOLLOW | O_NONBLOCK` + `S_ISREG`; symlinks, FIFOs, travessias `..` e subdiretórios fora de `assets/` são recusados com `400`/`404` sanitizados.
- **Verificação dupla de operação offline (`A05`):**
  1. **Inspeção estática do bundle (`frontend/dist/`):** comprova ausência de URLs externas (`http://`, `https://`), referências a CDN, fontes remotas e scripts inline em `index.html`.
  2. **Verificação em tempo de execução no navegador real (`CP-5`):** interceptador de rede registra e falha imediatamente diante de qualquer requisição disparada em runtime para fora de `http://127.0.0.1:<porta>`.
- **Validação real da CSP (`A04`):** além dos testes HTTP de cabeçalhos em `pytest`, a CSP efetiva da SPA é validada no navegador real (coletando erros de console e eventos `securitypolicyviolation` em todas as páginas), sem presumir conformidade apenas pela leitura da configuração.
- **Privacidade e anti-XSS:** proibição de `dangerouslySetInnerHTML`; texto da API sempre escapado via JSX; nenhum dado de sessão gravado em `localStorage`/`sessionStorage` (apenas a preferência `light`/`dark`).
- **Mídia sem transcodificação (`A01`, `A04` do I5):** `<video>` consome somente `/api/v1/sessions/{id}/media`; nenhuma ferramenta FFmpeg/FFprobe é invocada; incompatibilidades de MKV/H.264 são reportadas com transparência.

---

## 10. Estratégia de testes e Harness Engineering (`A04`, `A05`, `A06`, `A07`, `D-I5B-06`)

### 10.1 Persistência progressiva de evidências

Para evitar perda de contexto por compactação ou esgotamento de quota (como ocorreu no Checkpoint A do I5a e na execução `INCOMPLETE` do Codex), cada checkpoint (`CP-0` a `CLOSE`) deve persistir suas evidências imediatamente em documento próprio no repositório (ex.: `docs/I5B_CHECKPOINT_<ID>.md` ou registro append-only dedicado em `docs/I5B_IMPLEMENTATION_REPORT.md`), **antes** de encerrar o checkpoint ou solicitar a autorização seguinte.

- **Regra contra contornos:** em caso de falha ambiental ou travamento, registrar exatamente o comando, estágio e estado `INCOMPLETE`, **nunca** desabilitar testes, enfraquecer asserções ou alterar testes existentes para contornar a restrição.

### 10.2 Pirâmide de testes (exclusivamente fixtures genéricas sintéticas — `A07`, RED → GREEN → REFACTOR)

1. **Testes Python preservados e reproduzidos (`A06`):**
   - Reprodução efetiva dos **921 testes existentes** (`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider`) sem modificar nenhum dos 16 arquivos de teste existentes. Nunca declarar aprovação sem saída reproduzida.
   - Novo `tests/test_dashboard_static.py` (`CP-2`): valida `static_dir=None` (compatibilidade total com I5a e ausência de descoberta automática — `D-I5B-01`), `--static-dir` válido e inválido, rotas SPA allowlisted, `/assets/*` confinados, recusa de symlinks/FIFO/path traversal, CSP diferenciada por rota, `Cache-Control: no-store` em todas as rotas (`D-I5B-07`), preservação de `Host`/`Origin`/`Sec-Fetch-Site` (`A02`), `404` JSON em rotas fora da allowlist e ausência de efeitos colaterais em `sessions_root`.
2. **Testes unitários, de componentes e acessibilidade (`Vitest` + `React Testing Library` + `axe`, `CP-3` e `CP-4`):**
   - `format.ts` / `guards.ts` / `client.ts`: `null` nunca vira `0`, validação de `search`, parsing de `ErrorEnvelope`, cancelamento via `AbortController`.
   - Todas as 7 páginas/visões testadas nos estados **loading**, **empty**, **error**, **unavailable/fallback (`report_projection === null`)**, **invalid session**, **inconsistent** e **data complete** (manifestos v1, v2 e v3 sintéticos — `A07`).
   - Asserções de privacidade e fidelidade: `experimental_evaluation: not_evaluated` sempre visível; ausência de `sessions_root` ou caminhos privados no DOM; vereditos técnicos nunca rotulados como `CA-*`; grupos `host_global` / `neuropilot_tree` / `video_growth` / `final_sample` separados; ausência de gráficos de séries temporais (`A01`); tratamento transparente de `MEDIA_ERR_SRC_NOT_SUPPORTED`.
   - Acessibilidade: `axe` sem violações críticas/sérias, tema dark/light e navegação por teclado.
3. **Inspeção estática do bundle offline (`A05`, `CP-3` e `CP-5`):**
   - Verificação automatizada sobre os arquivos gerados em `frontend/dist/` confirmando ausência de URLs externas (`http://`, `https://`), CDNs, fontes remotas e scripts inline em `index.html`.
4. **Validação integrada em navegador real (`A04`, `A05`, `D-I5B-06`, `CP-5`):**
   - Servidor real `DashboardServer` em `127.0.0.1` porta `0` com `--static-dir frontend/dist` sobre fixtures genéricas sintéticas em `tmp_path` (`A07`, incluindo pequeno arquivo multimídia genérico sintético para exercitar `<video>`/`206 Range` sem invocar FFmpeg).
   - Playwright utilizando `/usr/bin/google-chrome` existente (`D-I5B-06`), validando:
     - **Navegação real** em todas as páginas, alternância de tema e ausência de erros de console;
     - **CSP em navegador real (`A04`):** listener de `securitypolicyviolation` + verificação de que `style-src` estrito funciona ou, se ocorrer bloqueio comprovado de Radix/Recharts, registro objetivo da evidência técnica (`D-I5B-03`);
     - **Requisições externas em runtime (`A05`):** interceptador de rede falhando em qualquer requisição fora de `http://127.0.0.1:<porta>`;
     - **Ausência de efeitos colaterais:** snapshot da raiz sintética idêntico antes e depois da execução.
   - Se `/usr/bin/google-chrome` mostrar-se tecnicamente incompatível com `@playwright/test`, interromper com registro objetivo de bloqueio e aguardar decisão humana antes de baixar qualquer navegador.

---

## 11. Critérios de aceitação verificáveis do I5b

1. **Preservação e reprodução da baseline (`A06`):** os **921 testes Python** anteriores são efetivamente reproduzidos e aprovados com `-W error -p no:cacheprovider`, sem modificações; [requirements.txt](../requirements.txt), [requirements-dashboard.txt](../requirements-dashboard.txt), [__init__.py](../src/neuropilot_local/__init__.py) (`0.5.0`), `dashboard_service.py`, `dashboard_schemas.py` e todos os módulos protegidos I1–I4b permanecem com hashes inalterados.
2. **Aderência estrita ao escopo (`A01`, `A07`):** interface administrativa genérica consumindo exclusivamente as 6 rotas `/api/v1/*`; nenhuma nova análise de gravação, extração de frames ou visualização temporal de sessões; uso exclusivo de fixtures genéricas sintéticas; `experimental_evaluation = not_evaluated` visível em toda a aplicação.
3. **Integração explícita e segurança preservada (`D-I5B-01`, `D-I5B-02`, `D-I5B-07`, `A02`):** `--static-dir` obrigatório e confinado (sem descoberta automática); `Cache-Control: no-store` em todas as rotas; cabeçalhos de segurança (`Host`, `Origin`, `Sec-Fetch-Site`, `GET`/`HEAD`, zero CORS) intactos inclusive no fluxo de desenvolvimento.
4. **CSP e operação offline comprovadas (`D-I5B-03`, `A04`, `A05`):** `script-src 'self'` estrito na SPA e `default-src 'none'` na API JSON; estilos inline permitidos apenas se comprovadamente necessários; CSP validada em navegador real; distinção explícita e aprovação tanto na inspeção estática do bundle quanto na verificação de requisições externas em runtime.
5. **Cobertura funcional e fidelidade de dados:** Overview, Catálogo com filtros e paginação, Detalhes administrativos, Integridade reproduzida, Recursos consolidados, Playback manual com aviso de compatibilidade, About dinâmico, dark/light mode, estados loading/empty/error/unavailable, `null` ≠ `0` e grupos de recursos separados.
6. **Dependências, governança e auditoria (`D-I5B-04`, `D-I5B-05`, `D-I5B-06`, `D-I5B-08`, `A03`):** resolução (`CP-1A`) separada da instalação (`CP-1B`) por aprovação humana; `frontend/package-lock.json` versionado; `node_modules/`, `frontend/dist/` e caches no `.gitignore`; reconciliação documental do I5a realizada no encerramento autorizado; evidências persistidas por checkpoint; parecer **`APPROVED`** na auditoria independente (`AUDIT`).

---

## 12. Sequência definitiva de checkpoints (`CP-0` a `CLOSE`)

> **Regra de governança:** **nenhum checkpoint de implementação é considerado automaticamente autorizado pela aprovação deste planejamento.** Cada checkpoint deve persistir suas evidências em documento próprio antes de avançar.

### `CP-0` — Verificação da baseline, ambiente, Git, hashes e 921 testes

- **Objetivo e escopo:** confirmar em terminal operacional a baseline real do repositório e do ambiente antes de qualquer alteração ou resolução de dependências; persistir `docs/I5B_AUTHORIZATION.md` quando fornecida pelo operador.
- **Pré-condições:** `docs/I5B_PLAN.md` consolidado; terminal/launcher operacional (sem bloqueio `agy.*.old`); autorização humana explícita para executar `CP-0`.
- **Arquivos autorizáveis:** somente criação do registro de evidências do checkpoint (ex.: `docs/I5B_CHECKPOINT_0.md` ou seção `CP-0` de `docs/I5B_IMPLEMENTATION_REPORT.md`) e, se expressamente instruído, `docs/I5B_AUTHORIZATION.md`. Zero alterações em código, testes ou dependências.
- **Critérios de aceitação:** `HEAD == c641e562f3e42ca2d0ca48f87420d1d9e6f5e274` em `main`; `921 passed` com `-W error -p no:cacheprovider` (`A06`); `pip check` sem erros; versões de `node`, `npm` e `/usr/bin/google-chrome` registradas; snapshot SHA-256 dos arquivos protegidos registrado.
- **Evidências obrigatórias:** saídas literais de `git rev-parse HEAD`, `git status --short --untracked-files=all`, `git diff --check`, `node -v`, `npm -v`, `/usr/bin/google-chrome --version`, `pip check`, execução completa dos `921` testes Python e tabela SHA-256 dos arquivos protegidos (`requirements.txt`, `requirements-dashboard.txt`, `__init__.py`, módulos I1–I4b, `dashboard_service.py`, `dashboard_schemas.py`, `docs/I5B_PLAN_draft.md`, `docs/I5B_PLAN.md`).
- **Condições de interrupção:** `HEAD` divergente; falha ou contagem diferente de `921` testes; `pip check` quebrado; launcher indisponível; alterações inesperadas em arquivos protegidos.
- **Dependências entre checkpoints:** nenhuma (ponto de entrada obrigatório).
- **Necessidade de aprovação humana:** **obrigatória** antes de iniciar `CP-0` e antes de liberar `CP-1A`.

### `CP-1A` — Resolução e proposta de dependências (`A03`, `D-I5B-04`)

- **Objetivo e escopo:** consultar compatibilidade real das dependências candidatas da Seção 7 para `Node.js v22.18.0` / `npm 10.9.3` (incluindo `peerDependencies` entre React, Recharts, Radix UI, Tailwind, Vite, Vitest e `@playwright/test`) e produzir uma proposta fechada de versões exatas sem instalar nada.
- **Pré-condições:** `CP-0` concluído e aprovado; evidências de `CP-0` persistidas.
- **Arquivos autorizáveis:** apenas documento de proposta/evidências do `CP-1A` (ex.: `docs/I5B_CHECKPOINT_1A.md` ou seção `CP-1A` do relatório). **Proibido** executar `npm install` real, criar `node_modules/` ou alterar `requirements*.txt`.
- **Critérios de aceitação:** matriz fechada de pacotes e versões exatas compatíveis entre si (zero conflitos de `peerDependencies`, sem `--legacy-peer-deps` nem `--force`), justificativa de cada pacote e avaliação preliminar de compatibilidade de `@playwright/test` com a versão observada de `/usr/bin/google-chrome` (`D-I5B-06`).
- **Evidências obrigatórias:** comandos de inspeção executados (`npm view ...`, metadados de `peerDependencies`), tabela completa de versões propostas (runtime + devDependencies), confirmação de `git status` sem modificações indevidas.
- **Condições de interrupção:** conflito irreconciliável de `peerDependencies`; indisponibilidade de rede do registro npm; necessidade de dependência fora da stack aprovada (`Q1`) ou de alterar dependências Python.
- **Dependências entre checkpoints:** depende de `CP-0`.
- **Necessidade de aprovação humana:** **obrigatória (gate rígido `D-I5B-04`, `D-I5B-05`, `A03`)** — `CP-1B` só pode iniciar após aprovação humana expressa das versões exatas propostas em `CP-1A`.

### `CP-1B` — Instalação após aprovação humana e geração do lockfile (`A03`, `D-I5B-05`)

- **Objetivo e escopo:** atualizar `.gitignore` para artefatos frontend, criar `frontend/package.json` com exatamente as versões aprovadas em `CP-1A`, instalar dependências exclusivamente em `frontend/node_modules/` e gerar `frontend/package-lock.json`.
- **Pré-condições:** aprovação humana formal da proposta de `CP-1A`; evidências de `CP-1A` persistidas.
- **Arquivos autorizáveis:** `.gitignore` (somente regras de exclusão `/frontend/node_modules/`, `/frontend/dist/`, `/frontend/.vite/`, `/frontend/coverage/`, `/frontend/playwright-report/`, `/frontend/test-results/`), `frontend/package.json`, `frontend/package-lock.json` e registro de evidências do `CP-1B`.
- **Critérios de aceitação:** instalação limpa sem `--force`/`--legacy-peer-deps`; `frontend/package-lock.json` gerado; `frontend/node_modules/` ignorado pelo Git; `requirements.txt` e `requirements-dashboard.txt` inalterados (SHA-256 idêntico ao `CP-0`); **`921 passed`** reproduzidos em Python (`A06`).
- **Evidências obrigatórias:** saída de `npm --prefix frontend install`, `npm --prefix frontend ls --depth=0`, `git status --short` (confirmando `node_modules/` fora do rastreamento), conferência SHA-256 de `requirements*.txt` e saída literal da reprodução dos `921` testes Python (`-W error -p no:cacheprovider`).
- **Condições de interrupção:** instalação exigir pacotes/versões não aprovadas, conflito de peerDependencies, modificação acidental de `requirements*.txt` ou regressão nos `921` testes Python.
- **Dependências entre checkpoints:** depende de `CP-1A` + aprovação humana explícita.
- **Necessidade de aprovação humana:** **obrigatória** para autorizar o início de `CP-1B` (com as versões de `CP-1A`) e conforme governança para avançar a `CP-2`.

### `CP-2` — Integração estática com FastAPI e segurança HTTP (`D-I5B-01`, `D-I5B-02`, `D-I5B-03`, `D-I5B-07`, `A02`, `A06`)

- **Objetivo e escopo:** implementar (RED → GREEN → REFACTOR) suporte estritamente explícito a `--static-dir` / `static_dir: Path | None = None` (sem descoberta automática), rotas SPA allowlisted, serviço confinado de `/assets/*`, CSP diferenciada por tipo de rota e `Cache-Control: no-store` global, preservando integralmente todos os controles de `LocalSecurityMiddleware` e os 921 testes anteriores.
- **Pré-condições:** `CP-1B` concluído e evidências persistidas; autorização para `CP-2`.
- **Arquivos autorizáveis:** `src/neuropilot_local/dashboard_api.py`, `src/neuropilot_local/dashboard_server.py`, `src/neuropilot_local/cli.py`, `tests/test_dashboard_static.py` e registro de evidências do `CP-2`. Nenhum outro módulo Python ou teste existente pode ser alterado.
- **Critérios de aceitação:** `static_dir=None` preserva 100% do comportamento do I5a; `--static-dir` confina caminhos e recusa symlinks/FIFO/traversal; rotas fora da allowlist SPA e `/api/v1/*` retornam `404` JSON; CSP diferenciada por rota com `style-src 'self'` inicial (sem flexibilização prematura) e `script-src 'self'`; `Cache-Control: no-store` em todas as rotas; `921` testes anteriores isolados + novos testes de `test_dashboard_static.py` aprovados com `-W error`.
- **Evidências obrigatórias:** contagens RED e GREEN, saída da suíte anterior isolada (`921 passed`), saída de `tests/test_dashboard_static.py`, saída da suíte Python combinada (`-W error -p no:cacheprovider`), `git diff --check` e conferência SHA-256 dos módulos protegidos.
- **Condições de interrupção:** qualquer regressão nos `921` testes; necessidade de alterar `dashboard_service.py`, `dashboard_schemas.py` ou módulos I1–I4b; enfraquecimento de `Host`/`Origin`/`Sec-Fetch-Site`.
- **Dependências entre checkpoints:** depende de `CP-1B` (ou `CP-0` tecnicamente, mantendo ordem sequencial definida).
- **Necessidade de aprovação humana:** conforme autorização de execução do bloco/checkpoint; **obrigatória** se surgir qualquer necessidade de ampliar a lista de arquivos backend além dos 3 autorizados.

### `CP-3` — Fundação do frontend e Design System

- **Objetivo e escopo:** criar (RED → GREEN → REFACTOR) a fundação tipada em `frontend/`: configurações (`tsconfig.json`, `vite.config.ts`, `vitest.config.ts`, `index.html`), camada `src/api/*` (tipos, cliente same-origin, endpoints), hooks (`useQuery`, `useTheme`, `useSessionParams`), utilitários (`format.ts` com `null ≠ 0`, `guards.ts`, `utils.ts`), tokens CSS dark/light (fontes do sistema, `tabular-nums`), primitivos `ui/` seletivos, `AppShell` responsivo/acessível, componentes de domínio base (`ExperimentalBanner`, `NullableValue`, `StatusBadge`, `LoadingState`, `EmptyState`, `ErrorState`, `ChartCard`) e fixtures genéricas sintéticas (`A07`).
- **Pré-condições:** `CP-2` concluído e evidências persistidas; autorização para `CP-3`.
- **Arquivos autorizáveis:** arquivos dentro de `frontend/index.html`, `frontend/tsconfig.json`, `frontend/vite.config.ts`, `frontend/vitest.config.ts`, `frontend/src/**` (exceto páginas finais do `CP-4` se divididas) e `frontend/tests/**` (setup, fixtures sintéticas, unit, components), além do registro de evidências do `CP-3`.
- **Critérios de aceitação:** `tsc --noEmit` sem erros; testes unitários e de componentes (`Vitest` + RTL + `axe`) aprovados; `vite build` limpo; inspeção estática do bundle `frontend/dist/` confirmando zero URLs externas (`http(s)://`), zero CDN e zero scripts inline (`A05`); `vite.config.ts` sem remoção/reescrita indiscriminada de cabeçalhos de segurança (`A02`).
- **Evidências obrigatórias:** contagens RED → GREEN, saída de `typecheck`, `vitest run`, `vite build` e resultado da inspeção estática do bundle `frontend/dist/`.
- **Condições de interrupção:** necessidade de nova dependência npm não aprovada em `CP-1A`; violação de `A02` na configuração do Vite; aparecimento de URLs externas no bundle.
- **Dependências entre checkpoints:** depende de `CP-1B` e `CP-2`.
- **Necessidade de aprovação humana:** conforme autorização do bloco/checkpoint; **obrigatória** se houver necessidade de alterar dependências ou políticas de segurança.

### `CP-4` — Implementação das páginas administrativas (`A01`, `A07`)

- **Objetivo e escopo:** implementar (RED → GREEN → REFACTOR, podendo persistir sub-evidências por lote `4A` Overview/Files/Detail/About e `4B` Integrity/Resources/Playback) as 7 páginas administrativas + `NotFoundPage`, consumindo exclusivamente as 6 rotas existentes `/api/v1/*`, com todos os estados (loading, empty, error, unavailable/fallback, invalid, inconsistent, complete v1/v2/v3) e testes RTL + `axe` sobre fixtures sintéticas genéricas (`A07`).
- **Pré-condições:** `CP-3` concluído e evidências persistidas; autorização para `CP-4`.
- **Arquivos autorizáveis:** `frontend/src/pages/**`, componentes de domínio específicos em `frontend/src/components/**`, rotas em `frontend/src/App.tsx`, `frontend/tests/pages/**`, `frontend/tests/fixtures/**` e registro de evidências do `CP-4`.
- **Critérios de aceitação:** todas as páginas aderentes aos contratos reais do I5a; zero análises novas de vídeo ou séries temporais de `resources.jsonl` (`A01`); `experimental_evaluation: not_evaluated` sempre visível; `null` nunca vira `0`; grupos de recursos separados; aviso de compatibilidade MKV/H.264 sempre visível no Playback; `typecheck`, `vitest run` (incluindo `axe`) e `vite build` aprovados.
- **Evidências obrigatórias:** contagens RED → GREEN (por lote), saída de `typecheck`, saída completa de `vitest run`, resultado `axe` (0 violações críticas/sérias) e `vite build`.
- **Condições de interrupção:** descoberta de incompatibilidade com contrato do backend que exigiria novo endpoint (ex.: `resources/series`); necessidade de biblioteca adicional não aprovada; falhas de acessibilidade bloqueadoras sem resolução no escopo.
- **Dependências entre checkpoints:** depende de `CP-3`.
- **Necessidade de aprovação humana:** conforme autorização do bloco/checkpoint; **obrigatória** se surgir qualquer mudança de contrato da API.

### `CP-5` — Validação integrada, testes, build e navegador (`A04`, `A05`, `A06`, `A07`, `D-I5B-03`, `D-I5B-06`)

- **Objetivo e escopo:** executar a validação integrada ponta a ponta servindo `frontend/dist/` via `DashboardServer` real em loopback com `--static-dir`, validar a CSP em navegador real (`A04`), executar separadamente a inspeção estática do bundle e a verificação de requisições externas em runtime (`A05`), avaliar/executar Playwright com `/usr/bin/google-chrome` existente (`D-I5B-06`), reproduzir integralmente todas as suítes (Python incluindo os `921` testes anteriores + novos testes estáticos + Vitest/RTL/a11y + E2E) e consolidar `docs/I5B_IMPLEMENTATION_REPORT.md`.
- **Pré-condições:** `CP-4` concluído e evidências persistidas; autorização para `CP-5`.
- **Arquivos autorizáveis:** `frontend/playwright.config.ts`, `frontend/tests/e2e/**`, ajustes mínimos de CSP em `dashboard_api.py` **exclusivamente** se `CP-5` comprovar necessidade técnica de `style-src 'unsafe-inline'` em navegador real (`D-I5B-03`, mantendo `tests/test_dashboard_static.py` atualizado), e `docs/I5B_IMPLEMENTATION_REPORT.md`.
- **Critérios de aceitação:**
  1. Suíte Python completa reproduzida (`921` anteriores intactos + novos testes de `test_dashboard_static.py`) com `-W error -p no:cacheprovider` (`A06`).
  2. Suíte frontend completa (`typecheck`, `vitest run`, `axe`, `vite build`) aprovada.
  3. Inspeção estática do bundle `frontend/dist/` sem URLs externas/CDN/scripts inline (`A05`).
  4. Verificação em navegador real (`A04`, `A05`): zero violações inesperadas de CSP em todas as rotas; zero requisições externas fora de `127.0.0.1:<porta>`; snapshot da raiz sintética (`A07`) idêntico antes e depois; caso `style-src 'unsafe-inline'` tenha sido necessário (`D-I5B-03`), evidência técnica concreta registrada sem alterar `script-src 'self'`.
  5. `git diff --check` limpo e hashes dos arquivos protegidos preservados; `__version__` mantida em `"0.5.0"`.
- **Evidências obrigatórias:** saídas literais de todas as suítes (Python separada e combinada, Vitest/RTL/a11y, `tsc`, `vite build`), relatório distinto de inspeção estática do bundle vs verificação em runtime no navegador (`A05`), log de validação real da CSP (`A04`), resultado explícito do Playwright com `/usr/bin/google-chrome` (`PASSED` ou `BLOCKED` com motivo técnico), `git diff --check` e `git status --short`.
- **Condições de interrupção:** incompatibilidade de `/usr/bin/google-chrome` com Playwright exigindo download de navegador (parar e solicitar decisão humana — `D-I5B-06`); violação de CSP que exigiria flexibilizar `script-src` ou abrir fontes externas; falha em qualquer dos `921` testes Python; vazamento de requisição externa no navegador.
- **Dependências entre checkpoints:** depende de `CP-2`, `CP-3` e `CP-4`.
- **Necessidade de aprovação humana:** **obrigatória** antes de baixar qualquer navegador (se Chrome local falhar), antes de flexibilizar CSP fora de `D-I5B-03`, e para encaminhar à auditoria independente (`AUDIT`).

### `AUDIT` — Auditoria independente

- **Objetivo e escopo:** auditoria independente estritamente somente leitura de toda a entrega do I5b (código backend/frontend, testes, segurança HTTP/CSP, operação offline, preservação da baseline e aderência às decisões `D-I5B-01`–`D-I5B-08` e ajustes `A01`–`A07`), com persistência integral de `docs/I5B_AUDIT.md` (e, se houver rodada de hardening `I5b.1`, reauditoria persistida em `docs/I5B_FINAL_AUDIT.md`).
- **Pré-condições:** `CP-5` concluído e `docs/I5B_IMPLEMENTATION_REPORT.md` persistido; autorização humana para auditoria independente.
- **Arquivos autorizáveis:** nenhum durante a auditoria (somente leitura); posteriormente, apenas persistência integral de `docs/I5B_AUDIT.md` (e `docs/I5B_FINAL_AUDIT.md` se aplicável) mediante autorização humana.
- **Critérios de aceitação:** emissão de parecer formal (`APPROVED`, `APPROVED WITH MINOR CHANGES` ou `CHANGES REQUIRED`) com reprodução independente das verificações e preservação dos arquivos protegidos.
- **Evidências obrigatórias:** relatório integral de auditoria persistido em `docs/I5B_AUDIT.md` (conforme regra permanente de [AGENTS.md](../AGENTS.md)), separando evidências observadas pelo auditor, reportadas pelo implementador e fornecidas pelo operador.
- **Condições de interrupção:** achados bloqueadores (`CRITICAL`/`HIGH`/`MEDIUM` ou `LOW` bloqueador) → abre rodada condicional de hardening `I5b.1` apenas após persistência integral de `docs/I5B_AUDIT.md` e autorização humana específica.
- **Dependências entre checkpoints:** depende de `CP-5`.
- **Necessidade de aprovação humana:** **obrigatória** para autorizar a auditoria, para persistir `docs/I5B_AUDIT.md`, para eventual hardening `I5b.1` e para avançar ao `CLOSE`.

### `CLOSE` — Consolidação documental e versionamento humano (`D-I5B-08`)

- **Objetivo e escopo:** após parecer `APPROVED` na auditoria independente do I5b, consolidar os seis documentos vigentes (`AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`, `docs/DEVELOPMENT_LOG.md`), incluindo a reconciliação das referências ao encerramento e versionamento do I5a em `c641e56` (`D-I5B-08`), e preparar o encerramento do I5 (elevação de `__version__` de `0.5.0` para `0.6.0` **somente** quando expressamente autorizada no encerramento completo do I5). Versionamento Git (`stage`, `commit`, `push`) exclusivamente pelo operador humano ou mediante autorização específica posterior.
- **Pré-condições:** auditoria independente do I5b com parecer `APPROVED` persistido no repositório; autorização humana formal de encerramento.
- **Arquivos autorizáveis:** os seis documentos vigentes listados acima e, somente se expressamente autorizado para o encerramento completo do I5, `src/neuropilot_local/__init__.py` (`0.6.0`).
- **Critérios de aceitação:** documentação coerente, zero links quebrados, zero contradições sobre I5a/I5b/I6, `git diff --check` limpo, suítes finais verdes e `experimental_evaluation = not_evaluated` preservado.
- **Evidências obrigatórias:** relatório de consolidação documental, verificação de links/formatação, `git diff --check`, `git status --short` e confirmação das suítes finais.
- **Condições de interrupção:** inconsistência documental, regressão em testes ou ausência de autorização para alteração de versão/commit.
- **Dependências entre checkpoints:** depende de `AUDIT` com parecer `APPROVED`.
- **Necessidade de aprovação humana:** **obrigatória** para autorizar a consolidação, a elevação para `0.6.0` e o versionamento Git final.

---

## 13. Riscos e limitações conhecidos

| Risco / Limitação | Impacto | Mitigação consolidada |
| --- | --- | --- |
| **Estilos inline de Radix UI / Recharts vs `style-src 'self'` (`D-I5B-03`, `A04`)** | Posicionamento dinâmico em runtime pode gerar violações de CSP se `style-src` for estritamente `'self'`. | Iniciar com `style-src 'self'`; validar no navegador real no `CP-5`; habilitar `'unsafe-inline'` em `style-src` **somente** mediante necessidade técnica comprovada e documentada, mantendo `script-src 'self'` sempre estrito. |
| **Compatibilidade de versões React × Recharts × Tailwind (`D-I5B-04`, `A03`)** | Conflitos de `peerDependencies` podem quebrar instalação ou testes. | Resolver e verificar compatibilidade antes da instalação no `CP-1A`, aprovar com o operador e somente então instalar no `CP-1B` sem `--force` nem `--legacy-peer-deps`. |
| **Preservação dos cabeçalhos de segurança no desenvolvimento (`A02`)** | Proxies dev mal configurados poderiam remover `Origin`/`Sec-Fetch-Site` e mascarar erros de segurança. | Proibido remover/reescrever indiscriminadamente cabeçalhos de segurança no proxy Vite; validar same-origin diretamente via `DashboardServer --static-dir frontend/dist`. |
| **Compatibilidade de MKV/H.264 em navegadores (`A04` do I5)** | Firefox não reproduz MKV nativamente; suporte no Chrome depende de codecs. | Exibir `compatibility_note` permanentemente e tratar `HTMLMediaElement.error` de forma clara; usar apenas mídia genérica sintética nos testes (`A07`). |
| **Ordenação do catálogo por nome UUID no backend** | `/api/v1/sessions` ordena lexicograficamente por `entry.name`, não por `created_at`. | Exibir explicitamente a ordenação real na UI sem rotular como "mais recentes primeiro". |
| **Playwright com `/usr/bin/google-chrome` local (`D-I5B-06`)** | Versão do Chrome instalado pode divergir da esperada pelo Playwright. | Avaliar no `CP-1A` e validar no `CP-5`; se incompatível, registrar bloqueio objetivo e aguardar decisão humana antes de baixar qualquer navegador. |
| **Build não versionado e `--static-dir` explícito (`Q5`, `D-I5B-01`)** | Sem executar `npm --prefix frontend run build` e informar `--static-dir`, `/` serve o `INDEX_HTML` mínimo. | Comportamento intencional, explícito e auditável; nunca compila em runtime nem faz descoberta implícita de diretórios. |
| **Bloqueio do launcher do Antigravity e histórico `INCOMPLETE` do Codex** | Impossibilidade de executar verificações shell nesta sessão; risco de perda de evidências em sessões longas. | Confirmação viva da baseline delegada ao `CP-0`; persistência progressiva de evidências por checkpoint; proibição de contornar falhas modificando testes. |
| **Limitação herdada `I4B-06`** | `SessionStorage.read` sem limite próprio e janela TOCTOU residual. | Preservada sem alterar módulos protegidos e exibida na página `About` diretamente de `/api/v1/about`. |

---

## 14. Matriz de rastreabilidade das decisões aprovadas e ajustes obrigatórios

### 14.1 Decisões arquiteturais aprovadas (`D-I5B-01` a `D-I5B-08`)

| ID | Decisão aprovada pelo operador | Seções onde foi incorporada |
| --- | --- | --- |
| **D-I5B-01** | **Opção A:** diretório estático explicitamente informado por `--static-dir`, sem descoberta automática. | Seções **8**, **9.2**, **10.2**, **11**, **12 (`CP-2`, `CP-5`)**, **13**, **15**. |
| **D-I5B-02** | Alterações mínimas nos módulos do backend previstos (`dashboard_api.py`, `dashboard_server.py`, `cli.py`), exclusivamente para integração estática. | Seções **8**, **9.2**, **11**, **12 (`CP-2`)**, **15**. |
| **D-I5B-03** | **Opção A:** permitir estilos inline somente mediante necessidade técnica comprovada, sem flexibilização indiscriminada da CSP. | Seções **7**, **9.1**, **10.2**, **11**, **12 (`CP-2`, `CP-5`)**, **13**. |
| **D-I5B-04** | Versões das dependências condicionadas à verificação de compatibilidade e aprovação humana posterior. | Seções **7**, **11**, **12 (`CP-1A`, `CP-1B`)**, **13**. |
| **D-I5B-05** | Instalação npm exclusivamente local (`frontend/node_modules/`), após aprovação das dependências. | Seções **3.1**, **7**, **11**, **12 (`CP-1B`)**, **15**. |
| **D-I5B-06** | **Opção A:** utilizar `/usr/bin/google-chrome` existente para testes Playwright, condicionado à viabilidade. | Seções **3.1**, **7**, **10.2**, **11**, **12 (`CP-1A`, `CP-5`)**, **13**. |
| **D-I5B-07** | **Opção A:** `Cache-Control: no-store` em todas as rotas. | Seções **9.1**, **10.2**, **11**, **12 (`CP-2`)**. |
| **D-I5B-08** | Reconciliação documental das referências ao encerramento e versionamento do I5a (`c641e56`). | Seções **1.2**, **11**, **12 (`CLOSE`)**, **15**. |

### 14.2 Ajustes obrigatórios (`A01` a `A07`)

| ID | Ajuste obrigatório aprovado | Seções onde foi incorporado |
| --- | --- | --- |
| **A01** | Manter o dashboard como interface administrativa genérica de observabilidade; não introduzir novas análises de gravações, extração de frames ou visualizações temporais de sessões. | Cabeçalho, Seções **2.1**, **3.2**, **4**, **5**, **6**, **7**, **9.2**, **10.2**, **11**, **12 (`CP-4`)**. |
| **A02** | Preservar os controles de segurança HTTP existentes; não remover ou reescrever indiscriminadamente `Origin`, `Sec-Fetch-Site` ou outros cabeçalhos de segurança no proxy de desenvolvimento. | Seções **3.1**, **8**, **9.2**, **10.2**, **11**, **12 (`CP-2`, `CP-3`)**, **13**. |
| **A03** | Separar resolução de dependências (`CP-1A`), aprovação humana e instalação (`CP-1B`) em checkpoints independentes. | Seções **7**, **11**, **12 (`CP-1A`, `CP-1B`)**, **13**. |
| **A04** | Validar a Content-Security-Policy em navegador real; não presumir segurança apenas pela inspeção da configuração. | Seções **3.1**, **9.1**, **9.2**, **10.2**, **11**, **12 (`CP-5`)**, **13**. |
| **A05** | Distinguir inspeção estática do bundle de verificação de requisições externas durante a execução. | Seções **3.1**, **9.2**, **10.2**, **11**, **12 (`CP-3`, `CP-5`)**. |
| **A06** | Preservar e reproduzir os 921 testes Python existentes; não declarar aprovação sem evidências. | Seções **1.2**, **7**, **10.2**, **11**, **12 (`CP-0`, `CP-1B`, `CP-2`, `CP-5`)**. |
| **A07** | Utilizar exclusivamente fixtures genéricas sintéticas durante desenvolvimento, testes e validação. | Cabeçalho, Seções **3.1**, **10.2**, **11**, **12 (`CP-3`, `CP-4`, `CP-5`)**, **13**. |

### 14.3 Desvios consolidados frente ao rascunho original ([I5B_PLAN_draft.md](I5B_PLAN_draft.md))

1. **Remoção da auto-detecção de `frontend/dist` na CLI (`D-I5B-01` Opção A):** o rascunho recomendava descoberta automática na CLI; este plano definitivo exige `--static-dir <caminho>` explícito sem descoberta automática.
2. **Proibição de reescrever/remover cabeçalhos de segurança no proxy Vite (`A02`):** o rascunho sugeria reescrita/remoção de `Origin`/`Sec-Fetch-Site` no proxy de desenvolvimento; este plano proíbe essa prática e adota validação same-origin com `DashboardServer --static-dir`.
3. **Condicionamento estrito de `style-src 'unsafe-inline'` (`D-I5B-03`, `A04`):** em vez de liberar `'unsafe-inline'` por padrão em `style-src`, o plano parte de `style-src 'self'` e condiciona qualquer exceção exclusivamente à necessidade técnica comprovada em navegador real (`CP-5`).
4. **Separação obrigatória `CP-1A` / aprovação humana / `CP-1B` (`D-I5B-04`, `D-I5B-05`, `A03`):** o antigo `CP-1` único foi dividido em resolução/proposta (`CP-1A`) e instalação/lockfile pós-aprovação (`CP-1B`), com adição formal dos checkpoints `AUDIT` e `CLOSE`.
5. **Uniformização de `Cache-Control: no-store` (`D-I5B-07` Opção A):** removida a opção alternativa `immutable` em `/assets/*`.
6. **Separação explícita entre inspeção estática do bundle e verificação runtime em navegador real (`A05`):** formalizada na arquitetura de segurança, estratégia de testes e `CP-3`/`CP-5`.

---

## 15. Arquivos autorizáveis, modificáveis e preservados integralmente no I5b

### Criados (somente nos checkpoints autorizados)
- Documentos de governança e checkpoints: `docs/I5B_PLAN_draft.md` (já criado e preservado), `docs/I5B_PLAN.md` (este documento), e futuramente `docs/I5B_AUTHORIZATION.md`, registros de checkpoints (`docs/I5B_CHECKPOINT_*.md` e/ou `docs/I5B_IMPLEMENTATION_REPORT.md`), `docs/I5B_AUDIT.md` (e `docs/I5B_FINAL_AUDIT.md` se houver hardening).
- `frontend/` (`CP-1B`, `CP-3`, `CP-4`, `CP-5`): `package.json`, `package-lock.json`, `tsconfig.json`, `vite.config.ts`, `vitest.config.ts`, `playwright.config.ts` (condicional `D-I5B-06`), `index.html`, `src/**` e `tests/**` (exclusivamente fixtures sintéticas genéricas — `A07`).
- `tests/test_dashboard_static.py` (`CP-2`).

### Modificados (escopo mínimo e controlado por checkpoint)
- [src/neuropilot_local/dashboard_api.py](../src/neuropilot_local/dashboard_api.py) (`CP-2`, ajuste condicional de `style-src` no `CP-5` apenas se comprovado por `D-I5B-03`): suporte explícito a `static_dir` confinado, rotas SPA allowlisted, CSP por tipo de rota e `Cache-Control: no-store`.
- [src/neuropilot_local/dashboard_server.py](../src/neuropilot_local/dashboard_server.py) (`CP-2`): repasse validado de `static_dir` opcional em `ServerConfig` / `DashboardServer`.
- [src/neuropilot_local/cli.py](../src/neuropilot_local/cli.py) (`CP-2`): opção `--static-dir` estritamente explícita no subcomando `dashboard` (`D-I5B-01`; demais 7 comandos e importação localizada inalterados).
- [.gitignore](../.gitignore) (`CP-1B`): exclusão de `/frontend/node_modules/`, `/frontend/dist/`, `/frontend/.vite/`, `/frontend/coverage/`, `/frontend/playwright-report/` e `/frontend/test-results/`.
- Documentos vigentes (`AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`, `docs/DEVELOPMENT_LOG.md`): somente no checkpoint `CLOSE` autorizado (incluindo `D-I5B-08`).

### Preservados integralmente (proibido modificar no I5b)
- [docs/I5B_PLAN_draft.md](I5B_PLAN_draft.md) (rascunho histórico intacto).
- [requirements.txt](../requirements.txt) e [requirements-dashboard.txt](../requirements-dashboard.txt).
- [src/neuropilot_local/__init__.py](../src/neuropilot_local/__init__.py) (versão `0.5.0` mantida durante todo o I5b; `0.6.0` reservada ao encerramento final autorizado do I5).
- [src/neuropilot_local/dashboard_service.py](../src/neuropilot_local/dashboard_service.py) e [src/neuropilot_local/dashboard_schemas.py](../src/neuropilot_local/dashboard_schemas.py).
- Todos os módulos protegidos I1–I4b (`config.py`, `errors.py`, `json_io.py`, `manifest.py`, `paths.py`, `quality.py`, `recorder.py`, `report.py`, `resources.py`, `session.py`, `storage.py`, `__main__.py`), `src/controller/`, `src/dataset/` e todos os 16 arquivos de testes Python existentes (`921` casos).

---

> **Estado documental:** plano técnico consolidado do I5b aprovado em nível arquitetural (`D-I5B-01`–`D-I5B-08`, `A01`–`A07`). **Não autoriza implementação.** Aguarda autorização humana específica para iniciar o **`CP-0`**.

## Execução e encerramento documental do I5b

Os checkpoints do plano foram executados até CP-5H. O histórico de cada execução permanece nos relatórios. O parecer independente **APPROVED** foi aceito pelo operador, que autorizou o CLOSE exclusivamente documental em **0.5.0**. Este registro de execução mantém os critérios e o planejamento históricos. [Decisão humana](I5B_AUTHORIZATION.md#decisão-humana--close-documental-do-i5b) · [Auditoria](I5B_AUDIT.md).

## Metadados finais 0.6.0 do I5b

A decisão posterior de versionamento atualizou exclusivamente os metadados da entrega para 0.6.0. O CLOSE documental e a auditoria permaneceram registrados na baseline 0.5.0. [Autorização de metadados](I5B_AUTHORIZATION.md#decisão-humana--metadados-finais-060-do-i5b).
