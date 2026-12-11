# NeuroPilot — Planejamento Técnico do I5b: Frontend do Dashboard Local

- **Natureza deste documento:** rascunho de planejamento técnico elaborado exclusivamente em modo de leitura e persistido integralmente em `docs/I5B_PLAN_draft.md` mediante autorização humana (nenhum outro arquivo, código, teste, dependência ou configuração foi alterado). **Não constitui autorização de implementação.**
- **Escopo estrito:** frontend web local, 100% offline e somente leitura sobre os contratos já entregues e auditados no **I5a / I5a.1**, preservando `__version__ = "0.5.0"`, `experimental_evaluation = "not_evaluated"`, [requirements.txt](../requirements.txt) e [requirements-dashboard.txt](../requirements-dashboard.txt).

---

## 1. Baseline verificada

### 1.1 Evidências diretamente observadas (leitura de arquivos)

- **Git local (`.git/`):** `.git/HEAD` aponta para `refs/heads/main`; `.git/refs/heads/main` e `.git/refs/remotes/origin/main` apontam ambos para **`c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`** (`commit: feat(dashboard): implement local backend and security hardening` em `.git/logs/HEAD`, linha 9).
- **Versão e dependências Python:** `__version__ = "0.5.0"` em [__init__.py](../src/neuropilot_local/__init__.py#L3); [requirements-dashboard.txt](../requirements-dashboard.txt) contém 10 pacotes fixados (`fastapi==0.167.0`, `pydantic==2.14.4`, `uvicorn==0.56.0`, `starlette==1.10.0` e transitivas); [requirements.txt](../requirements.txt) intacto.
- **Estado do I5a/I5a.1:** [I5A_FINAL_AUDIT.md](I5A_FINAL_AUDIT.md) registra parecer **`APPROVED`** (`4/4 RESOLVED`, `0` novos achados, `921 passed in 8.69s` reproduzidos pelo auditor).
- **Desvio documental pré-commit observado:** [AGENTS.md](../AGENTS.md#L7) e [ROADMAP.md](../ROADMAP.md#L158) ainda trazem a frase de pré-commit *"Versionamento do I5a/I5a.1 permanece pendente de aprovação humana"*, anterior ao commit `c641e56`; a reconciliação poderá ser feita na abertura/encerramento do I5b.

### 1.2 Evidências fornecidas pelo operador e limitações desta sessão

- **Fornecido pelo operador (não reproduzido nesta sessão):** `working tree clean`, alinhamento `main` / `origin/main`, `921 passed` (`9.10s` no terminal nativo), `Node.js v22.18.0`, `npm 10.9.3`, `/usr/bin/google-chrome` e `/usr/bin/firefox` disponíveis.
- **Bloqueio do launcher nesta sessão:** a execução de `git rev-parse HEAD && git status --short` no sandbox falhou antes do spawn (`fork/exec /home/felipe/.local/bin/agy.1796901864526454472.old: no such file or directory.`). Nenhuma verificação de shell (`git status`, `pytest`, `node`, `npm`, `npm view`) foi executada nesta sessão; o Checkpoint 0 da implementação deverá confirmá-las em terminal operacional.
- **Limitação histórica preservada:** a execução anterior do Codex em I5a.1 permanece classificada como `INCOMPLETE` (interrupção após 57 aprovações em `test_health`, causa raiz não confirmada, não reproduzida em terminal nativo).

---

## 2. Contratos disponíveis no backend (verificados no código real do I5a/I5a.1)

Inspeção integral de [dashboard_schemas.py](../src/neuropilot_local/dashboard_schemas.py), [dashboard_api.py](../src/neuropilot_local/dashboard_api.py), [dashboard_service.py](../src/neuropilot_local/dashboard_service.py), [dashboard_server.py](../src/neuropilot_local/dashboard_server.py) e [cli.py](../src/neuropilot_local/cli.py):

### 2.1 Rotas efetivamente existentes (`GET` e `HEAD` apenas; demais retornam `405`)

| Rota | Modelo de resposta | Regras e detalhes reais do código |
| --- | --- | --- |
| `/api/v1/health` | `Health` | `{status: "ok", read_only: true, version: str, experimental_evaluation: "not_evaluated"}` |
| `/api/v1/about` | `About` | `{version, python, read_only: true, schemas: {manifest: [1,2,3], quality: 1, resources: 1, report: 1}, limits: {read_limits, catalog_limits, response_limits, pagination}, known_limitations: string[], warnings_and_limitations: string[], experimental_evaluation: "not_evaluated"}` |
| `/api/v1/overview` | `Overview` | `{total_entries, valid_entries, invalid_entries, catalog_truncated, max_catalog_entries, by_state, report_pair, reports_considered, inconsistencies_total, technical_integrity_only: true, technical_verdicts: Record<"integrity"\|"completeness"\|"conformance"\|"reproducibility", VerdictCounts>, note, experimental_evaluation}` |
| `/api/v1/sessions` | `SessionPage` | Query params estritos (sem chaves duplicadas ou extras): `state` (`created\|recording\|stopping\|completed\|failed\|interrupted\|invalid`), `report_status` (`absent\|missing_json\|missing_markdown\|invalid_json\|invalid_markdown\|mismatch\|consistent`), `search` (`^[0-9a-f-]{1,36}$` — **somente minúsculas hex/hífen**), `limit` (`1..200`, padrão `50`), `offset` (`>= 0`, padrão `0`). **Ordem real:** lexicográfica por nome do diretório (`_names()`), não por `created_at`. |
| `/api/v1/sessions/{session_id}` | `SessionDetail` | Valida UUID v4 (`400 invalid_session_id`, `404 session_not_found`). Retorna `200` mesmo para sessão com `status: "invalid"` (manifesto corrompido). `report_projection` só vem preenchido quando `report_pair.status == "consistent"` e o `report.json` revalidado pertence à sessão; caso contrário vem `null` com `report_unavailable_reason` e `fallback_note`. |
| `/api/v1/sessions/{session_id}/media` | `StreamingResponse` | `200`, `206 Partial Content`, `416 Range Not Satisfiable`, `409 session_active`, `404 media_not_available`. Extensões suportadas: `.mkv` (`video/x-matroska`), `.mp4` (`video/mp4`), `.webm` (`video/webm`). Chunks de `128 KiB`, `Accept-Ranges: bytes`, `Cache-Control: no-store`. |
| `/api/v1/openapi.json` | JSON OpenAPI | Gerado pelo FastAPI; `/docs` e `/redoc` desabilitados (zero CDN). |
| `/` | HTML mínimo (`INDEX_HTML`) | Atualmente sem `<script>` e sem diretório estático; usado por `test_index_page_is_minimal_and_offline` em [test_dashboard_api.py](../tests/test_dashboard_api.py#L196-L202). |

- **Explicitamente ausentes no backend (e fora do escopo do I5b):** `/api/v1/sessions/{id}/resources/series` (`404`) e `/api/v1/sessions/{id}/report/markdown` (`404`). Toda a UI trabalha **exclusivamente** sobre as 6 rotas acima.
- **Envelope de erro padronizado (`ErrorEnvelope`):** `{error: {code: ErrorCode, message: string}}` (16 códigos estáveis em [dashboard_schemas.py](../src/neuropilot_local/dashboard_schemas.py#L15-L20)).
- **Projeção `ReportProjection` (`REPORT_SPEC` em [dashboard_service.py](../src/neuropilot_local/dashboard_service.py#L153-L216)):** expõe `provenance`, `artifacts`, `quality` (`origin`, `checks`, `summary` incluindo `temporal.intervals_ms` e `temporal.histogram`), `resources` (`origin`, `sampling`, `host`, `gpu`, `metrics` separado em `host_global`/`neuropilot_tree`/`video_growth`, `final_sample`), `storage` (`configured`, `observed`), `missing_information`, `inconsistencies`, `warnings_and_limitations`, `projection_notes`, `execution`.

---

## 3. Arquitetura proposta (Frontend)

### 3.1 Estrutura de diretórios (`frontend/`)

```text
frontend/
├── package.json
├── package-lock.json              # Lockfile versionado (Q5)
├── tsconfig.json                  # strict: true, noUncheckedIndexedAccess: true
├── vite.config.ts                 # Build estático offline + proxy dev local
├── vitest.config.ts               # jsdom, setup RTL + axe
├── playwright.config.ts           # Condicional (Q6), loopback-only
├── index.html                     # Sem CDN, sem fontes externas, lang="pt-BR"
├── src/
│   ├── main.tsx
│   ├── App.tsx                    # Router + ThemeProvider + ErrorBoundary + AppShell
│   ├── api/
│   │   ├── types.ts               # Contratos TS espelhando dashboard_schemas.py + REPORT_SPEC
│   │   ├── client.ts              # Fetch same-origin, AbortController, parsing de ErrorEnvelope
│   │   └── endpoints.ts           # getHealth, getAbout, getOverview, getSessions, getSessionDetail, mediaUrl
│   ├── hooks/
│   │   ├── useQuery.ts            # Fetch leve com abort, reload, estados loading/error/data (sem lib externa pesada)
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
│       ├── SessionDetailPage.tsx  # /sessions/:sessionId (hub administrativo + abas ou links diretos)
│       ├── IntegrityPage.tsx      # /integrity e /integrity/:sessionId
│       ├── ResourcesPage.tsx      # /resources e /resources/:sessionId
│       ├── PlaybackPage.tsx       # /playback e /playback/:sessionId
│       ├── AboutPage.tsx          # /about
│       └── NotFoundPage.tsx       # Fallback interno de rota SPA
└── tests/
    ├── setup.ts                   # jest-dom + matchers axe + limpeza DOM
    ├── fixtures/                  # Payloads sintéticos espelhando dashboard_schemas.py (v1/v2/v3, fallback, invalid, null)
    ├── unit/                      # format.ts, guards.ts, client.ts (erros/abort)
    ├── components/                # NullableValue, StatusBadge, ChartCard, Theme, AppShell
    ├── pages/                     # Testes RTL + a11y das páginas em todos os estados
    └── e2e/                       # Playwright condicional (Q6), fixtures sintéticas + interceptador offline
```

### 3.2 Roteamento, camada de API, estado e tratamento de erros

- **Rotas SPA explícitas:**
  - `/` — Overview
  - `/files` — Catálogo de sessões (query params sincronizados na URL: `?state=&report_status=&search=&limit=&offset=`)
  - `/sessions/:sessionId` — Visão administrativa consolidada da sessão (com acesso direto a Integrity, Resources e Playback)
  - `/integrity` e `/integrity/:sessionId` — Integridade técnica reproduzida de `report.json`
  - `/resources` e `/resources/:sessionId` — Estatísticas computacionais consolidadas e armazenamento
  - `/playback` e `/playback/:sessionId` — Reprodução manual de mídia compatível
  - `/about` — Versão dinâmica, schemas, limites (`A06`), limitações conhecidas (`I4B-06`) e advertências
- **Camada de acesso à API (`src/api/client.ts`):**
  - Usa exclusivamente caminhos relativos same-origin (`/api/v1/...`), **nunca** URLs absolutas hardcoded.
  - Suporta `AbortSignal` em toda chamada para evitar *race conditions* ao trocar filtros/sessão rapidamente.
  - Interpreta `ErrorEnvelope` (`{error: {code, message}}`) e diferencia falhas de rede/servidor indisponível (`network_error`) de recusas tipadas (`400`, `403`, `404`, `409`, `500`, `503`).
  - No filtro `search` de `/api/v1/sessions`, normaliza para minúsculas (`trim().toLowerCase()`) e valida contra `^[0-9a-f-]{0,36}$` no cliente com feedback imediato antes de disparar `400 invalid_parameter`.
- **Gerenciamento de estado:** propositalmente enxuto, sem Redux/Zustand/TanStack Query:
  - **Estado de navegação e filtros:** URL (`react-router-dom` `useSearchParams` / `useParams`), garantindo links compartilháveis localmente e navegação por histórico do navegador.
  - **Estado assíncrono de leitura:** hook leve `useQuery` com `AbortController`, botão explícito de atualização manual (`Atualizar`), sem *polling* em segundo plano (respeita simplicidade e evita tráfego contínuo).
  - **Estado global mínimo:** apenas `ThemeContext` (`light` / `dark`) e seleção da sessão ativa para facilitar alternar entre Integrity, Resources e Playback sem perder o contexto.
- **Tratamento de erros:** `ErrorBoundary` de topo impedindo tela branca, `ErrorState` por seção com código de erro sanitizado e botão "Tentar novamente", e tratamento dedicado de `HTMLMediaElement.error` no player.

---

## 4. Design system e UI/UX

- **Linguagem visual:** observabilidade técnica limpa, alta legibilidade de dados, fontes nativas do sistema (`system-ui`, `ui-monospace` para UUIDs, hashes SHA-256 e códigos), números tabulares (`font-variant-numeric: tabular-nums`) em todas as tabelas e KPIs.
- **Dark mode e light mode:** tokens semânticos em CSS custom properties (`--bg`, `--surface`, `--surface-elevated`, `--border`, `--text-primary`, `--text-muted`, `--accent`, `--status-passed`, `--status-failed`, `--status-inconclusive`, `--status-unavailable`, `--status-warning`), inicializados por `prefers-color-scheme` com alternador persistido somente em `localStorage`.
- **Diferenciação epistêmica obrigatória na UI:**
  1. **Selo permanente no cabeçalho:** `Somente leitura · Loopback` + **`experimental_evaluation: not_evaluated`** (nunca verde de "aprovado").
  2. **Integridade técnica ≠ avaliação experimental:** vereditos `passed`/`failed`/`inconclusive` de `quality.json` exibem sempre o rótulo explícito *"Integridade técnica (reproduzida de quality.json) — não equivale a critério CA-*"*.
  3. **`null` ≠ `0`:** componente dedicado `<NullableValue>` renderiza `null`/`undefined` como `—` + badge `Indisponível` (com motivo em tooltip/subtexto), enquanto `0` numérico renderiza `0` com unidade explícita (`0 bytes`, `0.0%`).
  4. **Separação visual de grupos de recursos:** seções/cartões distintos para **Máquina (global — inclui outros processos)**, **Árvore NeuroPilot (FFmpeg incluído)**, **Crescimento do vídeo**, **Amostra final (fora das estatísticas)** e **Armazenamento**.
- **Estados obrigatórios:** `LoadingState` (skeletons sem layout shift), `EmptyState` (ex.: raiz vazia, filtros sem resultado, sessão sem seleção), `UnavailableState` (ex.: `report_projection === null` exibindo `report_unavailable_reason` + `fallback_note` com comando CLI `report`, sem inventar métricas), `ErrorState` (código + mensagem sanitizada + recarregar).
- **Responsividade e acessibilidade (WCAG 2.1 AA):**
  - Layout fluido de 360 px (mobile/janela dividida) até 1920 px+, sidebar fixa em desktop e drawer acessível com foco preso/ESC em viewports estreitas.
  - Contraste ≥ 4,5:1 em ambos os temas, link "Pular para o conteúdo principal", landmarks (`<header>`, `<nav>`, `<main>`), `aria-live="polite"` para carregamento/erros/contagem de página, ícones/textos redundantes em badges (nunca depender apenas de cor) e **alternativa tabular acessível** ao lado/abaixo de todos os gráficos Recharts.

---

## 5. Mapa de páginas e componentes

| Página | Rota | Endpoints consumidos | Componentes principais |
| --- | --- | --- | --- |
| **Overview** | `/` | `GET /api/v1/overview`, `GET /api/v1/health` | `KpiGrid` (total, válidas, inválidas, relatórios consistentes, inconsistências), `StateDistributionChart` (Recharts barras por `by_state`), `ReportPairSummary` (`report_pair`), `TechnicalVerdictsChart` (Recharts barras empilhadas/agrupadas de `technical_verdicts` com nota `technical_integrity_only`), alerta de `catalog_truncated`, atalhos para `/files`. |
| **Catálogo (Files)** | `/files` | `GET /api/v1/sessions` | `SessionsFilterBar` (`state`, `report_status`, `search` hex prefixo, `limit` 25/50/100/200), aviso explícito de ordenação por UUID e de `catalog_truncated`, `SessionsTable` (exibe entradas `valid` e `invalid` com `error` sanitizado, badges de estado e `report_pair_status`, links para Detalhe/Integrity/Resources/Playback), `PaginationBar` (`offset`, `total`, `has_more`). |
| **Detalhes Administrativos** | `/sessions/:sessionId` | `GET /api/v1/sessions/{id}` | `SessionHeader` (UUID, schema v1/v2/v3, estado, `created_at`, ações de navegação para Integrity/Resources/Playback), `ManifestSummaryCard` (`configuration` sem `sessions_root`, `versions`, `recording`, `monitoring`), `ArtifactAvailabilityTable` (`manifest`, `quality`, `resources`, `video`), `ReportPairCard` (`status` + `reason`), `FallbackNotice` quando `report_projection == null`, `ProvenanceTable`, `MissingInfoTable`, `InconsistenciesTable`, `ProjectionNotesAlert`. |
| **Integridade** | `/integrity/:sessionId?` | `GET /api/v1/sessions` (seletor quando sem ID) + `GET /api/v1/sessions/{id}` | `SessionPicker`, `FallbackNotice` se sem `report_projection`, `QualityOriginBanner` (`analysis_digest`, `reproduced_without_reinterpretation`), `VerdictCards` (4 conceitos: integridade, completude, conformidade, reprodutibilidade + justificativas/notas), `ConformanceItemsTable` (`codec`, `resolution`, `duration`), `ContainerStreamSummary`, `PacketsVsDecodePanel` (separação explícita + `dts_missing` informativo), `IntervalHistogramChart` (Recharts sobre `temporal.histogram`: `<0.5T`, `0.5T–1.5T`, `1.5T–2.5T`, `≥2.5T` + tabela) e `IntervalStatsTable` (`min`–`max`, `mean`, `stdev`). |
| **Recursos** | `/resources/:sessionId?` | `GET /api/v1/sessions` (seletor) + `GET /api/v1/sessions/{id}` | `SessionPicker`, `FallbackNotice` se sem `report_projection`, `SamplingSummaryCards` (`status`, `expected/attempted/written`, `missed`, `temporal_coverage`, `collector_errors`, `errors_by_source`), `HostGpuInfoCards`, 3 blocos isolados (`host_global`, `neuropilot_tree`, `video_growth`) com `ResourceMetricsTable` (unidade, válidas, ausentes, disponibilidade, cobertura efetiva, `min`/`p50`/`p95`/`p99`/`max`, motivos de ausência) + gráficos Recharts **somente consolidados** (barras de disponibilidade/cobertura efetiva e comparação `min`/`p50`/`p95`/`max` por métrica), `FinalSampleCard` (separado das estatísticas) e `StorageCard` (`configured` vs `observed`, `storage_guard`, `budget`). |
| **Reprodução (Playback)** | `/playback/:sessionId?` | `GET /api/v1/sessions` (seletor) + `GET /api/v1/sessions/{id}` + `<video src="/api/v1/sessions/{id}/media">` | `SessionPicker`, `MediaCompatibilityBanner` (`media_info.compatibility_note` sempre visível — A04), `MediaBlockedCard` quando `!playable_allowed` (`blocked_reason` ou `409 session_active`), `VideoPlayerCard` (`<video controls preload="metadata">`, controles informativos de posição/duração e tratamento de erro `HTMLMediaElement` explicando incompatibilidade de MKV/H.264 sem remux), `MediaMetadataPanel` (`artifact_name`, `size_bytes`, `media_type`, resumo de `video_stream` se houver relatório). |
| **About** | `/about` | `GET /api/v1/about`, `GET /api/v1/health` | `VersionCard` (`version` dinâmica, Python, `read_only`), `SupportedSchemasTable`, `LimitsCards` (4 cartões distintos conforme A06: `read_limits`, `catalog_limits`, `response_limits` + `applies_to`, `pagination` + `note`), `KnownLimitationsList` (incluindo `I4B-06` e MKV/H.264), `WarningsList` e declaração `experimental_evaluation: not_evaluated`. |

---

## 6. Fluxos de interação

1. **Entrada em Overview (`/`):** carrega `/api/v1/overview` e `/api/v1/health`. Se `total_entries === 0`, exibe `EmptyState` explicando que a raiz autorizada não possui sessões; se `catalog_truncated === true`, exibe alerta explícito indicando o teto `max_catalog_entries`. Clicar em um estado ou no link de catálogo navega para `/files` com filtro pré-aplicado.
2. **Busca, filtro e paginação em Files (`/files`):** alterar `state`, `report_status` ou `search` reseta `offset=0` e atualiza query string da URL; `search` aceita apenas prefixo hex/hífen minúsculo (caracteres inválidos mostram aviso inline sem disparar erro 400). Clicar numa sessão `valid` abre `/sessions/:id`; clicar numa sessão `invalid` abre `/sessions/:id` exibindo o cartão de erro sanitizado (`status: "invalid"`).
3. **Sessão sem relatório consistente (Fallback Q3):** ao abrir `/sessions/:id`, `/integrity/:id` ou `/resources/:id` para uma sessão com `report_pair.status !== "consistent"` (ex.: `absent`, `mismatch`, `missing_markdown`), a UI exibe os metadados administrativos seguros de `manifest`, a tabela `artifacts_availability`, o estado exato de `report_pair` e `fallback_note` (orientando o comando CLI `report`), mantendo ausentes os blocos de integridade/recursos sem fabricar valores.
4. **Inspeção de Integrity e Resources:** quando `report_projection` está presente, o usuário navega entre sessões pelo `SessionPicker` (preservando a aba atual) ou alterna entre Detalhe, Integridade, Recursos e Playback da mesma sessão. Valores `null` exibem `— (Indisponível)` com motivo; gráficos Recharts possuem alternador/bloco tabular acessível.
5. **Reprodução manual em Playback (`/playback/:id`):** antes de montar `<video>`, a UI consulta `media_info` em `/api/v1/sessions/{id}`. Se `playable_allowed === false`, bloqueia o player e exibe `blocked_reason`. Se `true`, monta `<video src="/api/v1/sessions/{id}/media" controls preload="metadata">`: o navegador faz requisições `GET` com `Range: bytes=...` (HTTP `206`) para busca de posição. Se o evento `onError` disparar (ex.: MKV em navegador sem suporte), a UI exibe diagnóstico claro preservando o arquivo original sem tentar remux.
6. **Alternância de tema e About:** botão de tema no cabeçalho alterna `data-theme="dark"|"light"` instantaneamente sem recarregar dados; `/about` mostra versão dinâmica e limites reais retornados pela instância conectada.

---

## 7. Dependências propostas (nenhuma instalada nesta etapa)

- **Python (`requirements.txt` e `requirements-dashboard.txt`):** **zero novas dependências Python**; ambos os arquivos permanecem preservados integralmente.
- **Política de versões frontend:** como não foi executada resolução contra o registro npm nesta sessão (bloqueio do launcher + restrição de não instalar), **não propomos números de patch não verificados**. As faixas abaixo definem a compatibilidade-alvo para `Node.js v22.18.0` / `npm 10.9.3`, e as versões exatas só serão propostas e fixadas em `frontend/package-lock.json` após validação real (`npm view` / `npm install --dry-run`) no Checkpoint 1:

| Categoria | Pacote | Justificativa técnica | Nota de compatibilidade a verificar no Checkpoint 1 |
| --- | --- | --- | --- |
| **Runtime SPA** | `react`, `react-dom` | Base aprovada (Q1) para componentes tipados e testes RTL. | Definir React `18.3.x` vs `19.x` **em conjunto com `recharts` e `@radix-ui/*`** (evitar conflito de peerDependencies ou `--legacy-peer-deps`). |
| **Roteamento** | `react-router-dom` | Rotas explícitas, `useSearchParams` e navegação SPA acessível. | Compatível com React selecionado (v6/v7). |
| **Gráficos** | `recharts` | Gráficos declarativos aprovados (Q1) para dados consolidados (barras/histograma/percentis). | Verificar compatibilidade direta com React 18 (Recharts 2.x) ou React 19 (Recharts 3.x) sem warnings. |
| **UI / Ícones** | `lucide-react`, `clsx`, `tailwind-merge` + primitivos mínimos `@radix-ui/react-tabs`, `@radix-ui/react-select`, `@radix-ui/react-tooltip`, `@radix-ui/react-dialog` | Subconjunto enxuto de shadcn/ui (Q1) com acessibilidade WAI-ARIA pronta sem instalar catálogo inteiro. | Verificar peerDependencies com a versão escolhida de React. |
| **Build / TS / CSS** | `typescript`, `vite`, `@vitejs/plugin-react`, `tailwindcss` (+ plugin Vite ou `postcss`/`autoprefixer` conforme v3 vs v4), `@types/react`, `@types/react-dom` | Compilação tipada estrita e geração de bundle estático 100% offline. | Verificar compatibilidade entre Tailwind v3/v4, shadcn/ui e Node 22.18. |
| **Testes unitários/UI** | `vitest`, `jsdom`, `@testing-library/react`, `@testing-library/user-event`, `@testing-library/jest-dom`, `vitest-axe` (ou `axe-core`) | Testes rápidos, offline, de componentes, navegação, estados e acessibilidade. | Alinhar versão do Vitest com Vite. |
| **E2E (condicional Q6)** | `@playwright/test` | Validação E2E em navegador real sobre fixtures sintéticas. | **Condicional:** avaliar primeiro `channel: "chrome"` / `executablePath: "/usr/bin/google-chrome"` existente antes de qualquer pedido de download de navegador adicional. |

---

## 8. Integração frontend / backend (same-origin)

Para manter **100% de compatibilidade com os 921 testes Python existentes** e servir a SPA compilada na mesma origem (`http://127.0.0.1:<porta>`):

1. **Extensão mínima e opcional em [dashboard_api.py](../src/neuropilot_local/dashboard_api.py), [dashboard_server.py](../src/neuropilot_local/dashboard_server.py) e [cli.py](../src/neuropilot_local/cli.py)** (módulos do próprio I5, nenhum módulo protegido I1–I4b tocado):
   - `create_app(service, *, port, host="127.0.0.1", static_dir: Path | None = None)`:
     - Quando `static_dir is None` (**padrão atual**): comportamento **idêntico ao I5a** (`/` devolve `INDEX_HTML` sem `<script>` e com `default-src 'none'`; `/files`, `/assets/...` devolvem `404 not_found`). Garante **0 regressões** nos 921 testes existentes, incluindo `test_index_page_is_minimal_and_offline`.
     - Quando `static_dir` é fornecido (validado via `normalize_root` + `reject_symlinks`, existindo `index.html` regular sem symlink):
       - Serve arquivos estáticos sob `/assets/{asset_path}` (confinados estritamente dentro de `static_dir / "assets"`, somente arquivos regulares abertos com `O_RDONLY | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK`, checagem `S_ISREG`, limite explícito de leitura por asset, ex.: `16 MiB`, allowlist de extensões `.js`, `.css`, `.svg`, `.png`, `.woff2`, `.ico`, `.map` opcionalmente excluído).
       - Serve `static_dir / "index.html"` nas **rotas SPA explicitamente listadas** (`/`, `/files`, `/about`, `/sessions/{session_id}`, `/integrity`, `/integrity/{session_id}`, `/resources`, `/resources/{session_id}`, `/playback`, `/playback/{session_id}`).
       - **Nunca** usa wildcard cego que engula `/api/*`, `/docs`, `/redoc` ou `/etc/passwd`: qualquer rota fora da allowlist SPA e fora de `/api/v1/*` continua retornando `404` com `ErrorEnvelope` JSON!
   - `cli.py dashboard`: adiciona argumento opcional `--static-dir <caminho>` (ver Decisão `D-I5B-01` na Seção 14 sobre auto-detecção opcional de `frontend/dist` na CLI vs exigência explícita de `--static-dir`).
2. **Desenvolvimento local com Vite (`vite.config.ts`):**
   - `server.host = "127.0.0.1"`, `server.port = 5173`, `strictPort: true`.
   - Proxy de `/api` para `http://127.0.0.1:8765` com `changeOrigin: true` e reescrita/remoção de `Origin`/`Sec-Fetch-Site` **apenas no proxy de desenvolvimento do Vite**, mantendo o middleware Python `LocalSecurityMiddleware` 100% estrito (sem CORS, sem enfraquecer validação de `Host`/`Origin` em produção).

---

## 9. Segurança e privacidade

### 9.1 Content-Security-Policy específica por tipo de rota (conforme nota preventiva de [I5A_FINAL_AUDIT.md](I5A_FINAL_AUDIT.md#L146))

| Tipo de rota | `Content-Security-Policy` | `Cache-Control` | Observação |
| --- | --- | --- | --- |
| **API JSON (`/api/v1/*`, `/api/v1/openapi.json`, recusas 4xx/5xx)** | `default-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'` | `no-store` | **Idêntico ao I5a**; preserva 100% de `assert_security_headers`. |
| **Mídia (`/api/v1/sessions/{id}/media`)** | `default-src 'none'; media-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'` | `no-store` | Mantém `default-src 'none'` (compatível com testes I5a), permite reprodução same-origin, impede scripts/framing e não grava vídeo no cache do navegador. |
| **HTML mínimo fallback (`/` com `static_dir=None`)** | `default-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'` | `no-store` | **Idêntico ao I5a**. |
| **SPA HTML (`index.html` com `static_dir` ativo)** | `default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; media-src 'self'; font-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'` | `no-store` | **`script-src 'self'`** estrito (zero `'unsafe-inline'`, zero `'unsafe-eval'`, zero CDN/HTTPS). Ver Decisão `D-I5B-03` sobre `style-src 'unsafe-inline'` exigido por estilos inline de posicionamento de Radix UI/Recharts vs eliminação de estilos inline. |
| **Assets estáticos (`/assets/*`)** | `default-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'` | `no-store` (ou `immutable` apenas em assets com hash — ver `D-I5B-07`) | Sem execução direta como documento; `X-Content-Type-Options: nosniff` impede MIME sniffing. |

### 9.2 Garantias adicionais de segurança e privacidade

- **Loopback e anti-DNS-rebinding intactos:** `LocalSecurityMiddleware` permanece inalterado quanto a `Host`, `Origin`, `Sec-Fetch-Site`, `GET`/`HEAD` apenas, bloqueio de WebSockets (`1008`) e zero headers `Access-Control-*`.
- **Confinamento rigoroso de `static_dir`:** `normalize_root` + `reject_symlinks` + verificação `resolved.is_relative_to(root)` + abertura não-bloqueante `O_NOFOLLOW | O_NONBLOCK` + `S_ISREG`; links simbólicos, FIFOs, subdiretórios fora de `assets/` ou nomes com `..` são recusados com `404`/`400` sem vazar caminhos do host.
- **Zero CDN, zero telemetria, zero serviços externos:** nenhuma fonte remota, nenhum link externo em `index.html`/CSS/JS, nenhum analytics. Verificado automaticamente por inspeção do bundle `frontend/dist/` e por interceptador de rede no E2E.
- **Privacidade e anti-XSS no frontend:** proibição de `dangerouslySetInnerHTML`; todo texto vindo da API é renderizado via JSX escapado; nenhum dado de sessão é gravado em `localStorage`/`sessionStorage` (apenas a preferência `light`/`dark` do tema).
- **Mídia sem transcodificação (`A04`):** `<video>` consome somente `/api/v1/sessions/{id}/media`; nenhuma ferramenta de vídeo é invocada; incompatibilidade de contêiner/codec é exibida com transparência.

---

## 10. Estratégia de testes e Harness Engineering

### 10.1 Checkpoints persistentes contra esgotamento de quota

Para evitar perda de evidências em caso de esgotamento de quota ou interrupção (como ocorreu no Checkpoint A do I5a e na tentativa incompleta do Codex em `test_health`), cada etapa da futura implementação do I5b deverá atualizar imediatamente um registro persistente no repositório (em `docs/I5B_IMPLEMENTATION_REPORT.md` — seção de checkpoints append-only) **antes** de avançar para a etapa seguinte:

| Checkpoint | Gatilho | Evidências persistidas imediatamente |
| --- | --- | --- |
| **CP-0 (Baseline pré-instalação)** | Início do I5b, antes de qualquer `npm install` ou edição | `git rev-parse HEAD`, `git status --short`, `node -v`, `npm -v`, `google-chrome --version`, `pip check`, execução dos **`921` testes Python** (`-W error -p no:cacheprovider`) + snapshot SHA-256 dos arquivos protegidos (`requirements.txt`, `requirements-dashboard.txt`, `__init__.py`, módulos I1–I4b, `dashboard_service.py`, `dashboard_schemas.py`). |
| **CP-1 (Dependências frontend e compatibilidade)** | Após resolução e instalação autorizada em `frontend/` | Versões exatas resolvidas em `frontend/package-lock.json`, saída de `npm --prefix frontend ls --depth=0`, confirmação de zero alterações em `requirements*.txt` e `921 passed` preservados. |
| **CP-2 (Integração backend estática + CSP por rota)** | Após RED → GREEN de `tests/test_dashboard_static.py` | Contagem RED e GREEN, execução de `921` anteriores isolados + novos testes Python (`-W error`). |
| **CP-3 (Scaffold, API client, Design System, Shell)** | Após RED → GREEN do núcleo frontend | `typecheck`, `vitest run` (unit + core components), `vite build` e verificação de zero URLs externas no `frontend/dist/`. |
| **CP-4 (Páginas em dois lotes: 4A Overview/Files/Detail/About; 4B Integrity/Resources/Playback)** | Ao concluir cada lote | Contagem RED → GREEN por lote, testes `a11y` (`axe`), `typecheck` e `build`. |
| **CP-5 (E2E condicional + Verificação final)** | Fim da implementação | Resultado da avaliação de Playwright + `/usr/bin/google-chrome` (explícito: `PASSED` ou `BLOCKED` com motivo técnico), suíte Python completa (`-W error`), suíte Vitest/RTL/a11y completa, build limpo, `git diff --check` e conferência de arquivos protegidos. |

- **Regra operacional contra contornos:** em caso de travamento ou falha ambiental de execução (similar ao bloqueio `INCOMPLETE` observado anteriormente no Codex), registrar exatamente o comando, o estágio e o estado `INCOMPLETE`, **nunca** desabilitar testes, enfraquecer asserções ou alterar testes existentes para contornar a restrição.

### 10.2 Pirâmide de testes do I5b (fixtures sintéticas apenas, RED → GREEN → REFACTOR)

1. **Testes Python preservados e novos (`pytest` com `-W error -p no:cacheprovider`):**
   - Preservação integral dos **921 testes existentes** (0 alterações nos arquivos de teste existentes).
   - Novo `tests/test_dashboard_static.py`: valida `static_dir=None` (compatibilidade total), `static_dir` válido (servindo `index.html` nas rotas SPA e `/assets/*`), CSP diferenciada por rota (JSON vs mídia vs SPA HTML vs assets), recusa de symlinks/FIFO/path traversal em `static_dir`, `404` JSON preservado em `/api/v1/unknown` e rotas fora da allowlist, CLI `--static-dir` e ausência de efeitos colaterais na raiz de sessões.
2. **Testes unitários e de componentes (`Vitest` + `React Testing Library` + `axe`):**
   - `format.ts` / `guards.ts` / `client.ts`: `null` nunca vira `0`, validação de `search`, parsing de `ErrorEnvelope`, cancelamento via `AbortController`.
   - Todas as 7 páginas/visões testadas nos estados **loading**, **empty**, **error**, **unavailable/fallback (`report_projection === null`)**, **invalid session**, **inconsistent** e **data complete** (v1, v2 e v3).
   - Asserções explícitas de privacidade e fidelidade epistêmica: `experimental_evaluation: not_evaluated` sempre visível; nenhum `sessions_root` ou caminho privado no DOM; vereditos técnicos nunca rotulados como CA-*; grupos `host_global` / `neuropilot_tree` / `video_growth` / `final_sample` separados; erro `MEDIA_ERR_SRC_NOT_SUPPORTED` tratado com mensagem transparente.
   - Acessibilidade: testes `axe` sem violações críticas/sérias, alternância dark/light e navegação por teclado.
3. **Verificação estática do bundle offline:** script/teste verificando que `frontend/dist/` não contém `http://` ou `https://` externos, fontes CDN nem scripts inline em `index.html`.
4. **Testes E2E condicionais (`Playwright` com `/usr/bin/google-chrome`, Q6):**
   - Backend real `DashboardServer` em `127.0.0.1` porta `0` servindo `frontend/dist/` sobre fixtures sintéticas em `tmp_path` (incluindo um pequeno arquivo `.mp4`/`.webm` sintético estático de fixture para testar `<video>`/`206 Range` sem invocar FFmpeg).
   - Interceptador de rede do Playwright falhando imediatamente se o navegador tentar **qualquer** requisição fora de `http://127.0.0.1:<porta>`.
   - Verificação de snapshot da raiz de sessões idêntico antes e depois da suíte E2E.

---

## 11. Critérios de aceitação verificáveis do I5b

1. **Preservação integral da baseline:** os **921 testes Python** anteriores passam sem modificações com `-W error`; [requirements.txt](../requirements.txt), [requirements-dashboard.txt](../requirements-dashboard.txt), [__init__.py](../src/neuropilot_local/__init__.py) (`0.5.0`), `dashboard_service.py`, `dashboard_schemas.py` e todos os módulos I1–I4b permanecem intactos.
2. **Aderência estrita aos contratos existentes:** o frontend consome exclusivamente as 6 rotas existentes `/api/v1/*`; nenhuma rota de `resources/series`, Markdown bruto ou nova análise é criada; `experimental_evaluation = not_evaluated` visível em toda a aplicação.
3. **Cobertura funcional completa:** Overview, Catálogo com filtros e paginação, Detalhes administrativos, Integridade reproduzida, Recursos consolidados (sem séries temporais), Playback manual com aviso A04, About dinâmico, dark/light mode e estados loading/empty/error/unavailable implementados e testados.
4. **Fidelidade de dados:** valores `null` nunca renderizam `0`; métricas globais, árvore NeuroPilot e amostra final permanecem separadas; falhas de mídia no navegador não alteram o arquivo nem sugerem transcodificação.
5. **Segurança e operação offline:** CSP por tipo de rota (com `default-src 'none'` preservado na API JSON e `script-src 'self'` estrito na SPA), loopback-only, zero CORS, zero CDN/telemetria/fontes externas, confinamento rigoroso de `static_dir` e zero efeitos colaterais em `sessions_root`.
6. **Qualidade, acessibilidade e distribuição (`Q5`):** `frontend/package-lock.json` versionado; `node_modules/`, `frontend/dist/` e caches fora do Git; `typecheck`, Vitest/RTL/a11y, testes Python novos e build estático aprovados; checkpoints persistidos; parecer `APPROVED` na auditoria independente do I5b.

---

## 12. Etapas incrementais de implementação (pós-autorização)

1. **Etapa 0 (Checkpoint 0):** persistir autorização do I5b (`docs/I5B_AUTHORIZATION.md`), reconciliar menção de versionamento pendente do I5a se autorizado, validar baseline (`921 passed`, `pip check`, `node`, `npm`, `google-chrome`).
2. **Etapa 1 (Checkpoint 1):** atualizar `.gitignore`, criar `frontend/package.json`, validar compatibilidade de versões por dry-run contra Node 22.18/npm 10.9, instalar pacotes autorizados em `frontend/node_modules/` e gerar `frontend/package-lock.json`.
3. **Etapa 2 (Checkpoint 2 — Backend mínimo):** RED → GREEN → REFACTOR para `static_dir` confinado, rotas SPA allowlisted e CSP por tipo de rota em `dashboard_api.py`, `dashboard_server.py` e `cli.py`, com `tests/test_dashboard_static.py`.
4. **Etapa 3 (Checkpoint 3 — Fundação UI):** scaffold Vite/TS/Tailwind, tokens dark/light, primitivos shadcn/ui seletivos, `src/api/*`, `AppShell`, estados base e validação de build offline.
5. **Etapa 4A (Checkpoint 4A):** páginas **Overview**, **Files (Catálogo)**, **Session Detail** e **About** + testes RTL/a11y.
6. **Etapa 4B (Checkpoint 4B):** páginas **Integrity**, **Resources** (somente gráficos consolidados) e **Playback** (mídia genérica sintética) + testes RTL/a11y.
7. **Etapa 5 (Checkpoint 5 — E2E condicional e fechamento técnico do I5b):** testar viabilidade do Playwright com `/usr/bin/google-chrome`, executar E2E se viável, rodar suítes completas (Python + Frontend + build + auditoria de URLs externas + `git diff --check`), consolidar `docs/I5B_IMPLEMENTATION_REPORT.md` e aguardar auditoria independente do I5b (mantendo versão `0.5.0`; elevação para `0.6.0` fica reservada ao encerramento final do I5 após aprovação da auditoria do I5b).

---

## 13. Riscos e limitações

| Risco / Limitação | Impacto | Mitigação planejada |
| --- | --- | --- |
| **Estilos inline de Radix UI / Recharts vs `style-src 'self'`** | Ferramentas como Radix Floating/Tooltip e Recharts aplicam atributos `style="..."` em runtime; `style-src 'self'` sem `'unsafe-inline'` pode quebrar posicionamento de tooltips/selects. | Manter `script-src 'self'` 100% estrito (sem `'unsafe-inline'`/`'unsafe-eval'`) e submeter `style-src` à decisão explícita (`D-I5B-03`), validando no navegador real. |
| **Compatibilidade de versões React 18/19 × Recharts × Tailwind 3/4** | Peer dependencies desalinhadas geram falhas de instalação ou warnings em runtime. | Resolver e verificar compatibilidade antes de fixar `package-lock.json` no Checkpoint 1; proibir `--force` cego. |
| **Compatibilidade de MKV/H.264 em navegadores (`A04`)** | Firefox não reproduz MKV nativamente; suporte no Chrome depende de codecs. | Exibir `compatibility_note` permanentemente e tratar `HTMLMediaElement.error` de forma clara; usar apenas mídia sintética genérica compatível nos testes. |
| **Ordenação do catálogo por nome UUID no backend** | `/api/v1/sessions` ordena por `entry.name` (UUID), não por `created_at` decrescente. | Não rotular a listagem como "mais recentes primeiro"; exibir ordem claramente ou permitir ordenação local apenas da página exibida com aviso explícito. |
| **Playwright com `/usr/bin/google-chrome` do sistema (`Q6`)** | Versão do Chrome instalado pode divergir da esperada pelo Playwright. | Avaliar `channel: "chrome"` / `executablePath` no Checkpoint 5; se incompatível, registrar bloqueio objetivo e solicitar decisão humana antes de baixar qualquer navegador. |
| **Build não versionado (`Q5`)** | Sem executar `npm --prefix frontend run build`, `frontend/dist/` não existe. | Backend continua funcional com fallback `INDEX_HTML` orientando o build manual; nunca compila em runtime. |
| **Limitação de execução/quota em agentes** | Launcher bloqueado nesta sessão; tentativa anterior do Codex ficou `INCOMPLETE` em `test_health`. | Checkpoints persistentes CP-0 a CP-5; nunca contornar falhas modificando testes; reiniciar sessão CLI quando necessário. |
| **Limitação herdada `I4B-06`** | `SessionStorage.read` sem limite próprio e janela residual entre leituras. | Preservada e exibida na página `About` diretamente de `/api/v1/about`. |

---

## 14. Decisões que exigem aprovação humana

| ID | Decisão pendente | Opções | Recomendação |
| --- | --- | --- | --- |
| **D-I5B-01** | Descoberta de `static_dir` na CLI `dashboard` | **(A)** Exigir `--static-dir <caminho>` explícito (padrão `None`, servindo `INDEX_HTML` quando omitido) · **(B)** Aceitar `--static-dir` e, quando omitido na CLI (não em `create_app`), usar automaticamente `<repo>/frontend/dist` se existir e for diretório válido sem symlinks. | **Opção B** na CLI (ergonomia de comando único `dashboard --root ...` mantendo `create_app(..., static_dir=None)` intacto para todos os testes Python) **ou Opção A** se preferir autorização explícita de todo diretório lido. |
| **D-I5B-02** | Modificações mínimas no backend do I5a (`dashboard_api.py`, `dashboard_server.py`, `cli.py`) | Autorizar a adição de `static_dir` confinado, rotas SPA allowlisted e CSP específica por rota nesses 3 arquivos (preservando `dashboard_service.py`, `dashboard_schemas.py` e todos os módulos I1–I4b intactos). | **Aprovar**, pois é estritamente necessária para same-origin SPA e já prevista na nota preventiva de [I5A_FINAL_AUDIT.md](I5A_FINAL_AUDIT.md#L146). |
| **D-I5B-03** | Diretiva `style-src` na CSP do HTML da SPA | **(A)** `style-src 'self' 'unsafe-inline'` (necessária para posicionamento dinâmico de Radix UI/Recharts) com `script-src 'self'` estrito · **(B)** `style-src 'self'` estrito (exigindo evitar componentes/gráficos que injetem `style="..."` inline). | **Opção A** (mantém `script-src 'self'` rigoroso, zero CDN/XSS por script e viabiliza shadcn/ui + Recharts sem gambiarras). |
| **D-I5B-04** | Combinação de major versions do ecossistema React/Tailwind/Recharts | Autorizar o implementador a fixar, no Checkpoint 1 após verificação real de `peerDependencies` em Node 22.18, a combinação estável sem conflitos (ex.: React 18.3 + Recharts 2.x + Tailwind 3.4/4 **ou** React 19 + Recharts 3.x + Tailwind 4). | **Aprovar seleção guiada por compatibilidade verificada no Checkpoint 1**, sem `--legacy-peer-deps` nem `--force`. |
| **D-I5B-05** | Autorização de instalação npm em `frontend/` e atualização de `.gitignore` | Autorizar `npm install` exclusivo em `frontend/node_modules/` (sem `npm -g`, sem alterar `requirements*.txt`) e adição das regras de ignorar `frontend/node_modules/`, `frontend/dist/`, caches e relatórios em `.gitignore`. | **Aprovar na autorização formal do I5b.** |
| **D-I5B-06** | Escopo do Playwright no I5b (`Q6`) | **(A)** Instalar `@playwright/test` em `frontend/` e testar primeiro com `/usr/bin/google-chrome` existente; se incompatível, parar e pedir autorização antes de baixar navegador · **(B)** Adiar Playwright para etapa dedicada pós-I5b. | **Opção A** (fiel a `Q6`). |
| **D-I5B-07** | `Cache-Control` nos assets `/assets/*` | **(A)** `no-store` em todas as rotas (uniformidade máxima) · **(B)** `public, max-age=31536000, immutable` apenas em `/assets/*` com hash de conteúdo do Vite, mantendo `no-store` em `index.html`, `/api/v1/*` e `/media`. | **Opção A (`no-store` global)** pela simplicidade local e ausência de risco de cache obsoleto em máquina de desenvolvimento. |
| **D-I5B-08** | Reconciliação da frase de commit pendente do I5a em `AGENTS.md`/`ROADMAP.md` | Atualizar a referência ao commit `c641e56` do I5a/I5a.1 na abertura do I5b. | **Aprovar** para manter coerência documental com o `HEAD` atual. |

---

## 15. Arquivos que precisariam ser criados ou modificados (na futura execução do I5b)

### Criados (escopo I5b)
- `docs/I5B_PLAN_draft.md` (este rascunho arquitetural) e, posteriormente, `docs/I5B_PLAN.md`, `docs/I5B_AUTHORIZATION.md`, `docs/I5B_IMPLEMENTATION_REPORT.md`.
- `frontend/` completo: `package.json`, `package-lock.json`, `tsconfig.json`, `vite.config.ts`, `vitest.config.ts`, `playwright.config.ts` (se Q6 ativo), `index.html`, `src/**` (API client, tipos, hooks, componentes `ui/`/`layout/`/`domain/`, 7 páginas/visões + `NotFoundPage`) e `tests/**` (fixtures sintéticas, unit, components, pages, e2e condicional).
- `tests/test_dashboard_static.py` (novos testes Python de integração same-origin, confinamento de `static_dir` e CSP por rota).

### Modificados (escopo mínimo e controlado)
- [src/neuropilot_local/dashboard_api.py](../src/neuropilot_local/dashboard_api.py): suporte opcional a `static_dir` confinado, rotas SPA allowlisted e CSP diferenciada por tipo de rota (preservando comportamento atual quando `static_dir=None`).
- [src/neuropilot_local/dashboard_server.py](../src/neuropilot_local/dashboard_server.py): repasse validado de `static_dir` opcional em `ServerConfig` / `DashboardServer`.
- [src/neuropilot_local/cli.py](../src/neuropilot_local/cli.py): opção `--static-dir` no subcomando `dashboard` (demais 7 comandos e importação localizada `A01` inalterados).
- [.gitignore](../.gitignore): exclusão de `/frontend/node_modules/`, `/frontend/dist/`, `/frontend/.vite/`, `/frontend/coverage/`, `/frontend/playwright-report/` e `/frontend/test-results/`.
- Documentos vigentes (`AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`, `docs/DEVELOPMENT_LOG.md`): somente na abertura/encerramento autorizados.

### Preservados integralmente (não modificar no I5b)
- [requirements.txt](../requirements.txt) e [requirements-dashboard.txt](../requirements-dashboard.txt).
- [src/neuropilot_local/__init__.py](../src/neuropilot_local/__init__.py) (versão `0.5.0` mantida durante todo o I5b; `0.6.0` somente no encerramento final do I5).
- [src/neuropilot_local/dashboard_service.py](../src/neuropilot_local/dashboard_service.py) e [src/neuropilot_local/dashboard_schemas.py](../src/neuropilot_local/dashboard_schemas.py).
- Todos os módulos protegidos I1–I4b (`config.py`, `errors.py`, `json_io.py`, `manifest.py`, `paths.py`, `quality.py`, `recorder.py`, `report.py`, `resources.py`, `session.py`, `storage.py`, `__main__.py`), `src/controller/`, `src/dataset/` e todos os 16 arquivos de testes Python existentes (921 casos).

---

> **Estado documental:** rascunho arquitetural original do I5b, preservado sem alterações nas recomendações `D-I5B-01` a `D-I5B-08`. Aguarda aprovação humana das decisões arquiteturais e posterior consolidação em `docs/I5B_PLAN.md`.
