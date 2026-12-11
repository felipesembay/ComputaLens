# NeuroPilot — Planejamento Arquitetural do I5: Dashboard Local (Rascunho Original)

- **Natureza deste documento:** proposta técnica exclusivamente de planejamento (rascunho arquitetural original; **não** constitui autorização de implementação; nenhum código, teste, dependência, arquivo de configuração ou commit foi alterado).
- **Separação de categorias:** a Seção 1 registra exclusivamente **evidências observadas**, **evidências fornecidas pelo usuário** e **verificações bloqueadas pelo launcher**; as Seções 2 a 15 são **propostas arquiteturais** sujeitas a decisão e autorização humana.

---

## 1. Baseline efetivamente verificada

### 1.1 Bloqueio ambiental do launcher (verificações não executadas)

A tentativa de executar `git rev-parse --short HEAD && git status --short` no sandbox falhou antes do spawn com o mesmo erro de binário obsoleto da sessão ativa da CLI:

```text
Command failed to run: fork/exec /home/felipe/.local/bin/agy.1796901864526454472.old: no such file or directory.
```

Em consequência, **não foram executados nem reproduzidos pelo arquiteto nesta sessão**: `git status --short`, `git diff --check`, `pytest` (727 testes), nem consultas ao ambiente (`node --version`, `npm --version`, importação de pacotes em `neuropilot/` ou disponibilidade de navegadores Playwright). Essas verificações permanecem **pendentes de confirmação em terminal funcional** antes da autorização de implementação do I5.

### 1.2 Evidências diretamente observadas por leitura de arquivos do repositório

- **Metadados Git locais (observados em `.git/`):**
  - `.git/HEAD`: `ref: refs/heads/main`.
  - `.git/refs/heads/main`: **`aac8c10e7858d75b8a78f9fe4b1c5c054516b57d`** (`commit: feat(reporting): implement offline report builder and hardening`, pai `49110fac82279043c294b74bd729c46617c1c5a7`, conforme `.git/logs/HEAD`, linha 8).
  - `.git/refs/remotes/origin/main`: **`aac8c10e7858d75b8a78f9fe4b1c5c054516b57d`** (referência local de acompanhamento igual a `HEAD`; sincronismo remoto efetivo não verificado sem `fetch` nem `git status`).
  - **Desvio documental observado:** os 6 documentos consolidados antes do commit ([AGENTS.md](../AGENTS.md#L7), [README.md](../README.md#L172), [ROADMAP.md](../ROADMAP.md#L138), [ARCHITECTURE.md](ARCHITECTURE.md#L155), [REQUIREMENTS.md](REQUIREMENTS.md#L68), [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md#L9)) ainda registram *"versionamento/commit aguarda aprovação humana"* para o I4b/I4b.1, embora o commit `aac8c10` já exista em `main`. Essa atualização documental deve ser incorporada na abertura do I5.
- **Estado do código e contratos existentes (observados):**
  - Versão atual: `0.5.0` em [__init__.py](../src/neuropilot_local/__init__.py#L3).
  - Contratos reutilizáveis disponíveis (módulos protegidos — **não modificar**):
    - [storage.py](../src/neuropilot_local/storage.py): `SessionStorage(root)` (`catalog()`, `read(session_id)`, `self.root`).
    - [paths.py](../src/neuropilot_local/paths.py): `normalize_root()`, `path_argument()`, `reject_symlinks()`, `validate_root()`.
    - [manifest.py](../src/neuropilot_local/manifest.py): `validate_session_id()`, `validate_manifest()`, schemas v1/v2/v3.
    - [report.py](../src/neuropilot_local/report.py): `REPORT_JSON`, `REPORT_MD`, `REPORT_SCHEMA`, `REPORT_KIND`, `MANIFEST_READ_LIMIT`, `ReportOptions`, `PAIR_STATES`, `METRIC_GROUPS`, `GROUP_REASON_KEYS`, `verify_report_pair()`, `sanitize_text()`, `render_markdown()`.
    - [quality.py](../src/neuropilot_local/quality.py): `QUALITY_FILE`, `QUALITY_SCHEMA`, `REPORT_KIND`, `analysis_digest()`.
    - [resources.py](../src/neuropilot_local/resources.py): `RESOURCES_FILE`, `RESOURCES_SCHEMA`, `UNITS`.
  - [requirements.txt](../requirements.txt): já lista `anyio==4.16.0`, `h11==0.16.0`, `httpx==0.29.0`, `Jinja2==3.1.6`, `pytest==9.2.0`, `tornado==6.6.2`, `psutil==7.2.2`, `mss==10.2.0`; **não lista** `fastapi`, `pydantic`, `uvicorn` nem `starlette`.
  - [.gitignore](../.gitignore): protege `/neuropilot/`, `/data/`, `/configs/local/`, `/dist/`, `*.mkv`, `*.mp4`, etc., mas **ainda não contém** regras para `node_modules/`, caches do Vite/Vitest ou relatórios/traces do Playwright.
- **Evidências fornecidas pelo usuário/histórico:** I0–I4b/I4b.1 encerrados tecnicamente (`APPROVED` em [I4B_FINAL_AUDIT.md](I4B_FINAL_AUDIT.md)), `727 passed in 4.48s`, `experimental_evaluation = not_evaluated`, dívidas opcionais de `I4B-06` aceitas sem alterar `storage.py`/`json_io.py`.

**Baseline definitiva proposta (condicionada à confirmação de `git status --short` limpo pelo operador):** commit `aac8c10e7858d75b8a78f9fe4b1c5c054516b57d`, branch `main`, versão `0.5.0`, `727` testes.

---

## 2. Objetivos e não objetivos

### Objetivos do I5 (alinhados a RF-04, RF-06, RF-09, RF-10, RF-11, RNF-05, RNF-06, CA-08)

1. Fornecer um **dashboard web local, 100% offline e estritamente somente leitura** para inspecionar uma raiz de sessões explicitamente autorizada (`--root <raiz>`).
2. Expor via API local tipada (I5a) e interface de observabilidade (I5b):
   - **Catálogo de sessões/arquivos** (incluindo entradas inválidas sinalizadas sem interromper a listagem);
   - **Relatórios técnicos consolidados** (`report.json`, estado do par via `verify_report_pair`, proveniência, informações ausentes, inconsistências e advertências);
   - **Integridade técnica** reproduzida (`integrity`, `completeness`, `conformance`, `reproducibility`, histogramas e estatísticas temporais de `quality.json`/`report.json`);
   - **Estatísticas computacionais consolidadas** (grupos separados: máquina global, árvore NeuroPilot, crescimento do vídeo, amostra final à parte) e **séries temporais descritivas** de `resources.jsonl` com preservação de lacunas (`null` ≠ `0`);
   - **Reprodução manual de arquivos multimídia compatíveis** (play, pause, seek via HTTP `Range` sem modificar, remuxar ou transcodificar o arquivo original);
   - **Metadados de versão, proveniência, limites de leitura e limitações do sistema**.
3. Manter separação rigorosa entre integridade técnica e avaliação experimental (`experimental_evaluation = "not_evaluated"`).

### Não objetivos (estritamente fora do escopo do I5)

- **Escrita ou disparo de pipelines pela UI:** sem iniciar/parar gravações, sem executar `analyze` ou `report` sob demanda, sem editar/deletar/reparar sessões ou artefatos (`POST`/`PUT`/`PATCH`/`DELETE` proibidos).
- **Transcodificação ou remux em tempo real:** sem invocar FFmpeg/FFprobe no servidor do dashboard.
- **Avaliação experimental (CA-01 a CA-09):** sem classificar critérios experimentais ou atribuir aprovação operacional.
- **Acesso remoto, multiusuário, nuvem ou banco de dados:** sem bind fora de loopback, sem autenticação complexa, sem SQLite/PostgreSQL, sem serviços distribuídos, sem CDNs, fontes externas ou telemetria.
- **Escopo proibido pelo MVP (`RES-01` a `RES-04`):** sem controle autônomo, coleta de comandos/joystick/teclado, simulação militar, pilotagem ou treinamento de modelos.
- **Alteração de módulos protegidos:** `storage.py`, `manifest.py`, `quality.py`, `resources.py`, `report.py`, `recorder.py`, `session.py`, `paths.py`, `json_io.py`, `config.py`, `errors.py` permanecem intactos.

---

## 3. Decisões arquiteturais propostas

| ID | Tema | Proposta arquitetural |
| --- | --- | --- |
| **D1** | Modo exclusivamente de leitura | A API aceita apenas `GET` e `HEAD` (demais métodos retornam `405`). O dashboard **nunca** escreve em `sessions_root`, nunca cria a raiz ausente, nunca adquire `recording_lock` em modo exclusivo e nunca gera `report.json` ou `quality.json` automaticamente; quando um artefato falta, a UI orienta o comando CLI correspondente. |
| **D2** | Fonte canônica e camada de projeção | `report.json` (validado em leitura limitada) é a fonte canônica de apresentação. Quando `report.json` está ausente/inválido, o backend projeta somente metadados seguros de `manifest.json` (allowlist sem `sessions_root`) e status de artefatos (`verify_report_pair`, presença/estado de `quality.json` e `resources.jsonl`) sem reimplementar a consolidação do I4b (ver Q3 na Seção 15). |
| **D3** | Séries temporais de recursos sob demanda | Estatísticas agregadas (`min`, `p5`–`p99`, `max`, `mean`, `stdev`) vêm **exclusivamente** de `report.json` (sem recálculo no frontend). Séries temporais por segundo para gráficos vêm de leitura em streaming limitada de `resources.jsonl` (reutilizando os limites de `ReportOptions` e allowlist `METRIC_GROUPS`), com redução determinística no servidor (`max_points` configurável, padrão `2.000`, preservando lacunas `null`) e somente quando o arquivo é estruturalmente válido. |
| **D4** | Reprodução manual por streaming HTTP `Range` | Endpoint `/api/v1/sessions/{session_id}/media` serve o artefato referenciado em `manifest.artifacts.video` com suporte completo a RFC 9110 (`Accept-Ranges: bytes`, `206 Partial Content`, `HEAD`, leitura em blocos de 64–256 KiB sem carregar o vídeo na RAM). Bloqueado para sessões ativas (`created`/`recording`/`stopping`). Sem FFmpeg/remux; incompatibilidade de contêiner (ex.: MKV em Firefox) é tratada explicitamente na UI. |
| **D5** | Confinamento e segurança HTTP em loopback | Bind restrito a loopback (`127.0.0.1` ou `::1`, padrão `127.0.0.1`, recusando `0.0.0.0` ou IPs externos). Validação estrita do header `Host` contra DNS rebinding; `Content-Security-Policy` restritiva bloqueando qualquer origem externa/CDN; sem CORS permissivo (`*`); `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`, `Cache-Control: no-store` nas rotas `/api/*`. |
| **D6** | Sanitização e privacidade ponta a ponta | Toda resposta JSON e toda mensagem de erro (incluindo `catalog()` de `SessionStorage` e exceções HTTP 4xx/5xx) passa por allowlist + `sanitize_text(..., private=...)`. `sessions_root` e caminhos absolutos do host nunca aparecem na API nem na UI. |
| **D7** | Empacotamento e distribuição local | Em uso local, o backend Python serve a SPA estática compilada (`src/neuropilot_local/web_static/` ou diretório de build configurado via `--static-dir`) na **mesma origem** (`http://127.0.0.1:<porta>`), exigindo um único comando CLI (`dashboard`) sem precisar manter Node.js rodando em produção local. Em desenvolvimento, Vite roda em `127.0.0.1` com proxy para `/api`. |
| **D8** | Preservação das limitações aceitas | `I4B-06` (`SessionStorage.read` sem limite próprio + janela TOCTOU + `_session_dir`) é herdado com a mesma mitigação de leitura prévia limitada (64 MiB), sem tocar em `storage.py`/`json_io.py`. |
| **D9** | Versionamento e comando CLI | Novo subcomando `dashboard --root <raiz> [--host 127.0.0.1] [--port 8765]` em [cli.py](../src/neuropilot_local/cli.py), execução em primeiro plano (sem daemon, sem abrir navegador automaticamente, `Ctrl+C`/`SIGTERM` encerra ordenadamente). Versão elevada para `0.6.0` no encerramento do I5. |

---

## 4. Comparação crítica de stacks

### 4.1 Avaliação individual das dependências candidatas

| Camada | Candidata | Avaliação crítica | Necessidade |
| --- | --- | --- | --- |
| **Backend** | **FastAPI** | Excelente ergonomia REST, roteamento tipado, OpenAPI automático, streaming `StreamingResponse`, integração nativa com `httpx`/`TestClient`. **Custo:** não está em `requirements.txt`; puxa `starlette` + `pydantic`. | **Moderada-alta** (justificável se o usuário autorizar instalação; stdlib/Tornado são alternativas sem instalação). |
| **Backend** | **Pydantic (v2)** | Validação declarativa forte dos contratos de saída/entrada da API e geração de JSON Schema/OpenAPI. **Custo:** pacote nativo (`pydantic-core` em Rust) novo no venv. | **Acoplada ao FastAPI** (não precisa ser instalada se backend for stdlib). |
| **Backend** | **Uvicorn** | Servidor ASGI leve, estável, encerramento gracioso em `SIGINT`/`SIGTERM`, suporta `--port 0` programaticamente; reutiliza `h11` já presente em `requirements.txt`. | **Necessária para FastAPI** (usar `uvicorn` puro, sem `[standard]` para evitar `uvloop`/`watchfiles` extras desnecessários). |
| **Frontend** | **React + TypeScript** | Alta produtividade para 6 telas ricas de observabilidade, estados complexos (loading/empty/error/inconsistent), tipagem alinhada aos schemas da API e amplo suporte de testes (RTL). **Custo:** exige Node.js/npm e build para gerar bundle estático offline. | **Alta** se o objetivo for uma UI profissional modular de 6 páginas (Seção 9). |
| **Frontend** | **Vite** | Build rápido, tree-shaking limpo, saída estática 100% autossuficiente (sem CDN), proxy local no dev e integração nativa com Vitest. | **Alta** caso React+TS seja adotado. |
| **Frontend** | **Tailwind CSS** | Design system consistente, suporte limpo a tema claro/escuro por tokens CSS e CSS final enxuto (somente classes usadas). Atenção: usar **apenas fontes do sistema** (nunca `@import` de Google Fonts). | **Moderada-alta** (reduz CSS ad-hoc e facilita consistência visual). |
| **Frontend** | **shadcn/ui** | Não é dependência runtime monolítica (componentes copiados no repositório), excelente acessibilidade via primitivos Radix UI. **Custo:** cada componente puxa pacotes `@radix-ui/react-*` + `lucide-react` + `clsx`/`tailwind-merge`. **Recomendação:** adotar **somente** os primitivos efetivamente usados (~5–8 componentes: `Card`, `Badge`, `Table`, `Tabs`, `Select`, `Tooltip`, `Button`, `Alert`), nunca instalar catálogo completo. | **Moderada** (evita reinventar acessibilidade de Tabs/Select/Tooltip). |
| **Frontend** | **Recharts** | Biblioteca declarativa consolidada para gráficos de linha/área/barra em React, suporta `connectNulls={false}` (essencial para `null` ≠ `0`) e tooltips customizados. **Custo:** bundle médio (~150–250 kB minificado) e atenção à versão compatível com React 18/19. Alternativa mais leve: SVG declarativo próprio para histogramas simples + Recharts apenas para séries temporais. | **Moderada** (bom equilíbrio para gráficos de recursos e histograma temporal). |
| **Testes** | **pytest** (+ `httpx`) | **Já presentes** em `requirements.txt` (`pytest==9.2.0`, `httpx==0.29.0`). Preserva a suíte de 727 testes sem conflitos. | **Obrigatória** (zero instalação). |
| **Testes** | **Vitest + React Testing Library** | Rápidos, rodam offline em Node (`jsdom`/`happy-dom`), ideais para componentes, navegação, estados de erro/vazio e acessibilidade (junto com `vitest-axe`/`jest-axe`). | **Alta** caso React+TS seja adotado. |
| **Testes** | **Playwright** | Padrão-ouro para E2E real (incluindo `<video>`, headers CSP, Range requests e temas em navegador real). **Custo:** requer binário Chromium (~150–300 MB) baixado ou pré-existente; mais lento e pesado que Vitest. | **Opcional/condicionada** à disponibilidade offline de Chromium e aprovação explícita de instalação. |

### 4.2 Comparação de abordagens arquiteturais

| Critério | Opção A — Stack candidata (FastAPI + React/TS/Vite/Tailwind/shadcn seletivo/Recharts) | Opção B — Python-only enxuta (stdlib `ThreadingHTTPServer` ou Tornado + HTML/CSS/JS vanilla + SVG) | Opção C — Híbrida leve (stdlib/FastAPI minimalista + React/TS/Vite/Tailwind sem shadcn/Recharts pesados) |
| --- | --- | --- | --- |
| **Novas dependências Python** | 3–4 diretas (`fastapi`, `pydantic`, `uvicorn`; `httpx`/`anyio`/`h11` já existem) | **0** (`http.server` stdlib ou `tornado`/`Jinja2` já em `requirements.txt`) | 0 (stdlib) ou 3 (FastAPI) |
| **Toolchain Node.js / `node_modules`** | Sim (build + testes TS/React; ~100–250 MB em `node_modules`, fora do Git) | **Não** (zero Node.js, zero passo de build) | Sim (build mais leve, ~60–120 MB) |
| **Qualidade de UI/UX e A11y (6 telas)** | **Muito alta** (Radix/shadcn + tokens + gráficos interativos) | Moderada (muito trabalho manual para acessibilidade, filtros e gráficos interativos) | Alta (mais código manual em Tabs/Select/gráficos) |
| **Manutenção longo prazo** | Alta (contratos tipados OpenAPI/TS, testes de componente estruturados), porém 2 runtimes | Simples em infra, mas JS vanilla sem tipos escala mal em 6 telas | Equilibrada, porém reinventa componentes acessíveis |
| **Consumo de recursos em runtime local** | Baixo (~40–70 MB RAM no Uvicorn; SPA estática no navegador; Node não roda em runtime) | Mínimo (~25–40 MB RAM) | Baixo (~35–65 MB RAM) |
| **Operação 100% offline** | **Sim** após build local (bundle estático servido pelo backend, sem CDN/fontes externas) | **Sim** nativamente | **Sim** após build local |
| **Aderência a `RNF-06`** | Aceitável (sem BD nem serviços distribuídos; aumento controlado de toolchain de build) | Máxima | Boa |

**Recomendação arquitetural:** **Opção A com escopo enxuto** — adotar **FastAPI + Pydantic v2 + Uvicorn** no I5a e **React + TypeScript + Vite + Tailwind CSS + subconjunto mínimo de shadcn/ui + Recharts** no I5b, **condicionada** à aprovação humana para instalar as dependências Python/Node e à confirmação de que Node.js/npm estão disponíveis no ambiente. Caso o operador prefira **zero novas dependências / zero Node.js**, a **Opção B** (stdlib `ThreadingHTTPServer` + frontend estático vanilla modular + SVG) atende integralmente aos requisitos funcionais com menor sofisticação visual. (Ver Decisão Q1 na Seção 15.)

---

## 5. Divisão proposta: I5a, I5b, Hardening e Encerramento `0.6.0`

| Subincremento | Escopo | Vantagens | Desvantagens | Dependências | Critérios de encerramento |
| --- | --- | --- | --- | --- | --- |
| **I5a — Backend local de consulta** | Serviço de leitura somente-leitura (`dashboard_service.py`), API REST `/api/v1/*` (`dashboard_api.py`), servidor loopback (`dashboard_server.py`), streaming `Range`, subcomando CLI `dashboard`, segurança HTTP (Host/CSP/sanitização), testes `pytest` unitários, de contrato, segurança, privacidade e ausência de efeitos colaterais. | Testável 100% em Python/pytest sem Node.js; estabiliza contratos JSON/OpenAPI antes da UI; auditoria independente focada em segurança de arquivos, limites e privacidade. | Sem interface visual ainda (apenas JSON/OpenAPI e fallback mínimo de página informativa se o bundle estático não existir). | Aprovação humana do plano e (na Opção A) instalação autorizada de `fastapi`, `pydantic`, `uvicorn`. | 727 testes anteriores preservados + nova suíte backend aprovada com `-W error`; `git diff --check` limpo; zero alterações em módulos protegidos; auditoria independente I5a `APPROVED`. |
| **I5b — Frontend e UI/UX** | Aplicação SPA em `frontend/` (React/TS/Vite/Tailwind/shadcn seletivo/Recharts), 6 páginas (`Overview`, `Files`, `Integrity`, `Resources`, `Playback`, `About`), tema claro/escuro, acessibilidade, build estático offline integrado ao servidor do I5a, testes Vitest/RTL/a11y e E2E sintético (Playwright se aprovado). | Contratos da API já congelados e auditados; desenvolvimento e testes de UI desacoplados; revisão visual e de acessibilidade dedicada. | Introduz etapa de build estático e gestão de `frontend/` + `.gitignore`. | I5a aprovado; Node.js/npm confirmados; aprovação humana das dependências frontend (e Playwright, se adotado). | Build offline sem erros e sem requisições externas; suíte Vitest/RTL (+ E2E se aprovado) verde; 727+ testes Python verdes; testes de privacidade e `not_evaluated` na UI; auditoria independente I5b `APPROVED`. |
| **Hardening (`I5a.1` / `I5b.1`, condicional)** | Somente se as auditorias independentes emitirem `APPROVED WITH MINOR CHANGES` ou `CHANGES REQUIRED`. | Evita rodadas burocráticas desnecessárias quando a entrega já nasce aderente. | Nenhum risco desde que o relatório de auditoria seja persistido integralmente antes de qualquer correção (`AGENTS.md`). | Relatório de auditoria persistido em `docs/I5A_AUDIT.md` ou `docs/I5B_AUDIT.md`. | Todos os achados bloqueadores resolvidos e reauditados como `APPROVED`. |
| **Encerramento documental e versão `0.6.0`** | Elevação `__version__ = "0.6.0"`, atualização dos 6 documentos vigentes (incluindo correção do status de versionamento do I4b em `aac8c10`), verificação final e preparo para commit humano. | Mantém rastreabilidade por fase e evita versão intermediária quebrada. | Pequena janela entre I5a e I5b ainda em `0.5.0` (ou `0.6.0` reservado ao encerramento completo do I5). | I5a e I5b aprovados. | Documentação coerente, suítes completas verdes, aprovação humana para commit. |

---

## 6. Arquitetura de componentes

```text
+-------------------------------------------------------------------------+
| Navegador Local (127.0.0.1) — CSP: default-src 'self' (zero CDN/externo)|
|  SPA Estática (I5b: React + TS + Tailwind + Recharts + <video> nativo)  |
|   Pages: Overview | Files | Integrity | Resources | Playback | About    |
+------------------------------------+------------------------------------+
                                     | HTTP GET / HEAD (mesma origem)
                                     | /api/v1/*  &  /* (assets estáticos)
+------------------------------------v------------------------------------+
| Backend Local Loopback (I5a: 127.0.0.1 / ::1 — FastAPI + Uvicorn)       |
|  +-------------------------------------------------------------------+  |
|  | Middleware de Segurança HTTP                                      |  |
|  |  - Somente GET/HEAD (405 nos demais)                              |  |
|  |  - Validação estrita do header Host (anti DNS rebinding)          |  |
|  |  - Headers: CSP, nosniff, no-referrer, DENY, no-store (/api/*)    |  |
|  +-------------------------------------------------------------------+  |
|  | Camada HTTP / Contratos Tipados (dashboard_api.py + schemas)      |  |
|  |  - Erros sanitizados (sem paths do host nem stacktraces)          |  |
|  |  - Streaming HTTP 206 Range para mídia (blocos 64-256 KiB)        |  |
|  +-------------------------------------------------------------------+  |
|  | Camada de Consulta Somente-Leitura (dashboard_service.py)         |  |
|  |  - Confinamento por normalize_root + validate_session_id          |  |
|  |  - Leitura limitada (O_NOFOLLOW | O_NONBLOCK + S_ISREG)           |  |
|  |  - Reuso direto: SessionStorage, verify_report_pair, sanitize_text|  |
|  |  - Downsampling determinístico de resources.jsonl (null preserv.) |  |
|  +-------------------------------------------------------------------+  |
+------------------------------------+------------------------------------+
                                     | Somente leitura (nunca escreve)
+------------------------------------v------------------------------------+
| Sistema de Arquivos Local (apenas --root autorizado)                    |
|  <session_id>/ manifest.json | quality.json | resources.jsonl |         |
|                report.json | report.md | recording.mkv                  |
+-------------------------------------------------------------------------+
```

### Regra de ouro contra duplicação de regras de negócio

- **Estatísticas descritivas, vereditos de integridade, inconsistências e `report_digest`:** nunca recalculados pelo backend do dashboard nem pelo frontend; consumidos diretamente de `report.json` (com verificação de integridade do documento/digest já definida no I4b).
- **Confinamento de sessão, validação de manifesto e estado do par de relatórios:** delegados às funções existentes em `storage.py`, `paths.py`, `manifest.py` e `report.py`.
- **Inicialização/encerramento local:** subcomando `cli.py dashboard` valida `--root` (sem criar a pasta), valida `--host` (apenas loopback), valida `--port` (`0` ou `1024..65535`, ou `1..65535` sem privilegiadas), sobe o servidor em primeiro plano e encerra limpo em `SIGINT`/`SIGTERM`.

---

## 7. Contratos genéricos de apresentação (API REST `/api/v1`)

Todas as rotas aceitam exclusivamente `GET` e `HEAD`. Todas as respostas incluem metadados explícitos de esquema e mantêm `experimental_evaluation: "not_evaluated"`.

| Endpoint | Finalidade | Observações de contrato e segurança |
| --- | --- | --- |
| `GET /api/v1/health` | Saúde do servidor local | Retorna `{"status": "ok", "read_only": true, "version": "0.6.0", "experimental_evaluation": "not_evaluated"}`. Sem caminhos do host. |
| `GET /api/v1/about` | Versões, limites e limitações | Versão da aplicação, Python, schemas suportados (`manifest` v1–v3, `quality` v1, `resources` v1, `report` v1), limites de leitura (`ReportOptions`), `read_only: true`, `experimental_evaluation: "not_evaluated"`, lista fixa de advertências/limitações. |
| `GET /api/v1/overview` | Agregado para página Overview | Contagens por estado de sessão (`completed`, `failed`, `interrupted`, `created`, `recording`, `stopping`, `invalid`), disponibilidade de `report.json`/`quality.json`/`resources.jsonl`, contagem de inconsistências e distribuição de vereditos técnicos (`passed`/`failed`/`inconclusive`/`absent`) **explicitamente rotulados como integridade técnica, não CA-***. |
| `GET /api/v1/sessions` | Catálogo de sessões (página Files) | Parâmetros opcionais: `state`, `report_status`, `search` (prefixo UUID), `limit` (padrão 100, máx. 500), `offset`. Inclui entradas inválidas (`status: "invalid"`, erro sanitizado). Nunca retorna `sessions_root`. |
| `GET /api/v1/sessions/{session_id}` | Detalhe consolidado de uma sessão | Valida UUID v4 (`400` se inválido; `404` se ausente). Retorna: projeção allowlisted do manifesto (sem `sessions_root`), `report_pair` (`verify_report_pair`: 7 estados), disponibilidade de artefatos (`manifest`, `quality`, `resources`, `video`), corpo `report` de `report.json` (ou `null` com motivo se ausente/inválido), `media_info` (nome do artefato, bytes, codec/dimensões/duração se conhecidos, MIME, `playable_allowed: bool` + motivo se bloqueado). |
| `GET /api/v1/sessions/{session_id}/report/markdown` | Texto de `report.md` (opcional) | Retorna `text/markdown; charset=utf-8` somente quando `report_pair.status == "consistent"` (ou `409` com status do par se `mismatch`/`invalid_markdown`, `404` se ausente), sem servir links simbólicos nem arquivos acima de `max_previous_report_bytes`. |
| `GET /api/v1/sessions/{session_id}/resources/series` | Séries temporais para gráficos (página Resources) | Parâmetros: `metrics` (opcional, filtrado por `METRIC_GROUPS`), `max_points` (padrão `2000`, máx. `5000`). Lê `resources.jsonl` em streaming com limites de `ReportOptions`. Retorna `status` (`available`, `absent`, `invalid`, `unknown_schema`, `inconsistent`, `missing_referenced`), `downsampled: bool`, `total_ticks`, `returned_points`, `groups` (`host_global`, `neuropilot_tree`, `video_growth`), séries com `{elapsed_s, value}` (`value: number | null`), `units` e `final_sample` separado. Nunca transforma `null` em `0`. |
| `GET / HEAD /api/v1/sessions/{session_id}/media` | Reprodução manual (página Playback) | Requer sessão em estado final (`completed`/`failed`/`interrupted`; retorna `409` se `created`/`recording`/`stopping`), artefato `manifest.artifacts.video` confinado, regular, sem symlink. Suporta `Range: bytes=...` (`206 Partial Content`, `416 Range Not Satisfiable`), `Accept-Ranges: bytes`, `Content-Disposition: inline`, streaming por chunks. |

### Envelope de erro padronizado (sempre sanitizado)

```json
{
  "error": {
    "code": "session_not_found | invalid_session_id | artifact_unreadable | read_limit_exceeded | security_violation | session_active | range_not_satisfiable | method_not_allowed",
    "message": "Mensagem clara e sanitizada, sem caminhos absolutos do host nem credenciais."
  }
}
```

### Compatibilidade de schemas existentes

- **Manifesto v1 (`created`):** aceito na listagem e detalhe; gravação, qualidade, recursos e mídia exibidos como ausentes com motivo administrativo.
- **Manifesto v2:** aceito; qualidade e mídia disponíveis se encerrada; recursos/storage observados marcados como ausentes (v2 sem monitoramento).
- **Manifesto v3:** suporte completo a configuração (allowlist), monitoramento, guarda de armazenamento, orçamento, qualidade, recursos e relatório.
- **Schemas desconhecidos / arquivos corrompidos:** nunca derrubam o catálogo nem o servidor; retornam status explícito (`invalid`, `unknown_schema`, `digest_mismatch`, `inconsistent`) sem promover dados.

---

## 8. Estrutura de diretórios proposta

Preserva integralmente `src/controller/`, `src/dataset/` (vazios), `requirements.txt` original (ou política acordada na Decisão Q2) e todos os módulos existentes em `src/neuropilot_local/`:

```text
src/neuropilot_local/
├── __init__.py               # 0.5.0 → 0.6.0 no encerramento do I5
├── cli.py                    # + subcomando `dashboard` (demais intactos)
├── dashboard_service.py      # [NOVO - I5a] leitura confinada, projeções, séries, media Range
├── dashboard_schemas.py      # [NOVO - I5a] contratos tipados de resposta (Pydantic ou dataclasses)
├── dashboard_api.py          # [NOVO - I5a] app HTTP/FastAPI, middlewares Host/CSP/GET-only
├── dashboard_server.py       # [NOVO - I5a] ciclo de vida Uvicorn/loopback e encerramento gracioso
├── web_static/               # [NOVO - I5b] artefatos de build estático offline (ou dist configurável)
└── (módulos existentes protegidos e inalterados)

frontend/                     # [NOVO - I5b, na Opção A/C]
├── package.json
├── package-lock.json
├── tsconfig.json
├── vite.config.ts
├── vitest.config.ts
├── index.html                # Sem fontes externas, sem CDN
├── src/
│   ├── main.tsx
│   ├── App.tsx
│   ├── api/                  # Cliente fetch mesma-origem + tipos espelhados da API
│   ├── components/           # Primitivos acessíveis, badges de estado, banner not_evaluated
│   ├── pages/
│   │   ├── OverviewPage.tsx
│   │   ├── FilesPage.tsx
│   │   ├── IntegrityPage.tsx
│   │   ├── ResourcesPage.tsx
│   │   ├── PlaybackPage.tsx
│   │   └── AboutPage.tsx
│   ├── hooks/                # Tema claro/escuro, fetch com cancelamento (AbortController)
│   └── styles/               # Tokens CSS (dark/light), fontes do sistema
└── tests/                    # Vitest + RTL + a11y (+ e2e/ se Playwright aprovado)

tests/
├── (testes existentes intactos — 727 casos preservados)
├── test_dashboard_service.py # [NOVO - I5a]
├── test_dashboard_api.py     # [NOVO - I5a]
└── test_dashboard_cli.py     # [NOVO - I5a]
```

**Ajustes planejados em [.gitignore](../.gitignore) (na autorização do I5b):** acrescentar `/frontend/node_modules/`, `/frontend/dist/`, `/frontend/.vite/`, `/frontend/coverage/`, `/frontend/playwright-report/` e `/frontend/test-results/` (definindo na Decisão Q5 se o bundle estático compilado será gerado sob demanda ou versionado).

---

## 9. Planejamento de UI/UX (Observabilidade Local)

### 9.1 Design System e Princípios Visuais

- **Estética:** ferramenta técnica de observabilidade local (alta densidade informacional legível, tipografia tabular `font-variant-numeric: tabular-nums` para números/bytes/timestamps/digests, fonte monospace do sistema para UUIDs e SHA-256).
- **Temas claro e escuro:** tokens semânticos CSS (`--bg`, `--surface`, `--border`, `--text`, `--muted`, `--status-passed`, `--status-failed`, `--status-inconclusive`, `--status-absent`), respeitando `prefers-color-scheme` com alternador manual acessível.
- **Navegação e layout:** barra lateral fixa colapsável (drawer acessível em telas estreitas), cabeçalho superior com seletor rápido de sessão ativa, indicador fixo **`Somente leitura · Localhost`** e selo permanente **`Avaliação experimental: not_evaluated`**.
- **Acessibilidade (WCAG 2.1 AA):** contraste ≥ 4,5:1, foco visível em todos os controles interativos, link "Pular para o conteúdo", navegação integral por teclado, landmarks semânticos (`<header>`, `<nav>`, `<main>`), `aria-live="polite"` para carregamento/erros, `aria-sort` em tabelas e alternativa tabular acessível para todo gráfico (nenhuma informação transmitida apenas por cor).
- **Estados obrigatórios em todas as páginas:** carregamento (skeletons sem layout shift), vazio (ex.: catálogo vazio ou sessão v1 sem gravação), indisponível/ausente (motivo explícito + comando CLI sugerido, sem inventar números), inconsistente (alerta destacado com códigos de `inconsistencies`), erro de comunicação/API (botão "Tentar novamente" e mensagem sanitizada).

### 9.2 Arquitetura das 6 páginas candidatas

1. **Overview (`/`)**
   - Cartões de resumo do catálogo local (total de sessões, válidas vs inválidas, sessões com `report.json` consistente, sessões com inconsistências).
   - Distribuição dos vereditos técnicos de `quality.json` (`passed` / `failed` / `inconclusive` / ausente) com legenda explícita: *"Vereditos técnicos de integridade de vídeo — não representam aprovação de critérios CA-*"*.
   - Tabela de sessões recentes com link direto para Integrity, Resources e Playback.
2. **Files (`/files`)**
   - Catálogo completo pesquisável por UUID e filtrável por estado (`completed`, `failed`, `interrupted`, `created`, `recording`, `stopping`, `invalid`) e estado do relatório (`consistent`, `mismatch`, `absent`, etc.).
   - Exibição de entradas inválidas na própria tabela com selo `invalid` e diagnóstico sanitizado (RF-04).
   - Painel lateral/expansível de proveniência da sessão selecionada: versão do manifesto, SHA-256 (identificação de conteúdo), tamanho em bytes, estado de cada artefato e tabela de `missing_information` / `inconsistencies`.
3. **Integrity (`/integrity/:sessionId?`)**
   - Reprodução fiel e sem reinterpretação dos quatro blocos de `quality.json` (via `report.json`): **Integridade**, **Completude**, **Conformidade** (tabela por item: codec, resolução, duração, esperado vs observado, tolerância) e **Reprodutibilidade** (`previous_digest`, `source_changed`).
   - Métricas de contêiner, stream de vídeo, pacotes (ordem de arquivo, `dts_missing` sinalizado como informativo) separados de quadros decodificados (ordem de apresentação).
   - Histograma de intervalos de apresentação (`<0.5T`, `0.5T–1.5T`, `1.5T–2.5T`, `≥2.5T`) e tabela estatística (`min`, `p5`, `p50`, `p95`, `p99`, `max`, `mean`, `stdev`) acompanhados das notas epistêmicas originais (lacunas descritas, nunca classificadas como descarte/duplicação).
4. **Resources (`/resources/:sessionId?`)**
   - Três seções visualmente separadas (nunca misturadas no mesmo gráfico sem distinção): **Máquina (global — inclui outros processos)**, **Árvore NeuroPilot (FFmpeg incluído)** e **Crescimento do vídeo**.
   - Cartões de amostragem (`status`, `expected_samples`, `written_samples`, `missed`, `temporal_coverage`, `collector_errors`) e bloco de **Armazenamento** (`configured` vs `observed`, `storage_guard`, `budget`).
   - Tabela estatística completa por métrica com **unidade**, **válidas**, **ausentes**, **disponibilidade**, **cobertura efetiva**, `min`/`p50`/`p95`/`max` e **motivos de ausência**. Valores `null` exibidos como `— (indisponível)` com tooltip do motivo — **nunca `0`**.
   - Gráficos de série temporal (Recharts) com `connectNulls={false}` (lacunas visíveis), indicador de downsampling quando ativo, e cartão separado para **`final_sample` (fora das estatísticas)**.
5. **Playback (`/playback/:sessionId?`)**
   - Player HTML5 `<video controls preload="metadata">` consumindo `/api/v1/sessions/{id}/media` via HTTP `Range` (play, pause, seek, taxa de reprodução, visualização de tempo atual/duração).
   - Bloqueio explícito para sessões ativas ou sem artefato de vídeo.
   - Painel lateral somente leitura com metadados do vídeo (codec, resolução, duração, tamanho, SHA-256 se disponível) e diagnóstico explícito caso o navegador não suporte o contêiner (ex.: MKV em Firefox), sem alterar a origem nem sugerir upload.
6. **About (`/about`)**
   - Versão da aplicação (`0.6.0`), Python, versões de schemas suportados, limites de leitura vigentes, modo estritamente local/offline/read-only, resumo das advertências fixas do Report Builder, dívidas técnicas conhecidas (incluindo `I4B-06` e ausência de transação conjunta de relatórios) e declaração explícita de `experimental_evaluation = not_evaluated`.

---

## 10. Estratégia de testes (RED → GREEN → REFACTOR)

Sem inventar metas numéricas de quantidade de testes nem medições de desempenho; cada categoria tem critério objetivo de verificação:

1. **Preservação da baseline (obrigatório em I5a e I5b):**
   - Os **727 testes Python existentes** continuam executando e passando integralmente com `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider`, sem alteração em nenhum teste anterior.
   - Todos os novos testes Python mantêm as barreiras `autouse` contra `subprocess.run`, `shutil.which`, `shutil.disk_usage`, `psutil` e `mss`/`mss.exception`, e usam exclusivamente fixtures sintéticas em `tmp_path`.
2. **Testes unitários e de contrato do backend (I5a — `pytest` + `httpx`):**
   - Catálogo com sessões v1, v2, v3 (finais e ativas), sessões com `manifest.json` corrompido e raiz inexistente (sem criar diretório).
   - Projeções com `report.json` presente/válido, ausente, inválido, `mismatch` e `missing_markdown`.
   - Séries temporais de `resources.jsonl`: preservação de `null` (nunca convertido em `0`), separação de `final_sample`, exclusão de métricas fora da allowlist, downsampling determinístico e limites de leitura (`max_resources_bytes`, `max_resources_lines`, `max_line_bytes`).
   - Streaming de mídia: `200`, `HEAD`, `206 Partial Content` (início, meio, fim, sufixo), `416` fora de faixa, recusa `409` em sessão ativa, recusa de symlink/FIFO/diretório.
3. **Testes de segurança, privacidade e ausência de efeitos colaterais (I5a):**
   - Recusa de bind não-loopback (`0.0.0.0`, IP externo).
   - Recusa de `Host` inválido (DNS rebinding), recusa `405` em `POST`/`PUT`/`PATCH`/`DELETE`.
   - Presença obrigatória dos headers `Content-Security-Policy` (sem origens externas), `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`, `Cache-Control: no-store`.
   - Path traversal (`../`, URL-encoded `%2e%2e`, UUID inválido), links simbólicos (incluindo `link/../link`) e FIFOs em `manifest.json`, `report.json`, `resources.jsonl` e `recording.mkv`.
   - Segredos fictícios e caminhos privados do host (`tmp_path`, `/home/alice`, `~/`, `Bearer`, `token=`, `AKIA*`) nunca aparecem em nenhuma resposta JSON, header ou erro HTTP.
   - Snapshot de conteúdo e `mtime_ns` de todos os arquivos da sessão idêntico antes e depois de exercitar **todos** os endpoints (incluindo `media` e `series`).
4. **Testes de frontend (I5b — Vitest + React Testing Library + a11y):**
   - Renderização e estados (loading, vazio, erro, inconsistente, indisponível) em todas as 6 páginas com payloads sintéticos mockados.
   - Verificação explícita de que `null` nunca renderiza `0`, que `experimental_evaluation = not_evaluated` permanece visível e que `passed` técnico não é rotulado como aprovação experimental.
   - Navegação entre as 6 rotas, filtros do catálogo, alternância de tema claro/escuro e tratamento de erro de reprodução de vídeo (`MEDIA_ERR_SRC_NOT_SUPPORTED`).
   - Verificações automatizadas de acessibilidade (`axe`/roles/labels/landmarks/foco por teclado).
5. **Testes de integração local e E2E com fixtures sintéticas (I5a / I5b):**
   - I5a: servidor real em loopback `127.0.0.1` com `--port 0` contra `tmp_path` sintético, validando ciclo de vida CLI (`dashboard`) e encerramento gracioso em `SIGINT`/`SIGTERM`.
   - I5b (se Playwright aprovado): navegação E2E real no Chromium contra o backend real em `127.0.0.1:<porta>` sobre `tmp_path` sintético, interceptando e falhando o teste em **qualquer requisição de rede fora de `127.0.0.1`**, validando todas as 6 páginas, busca no player sobre vídeo sintético minúsculo (sem FFmpeg em runtime de teste) e ausência de modificações no diretório da sessão.

---

## 11. Critérios de aceitação verificáveis do I5

1. **Loopback e offline (`CA-08`):** servidor aceita apenas `127.0.0.1`/`::1`, bloqueia `Host` não-loopback, envia CSP `default-src 'self'` e gera zero requisições externas no navegador.
2. **Somente leitura integral (`RF-06`, `CA-09`):** exercitar todas as rotas HTTP e telas do dashboard não cria, altera nem remove nenhum byte em `sessions_root` (nem cria `sessions_root` ausente).
3. **Privacidade (`CA-08`, `RNF-05`):** `sessions_root`, caminhos absolutos do host e segredos fictícios inseridos nas fixtures nunca aparecem em respostas da API, erros HTTP ou DOM renderizado.
4. **Fidelidade epistêmica (`RF-09`, `RES-09`):** `experimental_evaluation` é sempre exibido como `not_evaluated`; valores `null` nunca viram `0`; métricas globais, da árvore NeuroPilot e amostra final permanecem separadas; artefatos ausentes/inválidos/inconsistentes nunca promovem dados não confiáveis.
5. **Catálogo e reprodução (`RF-04`, `RF-06`, `RF-11`):** sessões inválidas são listadas sem quebrar o catálogo; vídeos compatíveis de sessões encerradas suportam play/pause/seek via HTTP `206 Range`; formatos não suportados pelo navegador exibem diagnóstico claro sem modificar o arquivo.
6. **Preservação e qualidade (`RNF-06`, `RNF-08`):** 727 testes anteriores preservados e aprovados com `-W error`; módulos protegidos inalterados; novos testes backend/frontend aprovados via RED → GREEN → REFACTOR; `git diff --check` limpo; auditoria independente `APPROVED`.

---

## 12. Riscos e limitações

| Risco / Limitação | Impacto | Mitigação planejada |
| --- | --- | --- |
| **Compatibilidade de `.mkv` (H.264) em navegadores** | Firefox não reproduz Matroska nativamente no `<video>`; Chromium geralmente reproduz H.264-in-MKV, mas pode variar conforme MIME (`video/x-matroska` vs `video/webm`). | Streaming fiel sem alterar/remuxar o arquivo; detecção de erro `HTMLMediaElement` na página Playback com orientação clara (usar Chromium ou reprodutor local compatível). |
| **Instalação de novas dependências e Node.js offline** | `fastapi`, `pydantic`, `uvicorn` não estão em `requirements.txt`, e a disponibilidade de Node.js/npm/Chromium não pôde ser checada devido ao bloqueio do launcher. | Confirmar pré-requisitos no terminal do operador antes de autorizar; exigir autorização explícita para cada grupo de dependências; manter Opção B (zero Node) como alternativa viável. |
| **Séries longas em `resources.jsonl` (até 200.000 linhas)** | Renderizar 200k pontos diretamente no DOM/SVG do Recharts travaria o navegador. | Leitura em streaming limitada no backend + downsampling determinístico no servidor (`max_points <= 5.000`, preservando lacunas `null`) com sinalização explícita na UI. |
| **Sessões sem `report.json` gerado** | O dashboard não executa o Report Builder automaticamente (estritamente read-only). | Exibir resumo seguro do manifesto + status dos artefatos e instruir explicitamente o comando CLI `report --root ... <session_id>`. |
| **Sessões em gravação ativa (`recording`/`stopping`)** | Leitura concorrente do `.mkv` ou `resources.jsonl` em escrita poderia expor dados parciais. | Bloquear streaming de mídia (`409`) e sinalizar claramente estado ativo na UI sem adquirir lock exclusivo que bloqueie o gravador. |
| **Resíduo herdado de `I4B-06`** | `SessionStorage.read` continua sem limite próprio (módulo protegido). | Aplicar o mesmo padrão de leitura limitada prévia de 64 MiB (sem tocar em `storage.py`/`json_io.py`) e manter a limitação documentada na página `About`. |
| **Bloqueio do launcher na sessão atual** | Impediu verificar `git status` e ambiente neste planejamento. | Reiniciar a sessão da CLI `agy` (1.5.28) ou confirmar os comandos no terminal do operador antes de iniciar o I5a. |

---

## 13. Dependências propostas (nenhuma instalada nesta etapa)

### Já disponíveis em [requirements.txt](../requirements.txt) (sem instalação)
- `pytest==9.2.0`, `httpx==0.29.0`, `anyio==4.16.0`, `h11==0.16.0`, `typing_extensions==4.16.0` (e `Jinja2==3.1.6` / `tornado==6.6.2` caso se opte pela Opção B).

### Propostas para autorização humana — I5a (Backend, Opção A)
- `fastapi` (roteamento REST e OpenAPI)
- `pydantic` (validação tipada dos schemas de API)
- `uvicorn` (servidor ASGI local em loopback, pacote base sem extras desnecessários)

*(Na Opção B, **zero** novas dependências Python são necessárias.)*

### Propostas para autorização humana — I5b (Frontend, Opção A)
- **Build/runtime SPA (somente em `frontend/package.json`, compilado para assets estáticos):** `react`, `react-dom`, `react-router-dom` (ou roteador leve), `typescript`, `vite`, `@vitejs/plugin-react`, `tailwindcss`, `@tailwindcss/postcss` (ou plugin Vite), `recharts`, `lucide-react`, `clsx`, `tailwind-merge` e apenas os primitivos `@radix-ui/react-*` usados pelos componentes copiados do shadcn/ui.
- **Testes frontend (`devDependencies`):** `vitest`, `jsdom`, `@testing-library/react`, `@testing-library/user-event`, `@testing-library/jest-dom`, `vitest-axe` (ou `jest-axe`).
- **E2E (opcional, sujeito à Decisão Q6):** `@playwright/test` + navegador Chromium local.

---

## 14. Ordem de implementação recomendada

1. **Etapa 0 — Pré-requisitos e Autorização formal:**
   - Operador confirma no terminal: `git status --short`, `git rev-parse --short HEAD`, `pytest` (`727 passed`), e (para Opção A) `node --version` e `npm --version`.
   - Operador decide Q1–Q8 (Seção 15) e emite autorização formal (ex.: `docs/I5_AUTHORIZATION.md`), autorizando ou não a instalação das dependências escolhidas.
2. **Etapa 1 — I5a (Backend local de consulta):**
   - RED: criar `tests/test_dashboard_service.py`, `tests/test_dashboard_api.py` e `tests/test_dashboard_cli.py` com barreiras `autouse` e fixtures sintéticas.
   - GREEN: implementar `dashboard_schemas.py`, `dashboard_service.py`, `dashboard_api.py`, `dashboard_server.py` e subcomando `dashboard` em `cli.py`.
   - REFACTOR: revisão de segurança, privacidade, limites e OpenAPI; confirmar 727 testes anteriores + novos testes com `-W error`.
   - Auditoria independente do I5a (persistida em `docs/I5A_AUDIT.md`; hardening `I5a.1` somente se necessário).
3. **Etapa 2 — I5b (Frontend e UI/UX):**
   - Atualizar `.gitignore` para artefatos do frontend; configurar `frontend/` sem fontes externas/CDN.
   - RED → GREEN → REFACTOR para design system, tema claro/escuro, navegação e cada uma das 6 páginas (`Overview`, `Files`, `Integrity`, `Resources`, `Playback`, `About`).
   - Integrar build estático offline ao servidor do I5a; executar Vitest/RTL/a11y, testes Python completos e E2E sintético (se aprovado).
   - Auditoria independente do I5b (persistida em `docs/I5B_AUDIT.md`; hardening `I5b.1` somente se necessário).
4. **Etapa 3 — Encerramento documental e versão `0.6.0`:**
   - Elevar `__version__ = "0.6.0"`, reconciliar os 6 documentos vigentes (incluindo o commit `aac8c10` do I4b/I4b.1), executar verificações finais e aguardar aprovação humana para versionamento/commit.

---

## 15. Decisões que exigem aprovação humana

| ID | Decisão pendente | Opções | Recomendação do arquiteto |
| --- | --- | --- | --- |
| **Q1** | Stack técnica do I5 | **(A)** FastAPI + Pydantic + Uvicorn + React/TS/Vite/Tailwind/shadcn seletivo/Recharts · **(B)** Python-only (stdlib `ThreadingHTTPServer` + HTML/CSS/JS vanilla + SVG, zero Node.js e zero novas dependências) · **(C)** Híbrida (FastAPI + React/TS/Vite sem shadcn/Recharts) | **Opção A (enxuta)** se houver Node.js e autorização de instalação; **Opção B** se a prioridade máxima for zero novas dependências. |
| **Q2** | Política de dependências Python (`requirements.txt` vs novo `requirements-dashboard.txt` / `pyproject.toml`) | Preservar `requirements.txt` intacto (`AGENTS.md:26`) e instalar apenas no venv / registrar em arquivo separado, **ou** atualizar `requirements.txt`. | **Preservar `requirements.txt` intacto** (conforme `AGENTS.md`) e documentar/fixar dependências do I5 em arquivo próprio (ex.: `requirements-dashboard.txt` ou `frontend/package.json`) somente após autorização explícita. |
| **Q3** | Fallback quando `report.json` está ausente | **(A)** Exibir apenas projeção segura do manifesto + status dos artefatos e instruir CLI `report` · **(B)** Também ler `quality.json` diretamente em modo somente-leitura para a aba Integrity quando `report.json` não existir. | **Opção A** (evita duplicar lógica de validação/consolidação do I4b e reforça `report.json` como fonte canônica única). |
| **Q4** | Séries temporais de `resources.jsonl` na aba Resources | **(A)** Ler `resources.jsonl` sob demanda com streaming limitado + downsampling no servidor para gráficos de linha · **(B)** Exibir apenas estatísticas agregadas de `report.json` (sem gráficos de série temporal). | **Opção A** (entrega observabilidade real de séries temporais com segurança de limites e preservação de lacunas `null`). |
| **Q5** | Distribuição do bundle estático do frontend no repositório (se Opção A/C) | **(A)** Não versionar o build compilado (`npm run build` local gera o diretório estático servido pelo backend; fora do Git) · **(B)** Versionar assets compilados em `src/neuropilot_local/web_static/`. | **Opção A** (mantém diffs Git limpos e revisáveis; o servidor avisa claramente se o build ainda não foi gerado). |
| **Q6** | Testes E2E com Playwright | **(A)** Incluir Playwright no I5b (exige Chromium local ou download autorizado) · **(B)** Adiar Playwright e validar I5b com Vitest + RTL + a11y + testes de integração HTTP do backend. | **Opção A** se houver Chromium disponível ou autorização de download; caso contrário **Opção B** sem bloquear o I5b. |
| **Q7** | Subcomando CLI e porta padrão | `neuropilot_local dashboard --root <raiz> [--host 127.0.0.1] [--port 8765]`, somente loopback (`127.0.0.1`/`::1`), sem abrir navegador automaticamente. | **Aprovar como proposto.** |
| **Q8** | Confirmação de baseline e status do commit `aac8c10` | Confirmar no terminal do operador que `aac8c10` está limpo (`git status --short`), sincronizado e que é a baseline oficial do I5 (autorizando atualizar a nota obsoleta de commit pendente do I4b nos 6 documentos na abertura do I5). | **Confirmar antes da autorização do I5a.** |

---

*Rascunho arquitetural persistido integralmente em `docs/I5_PLAN_draft.md` como proposta original para revisão humana. Este documento não constitui autorização de implementação.*
