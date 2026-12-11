# NeuroPilot — Plano Técnico Consolidado do I5: Dashboard Local

- **Natureza deste documento:** plano técnico consolidado e aprovado em nível arquitetural para o **I5 (Dashboard Local)**, incorporando integralmente as decisões **Q1–Q8** e os ajustes arquiteturais **A01–A06** sobre o rascunho original preservado em [I5_PLAN_draft.md](I5_PLAN_draft.md).
- **Estado de autorização:** **apenas planejamento arquitetural**. A instalação de dependências e a implementação do **I5a**, **I5b** ou **I6** **não** estão autorizadas nesta sessão. A autorização de implementação (`docs/I5_AUTHORIZATION.md`) será persistida posteriormente pelo agente implementador quando o usuário autorizar a execução.
- **Preservação de documentos anteriores:** [I5_PLAN_draft.md](I5_PLAN_draft.md) permanece intacto como registro histórico da proposta original; nenhum código, teste, dependência ou outro documento foi modificado.

---

## 1. Baseline confirmada e proveniência

### 1.1 Evidência fornecida pelo operador humano no terminal (não reproduzida pelo agente)

O operador humano confirmou no terminal a baseline oficial do I5 e as condições atuais do ambiente:

- **Git e repositório:** branch `main`, commit `aac8c10e7858d75b8a78f9fe4b1c5c054516b57d`, working tree limpa antes da persistência de [I5_PLAN_draft.md](I5_PLAN_draft.md), divergência `HEAD` vs referência local `origin/main` igual a `0 / 0`.
- **Versão e suíte:** aplicação em `0.5.0`; suíte completa aprovada com **`727 passed in 4.53s`** (`-W error`, sem `cacheprovider`).
- **Runtimes e navegadores disponíveis:** `Python 3.12.3`, `Node.js v22.18.0`, `npm 10.9.3`, `/usr/bin/google-chrome`, `/usr/bin/firefox`.
- **Estado de pacotes Python:** `pip check` retornou `No broken requirements found.`; `httpx`, `anyio` e `pytest` disponíveis; `FastAPI`, `Pydantic`, `Uvicorn`, `Starlette` e `Playwright` Python **não** instalados.

### 1.2 Evidência diretamente observada pelo agente (leitura de arquivos)

- **Metadados Git e código:** `.git/HEAD` aponta para `refs/heads/main` (`aac8c10e7858d75b8a78f9fe4b1c5c054516b57d`, commit `feat(reporting): implement offline report builder and hardening` em `.git/logs/HEAD`); `__version__ = "0.5.0"` em [__init__.py](../src/neuropilot_local/__init__.py#L3); [requirements.txt](../requirements.txt) intacto; contratos protegidos disponíveis para reuso em [storage.py](../src/neuropilot_local/storage.py), [paths.py](../src/neuropilot_local/paths.py), [manifest.py](../src/neuropilot_local/manifest.py), [report.py](../src/neuropilot_local/report.py), [quality.py](../src/neuropilot_local/quality.py) e [resources.py](../src/neuropilot_local/resources.py).
- **Desvio documental pendente para a abertura do I5:** os seis documentos consolidados antes do commit `aac8c10` ([AGENTS.md](../AGENTS.md#L7), [README.md](../README.md#L172), [ROADMAP.md](../ROADMAP.md#L138), [ARCHITECTURE.md](ARCHITECTURE.md#L155), [REQUIREMENTS.md](REQUIREMENTS.md#L68), [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md#L9)) ainda mencionam commit pendente do I4b/I4b.1 e deverão ser atualizados na etapa apropriada do I5.

### 1.3 Limitação ambiental observada pelo agente

Nesta sessão do agente, a execução de comandos no sandbox permaneceu bloqueada pelo launcher antes do spawn:

```text
Command failed to run: fork/exec /home/felipe/.local/bin/agy.1796901864526454472.old: no such file or directory.
```

Consequentemente, nenhuma execução de `git`, `pytest`, `node`, `npm` ou `pip` foi reproduzida pelo agente nesta etapa.

**Baseline oficial definitiva do I5:** branch `main`, commit `aac8c10e7858d75b8a78f9fe4b1c5c054516b57d`, versão `0.5.0`, `727` testes aprovados.

---

## 2. Objetivos e não objetivos

### Objetivos (alinhados a RF-04, RF-06, RF-09, RF-10, RF-11, RNF-05, RNF-06, CA-08)

1. Fornecer um **dashboard web local, 100% offline e estritamente somente leitura** para consultar uma raiz de sessões explicitamente autorizada (`--root <raiz>`).
2. Apresentar, exclusivamente a partir de artefatos já persistidos:
   - **Catálogo local de sessões/arquivos** (`SessionStorage.catalog()`), incluindo entradas inválidas sinalizadas sem interromper a listagem;
   - **Relatórios consolidados** via projeção tipada, allowlisted e sanitizada de `report.json` (`A02`), com estado do par via `verify_report_pair()`, proveniência, informações ausentes, inconsistências e advertências;
   - **Integridade técnica reproduzida** (`integrity`, `completeness`, `conformance`, `reproducibility`, histograma de intervalos e resumo técnico já consolidados em `report.json`);
   - **Estatísticas computacionais consolidadas** já calculadas em `report.json` (grupos separados: máquina global, árvore NeuroPilot, crescimento do vídeo, `final_sample` à parte e armazenamento);
   - **Reprodução manual de mídia compatível** via streaming HTTP `Range` somente leitura (play/pause/seek em arquivos multimídia sintéticos ou autorizados, sem alterar o original);
   - **Metadados de versão dinâmica (`__version__`), limites distintos (`A06`) e limitações documentadas**.
3. Manter `experimental_evaluation = "not_evaluated"` em todas as respostas, visões e interfaces.

### Não objetivos e proibições explícitas (`Q4`, `A03`, `RES-01`–`RES-04`)

- **Sem leitura ou endpoint de séries temporais (`resources/series` removido):** o dashboard **não** lê `resources.jsonl` para gerar séries temporais, **não** expõe `/api/v1/sessions/{id}/resources/series` e **não** introduz novos pipelines de análise temporal, processamento de quadros ou extração de características (`Q4` Opção B, `A03`).
- **Sem retorno bruto de `report.json` (`A02`):** todos os endpoints retornam contratos tipados com allowlist explícita e sanitização.
- **Sem escrita ou disparo de pipelines:** nenhum endpoint `POST`/`PUT`/`PATCH`/`DELETE`, nenhuma criação de diretórios, nenhum acionamento de gravação, `analyze` ou `report` pela UI, nenhuma transcodificação ou remux em tempo real.
- **Sem avaliação experimental (`CA-*`):** nenhum veredito técnico (`passed`/`failed`/`inconclusive`) pode ser reinterpretado como aprovação operacional.
- **Sem acesso remoto, serviços externos ou banco de dados:** bind exclusivo em loopback, zero CDN, zero fontes externas, zero telemetria, zero SQLite/PostgreSQL/infraestrutura distribuída.
- **Sem modificação de módulos protegidos:** `storage.py`, `manifest.py`, `quality.py`, `resources.py`, `report.py`, `recorder.py`, `session.py`, `paths.py`, `json_io.py`, `config.py` e `errors.py` permanecem intocados.

---

## 3. Matriz consolidada das decisões Q1–Q8 e ajustes A01–A06

### 3.1 Decisões aprovadas (Q1–Q8)

| ID | Tema | Decisão definitiva aprovada |
| --- | --- | --- |
| **Q1** | Stack | **Opção A enxuta:** FastAPI, Pydantic v2 e Uvicorn (sem extras) no backend; React, TypeScript, Vite, Tailwind CSS, shadcn/ui seletivo e Recharts no frontend. |
| **Q2** | Dependências | Criar `requirements-dashboard.txt`, preservando integralmente [requirements.txt](../requirements.txt). |
| **Q3** | Fonte canônica | **Opção A:** utilizar `report.json` como fonte canônica, com fallback restrito à projeção segura de metadados administrativos e estados de disponibilidade (sem reimplementar `report.py` nem ler `quality.json` diretamente). |
| **Q4** | Estatísticas | **Opção B:** apresentar exclusivamente estatísticas computacionais genéricas consolidadas (em `report.json`). **Removidos** o endpoint `/resources/series` e quaisquer novos pipelines de análise temporal. |
| **Q5** | Distribuição | **Opção A:** versionar código-fonte e lockfile (`frontend/package-lock.json`), sem versionar build compilado (`dist/`/`web_static/`), `node_modules/` ou caches. |
| **Q6** | Playwright | **Opção A condicional (reservada ao I5b):** avaliar o Google Chrome existente (`/usr/bin/google-chrome`) antes de solicitar instalação adicional de navegadores. |
| **Q7** | CLI | Aprovada conforme proposta: subcomando `dashboard`, porta padrão `8765`, bind exclusivamente loopback. |
| **Q8** | Baseline | Aprovada e confirmada pelo operador (`aac8c10e7858d75b8a78f9fe4b1c5c054516b57d` em `main`, `0.5.0`, `727 passed`). |

### 3.2 Ajustes arquiteturais obrigatórios (A01–A06)

| ID | Ajuste obrigatório | Consequência concreta no plano |
| --- | --- | --- |
| **A01** | **Dependências opcionais** | Utilizar importações localizadas (dentro da rota de execução do subcomando `dashboard` / módulos `dashboard_*`). Os sete comandos anteriores (`validate-config`, `create`, `list`, `show`, `record`, `analyze`, `report`) devem continuar funcionando integralmente mesmo sem FastAPI/Pydantic/Uvicorn instalados, e `dashboard` deve emitir erro operacional claro (código `1`) se acionado sem as dependências instaladas. |
| **A02** | **Projeção segura** | Nunca retornar `report.json` (nem `manifest.json`) bruto. Definir schemas Pydantic v2 explícitos para cada bloco retornado pela API, copiando apenas campos em allowlist explícita e passando todos os textos por `sanitize_text`. |
| **A03** | **Escopo restrito** | Apresentar exclusivamente relatórios genéricos existentes, metadados administrativos e estatísticas computacionais consolidadas; proibido adicionar análises novas, processamento de quadros, extração de características ou séries temporais de sessões. |
| **A04** | **Reprodução manual** | Não prometer compatibilidade universal com MKV/H.264 em navegadores; validar somente com arquivos multimídia genéricos sintéticos, sem transcodificação nem remux; exibir diagnóstico claro na UI se o navegador rejeitar o contêiner/codec. |
| **A05** | **Versionamento** | Consultar dinamicamente `neuropilot_local.__version__` em toda a API, CLI e UI. Manter `0.5.0` durante o **I5a** e o **I5b**, elevando para `0.6.0` somente no encerramento final do I5. |
| **A06** | **Limites e consistência** | Distinguir explicitamente na API, schemas e página `About`: (1) **limites de leitura de arquivos** (bytes), (2) **quantidade máxima de entradas** processadas no catálogo, (3) **tamanho máximo das respostas** JSON/HTTP e (4) **paginação** determinística (`limit`, `offset`, `total`, `has_more`). Preservar e documentar a limitação aceita `I4B-06`. |

---

## 4. Stack definitiva e política de dependências

### 4.1 Stack aprovada (Opção A enxuta)

- **Backend (I5a):** Python 3.12.3, **FastAPI**, **Pydantic v2**, **Uvicorn** (pacote base, sem `[standard]`), servindo JSON REST + streaming HTTP `Range` + assets estáticos do frontend quando compilados.
- **Frontend (I5b):** **React**, **TypeScript**, **Vite**, **Tailwind CSS** (fontes do sistema; proibido Google Fonts/CDN), **shadcn/ui seletivo** (apenas os primitivos necessários: ex. `Card`, `Badge`, `Table`, `Tabs`, `Select`, `Tooltip`, `Button`, `Alert`), **Recharts** (exclusivamente para gráficos de dados já consolidados em `report.json`, como barras de disponibilidade/cobertura, percentis e histograma de intervalos).
- **Testes:**
  - **I5a:** `pytest` + `httpx` (já presentes no ambiente).
  - **I5b:** **Vitest** + **React Testing Library** + verificações de acessibilidade (`vitest-axe`/`jest-axe`); **Playwright** condicional avaliando `/usr/bin/google-chrome` existente antes de solicitar qualquer instalação de navegador adicional (`Q6`).

### 4.2 Política de isolamento de dependências e instalação (para execução futura no I5a)

1. **`requirements.txt` intacto (`Q2`):** registrar as dependências do backend do dashboard em `requirements-dashboard.txt` com versões fixadas após resolução; jamais alterar `requirements.txt`.
2. **Importações localizadas (`A01`):** `cli.py` mantém importações de topo apenas do núcleo existente (`storage`, `recorder`, `quality`, `report`, etc.). Os módulos `dashboard_*` só são importados dentro do ramo `elif args.command == "dashboard":`; se `fastapi`, `pydantic` ou `uvicorn` estiverem ausentes, retorna código `1` com mensagem clara em `stderr`, sem afetar os 7 comandos existentes (`validate-config`, `create`, `list`, `show`, `record`, `analyze`, `report`).
3. **Protocolo obrigatório quando a instalação do I5a for autorizada no futuro (não autorizado nesta sessão):**
   - Criar checkpoint do estado de pacotes (`pip list --format=freeze`) antes de instalar;
   - Resolver dependências previamente (`pip install --dry-run` ou equivalente) dentro de `neuropilot/`;
   - **Interromper imediatamente e pedir aprovação humana** caso a resolução exija atualizar, remover ou fazer downgrade de qualquer pacote existente em `neuropilot/`;
   - Instalar exclusivamente `fastapi`, `pydantic` (v2), `uvicorn` (sem extras) e dependências transitivas estritamente necessárias, preservando as versões dos pacotes existentes;
   - Registrar as versões exatas efetivamente instaladas em `requirements-dashboard.txt` e no relatório de implementação;
   - Executar `pip check` após a instalação (`No broken requirements found.`);
   - Reexecutar a suíte completa dos **727 testes** (`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider`) **antes** de implementar qualquer código do I5a.

---

## 5. Divisão proposta: I5a, I5b, Hardening e Encerramento `0.6.0`

| Subincremento | Escopo | Vantagens | Desvantagens | Dependências | Critérios de encerramento |
| --- | --- | --- | --- | --- | --- |
| **I5a — Backend local de consulta** | `dashboard_schemas.py`, `dashboard_service.py`, `dashboard_api.py`, `dashboard_server.py`, subcomando `dashboard` em `cli.py`, testes `pytest` (unitários, contratos, privacidade, segurança HTTP, `Range`, ausência de efeitos colaterais e independência dos 7 comandos sem extras `A01`). Versão mantida em **`0.5.0`** (`A05`). | Contrato REST/OpenAPI congelado e auditado antes da UI; validação completa em Python/`pytest`; menor superfície de risco misto. | Sem UI visual rica nesta etapa (se `--static-dir` não existir/não estiver compilado, `/` exibe página HTML estática mínima informando que o frontend I5b deve ser compilado). | Autorização formal do I5a + cumprimento do protocolo de instalação de dependências. | Protocolo de dependências cumprido; 727 testes preservados (inclusive sem dependências do dashboard para os 7 comandos) + novos testes I5a aprovados com `-W error`; módulos protegidos inalterados; auditoria independente I5a `APPROVED`. |
| **I5b — Frontend e UI/UX** | SPA em `frontend/` (React, TS, Vite, Tailwind, shadcn/ui seletivo, Recharts) cobrindo `Overview`, `Files`, `Integrity`, `Resources` (somente estatísticas consolidadas), `Playback` e `About`; integração com build local `--static-dir` / `frontend/dist`; atualização de `.gitignore`; testes Vitest/RTL/a11y e Playwright condicional (`Q6` com Chrome existente). Versão mantida em **`0.5.0`** (`A05`). | Interface construída sobre API já auditada; build offline testável isoladamente; verificação visual e de acessibilidade dedicada. | Exige execução de `npm run build` local para gerar `frontend/dist/` em uso fora do dev server (`Q5`). | I5a aprovado; autorização formal do I5b e de `frontend/package.json`; avaliação prévia de `/usr/bin/google-chrome` se Playwright for ativado. | Build offline limpo (zero requisições externas); suíte Vitest/RTL/a11y (+ E2E se aprovado) verde; suíte Python completa verde; auditoria independente I5b `APPROVED`. |
| **Hardening (`I5a.1` / `I5b.1`, condicional)** | Ativado apenas se a auditoria independente emitir `APPROVED WITH MINOR CHANGES` ou `CHANGES REQUIRED`. | Evita trabalho redundante se a entrega estiver limpa; mantém rastreabilidade rígida caso haja achados. | Exige persistência prévia integral de `docs/I5A_AUDIT.md` ou `docs/I5B_AUDIT.md` antes de corrigir (`AGENTS.md`). | Relatório de auditoria persistido. | Todos os achados bloqueadores resolvidos e reauditados como `APPROVED`. |
| **Encerramento documental e versão `0.6.0`** | Elevação de `__version__` de `"0.5.0"` para **`"0.6.0"`** (`A05`), atualização dos seis documentos vigentes (incluindo o registro de `aac8c10` pendente do I4b), verificações finais e espera por commit humano. | Versão `0.6.0` representa o I5 completo (backend + frontend), nunca um estado intermediário. | Atualiza `__version__` apenas no fechamento final. | I5a e I5b aprovados. | `0.6.0` refletida dinamicamente, documentação coerente, suítes completas verdes, aprovação humana para commit. |

---

## 6. Arquitetura de componentes e fluxo de dados

```text
+-------------------------------------------------------------------------+
| Navegador Local (127.0.0.1) — CSP: default-src 'self' (zero CDN/externo)|
|  SPA Estática (I5b: React + TS + Tailwind + Recharts + <video> nativo)  |
|   Pages: Overview | Files | Integrity | Resources | Playback | About    |
+------------------------------------+------------------------------------+
                                     | HTTP GET / HEAD (mesma origem)
                                     | /api/v1/*  e  /* (build estático local)
+------------------------------------v------------------------------------+
| Backend Local Loopback (I5a: 127.0.0.1 / ::1 — FastAPI + Uvicorn)       |
|  +-------------------------------------------------------------------+  |
|  | Middleware de Segurança HTTP                                      |  |
|  |  - Somente GET e HEAD (demais métodos → 405)                      |  |
|  |  - Validação estrita do header Host (anti DNS rebinding)          |  |
|  |  - Headers: CSP, nosniff, no-referrer, DENY, no-store (/api/*)    |  |
|  +-------------------------------------------------------------------+  |
|  | Camada HTTP / Contratos Tipados Pydantic v2 (A02, A05, A06)       |  |
|  |  - Projeção explícita por allowlist (nunca report.json bruto)     |  |
|  |  - Limites distintos: leitura, entradas, resposta, paginação      |  |
|  |  - Streaming HTTP 206 Range para mídia (blocos 64-256 KiB)        |  |
|  +-------------------------------------------------------------------+  |
|  | Camada de Consulta Somente-Leitura (dashboard_service.py)         |  |
|  |  - Confinamento: normalize_root + validate_session_id             |  |
|  |  - Leitura limitada de manifest.json (64 MiB prévio, I4B-06)      |  |
|  |    e report.json/report.md (max_previous_report_bytes = 64 MiB)   |  |
|  |  - Fallback restrito (Q3): projeção segura de manifest + estados   |  |
|  |  - Reuso: SessionStorage, verify_report_pair, sanitize_text       |  |
|  |  - Sem leitura/parsing de quality.json nem séries de resources    |  |
|  +-------------------------------------------------------------------+  |
+------------------------------------+------------------------------------+
                                     | Somente leitura (nunca escreve)
+------------------------------------v------------------------------------+
| Sistema de Arquivos Local (apenas --root autorizado)                    |
|  <session_id>/ manifest.json | report.json | report.md | recording.mkv  |
|                (quality.json e resources.jsonl apenas checagem de estado)|
+-------------------------------------------------------------------------+
```

### Garantias estruturais

1. **Fonte canônica única (`Q3`):** quando `report.json` está presente e válido, toda informação de qualidade, estatísticas consolidadas de recursos e armazenamento vem de uma **projeção Pydantic tipada** desse arquivo (`A02`). Quando `report.json` está ausente, inválido ou dessincronizado de forma impeditiva, o servidor retorna apenas metadados seguros projetados de `manifest.json` (allowlist sem `sessions_root`) e o diagnóstico de disponibilidade/consistência (`verify_report_pair`, existência regular de `quality.json`/`resources.jsonl`), orientando o comando CLI `report`.
2. **Proibição de duplicação e de novas análises (`Q4`, `A03`):** o dashboard não lê `quality.json` diretamente para reconstruir `checks`, não abre `resources.jsonl` para calcular estatísticas ou extrair séries temporais, e não executa FFmpeg/FFprobe/psutil/nvidia-smi.
3. **Confinamento e leitura segura:** herda integralmente os cuidados do I4b — `O_RDONLY | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK`, checagem `S_ISREG`, recusa de symlinks em ancestrais e folhas, leitura prévia limitada de `manifest.json` (64 MiB) antes de `SessionStorage.read()` (preservando `I4B-06` sem tocar em `storage.py`).

---

## 7. Contratos tipados da API REST `/api/v1`

Todas as rotas aceitam exclusivamente `GET` e `HEAD`. Todos os payloads passam por modelos Pydantic v2 com allowlist estrita (`A02`), sanitização (`sanitize_text`), versão dinâmica a partir de `neuropilot_local.__version__` (`A05`), limites explícitos (`A06`) e `experimental_evaluation = "not_evaluated"`.

| Endpoint | Finalidade | Contrato tipado e comportamento |
| --- | --- | --- |
| `GET /api/v1/health` | Saúde do servidor | Retorna `{status: "ok", read_only: true, version: <__version__>, experimental_evaluation: "not_evaluated"}`. |
| `GET /api/v1/about` | Versão, schemas, limites e limitações (`A05`, `A06`) | Retorna `version` dinâmica (`__version__`), versão Python, schemas suportados (`manifest` v1–v3, `quality` v1, `resources` v1, `report` v1), objeto `limits` separando explicitamente `read_limits` (bytes), `catalog_limits` (máx. de entradas), `response_limits` (tamanho máximo de resposta) e `pagination` (`default_limit`, `max_limit`), além de `known_limitations` (incluindo `I4B-06`, ausência de transação conjunta de relatórios e compatibilidade não garantida de MKV em navegadores), `warnings_and_limitations` e `experimental_evaluation: "not_evaluated"`. |
| `GET /api/v1/overview` | Resumo do catálogo (Overview) | Contagens por estado de sessão (`completed`, `failed`, `interrupted`, `created`, `recording`, `stopping`, `invalid`), disponibilidade de relatórios (`consistent`, `absent`, `mismatch`, outros estados de `PAIR_STATES`), contagem total de inconsistências e distribuição dos vereditos técnicos reproduzidos de `report.json` (rotulados com `technical_integrity_only: true`, `experimental_evaluation: "not_evaluated"`), respeitando o limite máximo de entradas processadas no catálogo (`A06`, sinalizando `truncated: true` se excedido). |
| `GET /api/v1/sessions` | Catálogo paginado (Files) | Query params: `state`, `report_status`, `search` (prefixo UUID sanitizado), `limit` (padrão `50`, máx. `200`), `offset` (`>= 0`). Retorna `{items: [...], total, limit, offset, has_more, catalog_truncated, experimental_evaluation: "not_evaluated"}`. Cada item contém projeção segura (`session_id`, `status`, `state`, `manifest_schema_version`, `created_at`, `stop_reason`, `report_pair_status`, `error` sanitizado se inválida). Nunca expõe `sessions_root`. |
| `GET /api/v1/sessions/{session_id}` | Detalhe projetado da sessão (Files / Integrity / Resources) | Valida UUID v4 (`400` inválido; `404` ausente). Retorna modelo tipado `SessionDetailProjection`: `session_id`, `manifest` (projeção allowlisted sem `sessions_root`), `report_pair` (`verify_report_pair`: 7 estados + `reason` sanitizado), `artifacts_availability` (`manifest`, `quality`, `resources`, `video` — sem ler `quality.json`/`resources.jsonl`), `report_projection` (projeção tipada allowlisted de `provenance`, `artifacts`, `quality`, `resources` consolidado com grupos/estatísticas/`final_sample`, `storage`, `missing_information`, `inconsistencies`, `warnings_and_limitations`, `report_digest`, `execution` sanitizado — **ou `null`** quando `report.json` não é válido/consistente), `fallback_note` (orientando CLI `report` quando aplicável), `media_info` (`present`, `artifact_name`, `size_bytes`, `media_type`, `playable_allowed`, `blocked_reason`, `compatibility_note`) e `experimental_evaluation: "not_evaluated"`. |
| `GET /api/v1/sessions/{session_id}/report/markdown` | Visualização opcional de `report.md` | Disponível (`text/markdown; charset=utf-8`) somente quando `report_pair.status == "consistent"`, leitura limitada a `max_previous_report_bytes`, rejeitando symlinks/não regulares; retorna `409` se `mismatch`/`invalid_markdown`, `404` se ausente. |
| `GET / HEAD /api/v1/sessions/{session_id}/media` | Streaming somente leitura (Playback, `A04`) | Requer sessão em estado final (`completed`/`failed`/`interrupted`; `409` se ativa), referência relativa confinada em `manifest.artifacts.video`, arquivo regular sem symlink. Suporta `Accept-Ranges: bytes`, `Range: bytes=...` (`206 Partial Content`, `416 Range Not Satisfiable`), `HEAD`, `Content-Disposition: inline`, leitura em chunks (64–256 KiB) sem carregar arquivo em RAM. Sem transcodificação nem remux (`A04`). |

### Distinção explícita de limites (`A06`)

| Categoria de limite | Aplicação | Valores padrão propostos |
| --- | --- | --- |
| **Limites de leitura de arquivos (`read_limits`)** | Leitura limitada durante `os.read`, nunca apenas `stat` (`_open_regular` + `_read_capped`). | `manifest.json`: 64 MiB (leitura prévia `I4B-06`); `report.json` / `report.md`: `max_previous_report_bytes` (64 MiB). |
| **Quantidade máxima de entradas (`catalog_limits`)** | Teto de subdiretórios inspecionados em `overview` e `sessions` para evitar exaustão em catálogos gigantes. | `max_catalog_entries = 2.000` (com indicador `catalog_truncated: bool` quando excedido). |
| **Tamanho máximo de resposta (`response_limits`)** | Teto de payload serializado JSON / Markdown retornado por requisição HTTP. | `max_response_bytes = 16 MiB` (retornando erro explícito `response_too_large` se ultrapassado). |
| **Paginação (`pagination`)** | Fatiamento determinístico ordenado da listagem `/api/v1/sessions`. | `default_limit = 50`, `max_limit = 200`, `offset >= 0`. |

*(Nota: conforme `A04` do I4b, limites de leitura e resposta não equivalem a limites de RAM do processo.)*

### Envelope de erro padronizado (sempre sanitizado)

```json
{
  "error": {
    "code": "invalid_session_id | session_not_found | artifact_unreadable | read_limit_exceeded | response_too_large | security_violation | session_active | report_inconsistent | range_not_satisfiable | method_not_allowed",
    "message": "Mensagem clara e sanitizada, sem caminhos absolutos do host nem credenciais."
  }
}
```

---

## 8. Estrutura de diretórios, distribuição local e CLI

```text
requirements.txt                  # PRESERVADO INTACTO (Q2)
requirements-dashboard.txt        # [NOVO - I5a] fastapi, pydantic, uvicorn + transitivas fixadas

src/neuropilot_local/
├── __init__.py                   # 0.5.0 durante I5a e I5b; 0.6.0 apenas no encerramento (A05)
├── cli.py                        # + subcomando `dashboard` com importação localizada (A01)
├── dashboard_schemas.py          # [NOVO - I5a] contratos tipados Pydantic v2 (A02, A06)
├── dashboard_service.py          # [NOVO - I5a] leitura confinada, projeções seguras, Range media
├── dashboard_api.py              # [NOVO - I5a] app FastAPI, middlewares Host/CSP/GET-only/headers
├── dashboard_server.py           # [NOVO - I5a] Uvicorn loopback, static dir, SIGINT/SIGTERM
└── (módulos existentes protegidos e inalterados)

frontend/                         # [NOVO - I5b] código-fonte + package-lock.json versionados (Q5)
├── package.json
├── package-lock.json             # Lockfile versionado (Q5)
├── tsconfig.json
├── vite.config.ts
├── vitest.config.ts
├── playwright.config.ts          # Condicional (Q6)
├── index.html                    # Sem CDN, sem fontes externas
├── src/
│   ├── main.tsx
│   ├── App.tsx
│   ├── api/                      # Cliente HTTP mesma-origem + tipos espelhados da API
│   ├── components/               # Primitivos shadcn/ui seletivos, badges, banner not_evaluated
│   ├── pages/
│   │   ├── OverviewPage.tsx
│   │   ├── FilesPage.tsx
│   │   ├── IntegrityPage.tsx
│   │   ├── ResourcesPage.tsx
│   │   ├── PlaybackPage.tsx
│   │   └── AboutPage.tsx
│   ├── hooks/                    # Tema claro/escuro, abort de fetch
│   └── styles/                   # Tokens CSS e fontes do sistema
└── tests/                        # Vitest + RTL + a11y (+ e2e/ se Playwright aprovado em Q6)

tests/
├── (727 testes anteriores intactos)
├── test_dashboard_cli_optional.py # [NOVO - I5a] verifica 7 comandos sem deps do dashboard (A01)
├── test_dashboard_service.py      # [NOVO - I5a]
├── test_dashboard_api.py          # [NOVO - I5a]
└── test_dashboard_cli.py          # [NOVO - I5a]
```

### Estratégia de build e `.gitignore` (`Q5`)

- **Versionados no Git:** código-fonte em `frontend/` e `frontend/package-lock.json`.
- **Fora do Git (acrescentar em `.gitignore` no I5b):** `/frontend/node_modules/`, `/frontend/dist/`, `/frontend/.vite/`, `/frontend/coverage/`, `/frontend/playwright-report/` e `/frontend/test-results/`.
- **Servindo localmente (`Q5`, `Q7`):** `PYTHONPATH=src neuropilot/bin/python -m neuropilot_local dashboard --root <raiz> [--host 127.0.0.1] [--port 8765] [--static-dir <caminho>]` serve a API e o build estático local (`frontend/dist/` por padrão ou `--static-dir`). Se `frontend/dist/` ainda não tiver sido compilado, o servidor continua funcional na API `/api/v1/*` e exibe em `/` uma página HTML mínima de orientação (instruindo `npm --prefix frontend run build` e nunca tentando compilar ou instalar nada em runtime).

---

## 9. Planejamento de UI/UX (Observabilidade Local)

### 9.1 Design system, temas e acessibilidade

- **Design system:** interface técnica de observabilidade com tipografia do sistema, números tabulares (`tabular-nums`), tokens semânticos para tema claro e escuro com alternador acessível, navegação lateral responsiva, cabeçalho fixo com indicador **`Somente leitura · Localhost`** e selo permanente **`experimental_evaluation: not_evaluated`**.
- **Acessibilidade:** contraste WCAG AA (≥ 4,5:1), landmarks semânticos, foco visível, navegação por teclado, `aria-live="polite"` para carregamento/erros e alternativa tabular acessível para todo gráfico.
- **Fidelidade de estados:** diferenciação explícita em todas as visões entre carregamento, vazio, erro sanitizado, ausente (`— (indisponível)` com motivo — **nunca `0`**), inconsistente e vereditos técnicos (`passed`/`failed`/`inconclusive` ≠ avaliação experimental).

### 9.2 As 6 páginas (alinhadas a `Q3`, `Q4`, `A02`–`A06`)

1. **Overview (`/`):** contadores do catálogo, estado dos relatórios, alertas de inconsistências e gráfico consolidado de distribuição de vereditos técnicos (com aviso explícito de que não representam CA-*).
2. **Files (`/files`):** tabela paginada (`limit`/`offset`) e filtrável do catálogo (incluindo entradas `invalid` sinalizadas), painel de detalhes da sessão com projeção allowlisted de `manifest.json`, status do par (`verify_report_pair`), proveniência (SHA-256 apenas como identificação de conteúdo) e tabelas de `missing_information` / `inconsistencies`. Quando `report.json` falta (`Q3`), mostra apenas o fallback administrativo seguro + orientação do comando CLI `report`.
3. **Integrity (`/integrity/:sessionId?`):** apresentação exclusiva a partir da projeção de `report.json` dos quatro conceitos (`integrity`, `completeness`, `conformance`, `reproducibility`), métricas separadas de contêiner/stream/pacotes vs quadros decodificados, histograma de intervalos (`<0.5T` … `≥2.5T`) em Recharts e estatísticas descritivas já consolidadas (`min`–`max`, `mean`, `stdev`), preservando integralmente as notas originais de não classificação de descartes/duplicações.
4. **Resources (`/resources/:sessionId?`):** apresentação **exclusiva de estatísticas consolidadas já presentes em `report.json`** (`Q4`, `A03`, sem gráficos de série temporal de `resources.jsonl`). Separação estrita entre **Máquina (global — inclui outros processos)**, **Árvore NeuroPilot (FFmpeg incluído)**, **Crescimento do vídeo**, **`final_sample` (à parte)** e **Armazenamento**. Gráficos Recharts apenas sobre dados consolidados (ex.: barras de disponibilidade/cobertura efetiva e faixas `min`/`p50`/`p95`/`max` por grupo), mantendo valores ausentes explicitamente como `null` / indisponíveis com motivos.
5. **Playback (`/playback/:sessionId?`):** player HTML5 `<video controls preload="metadata">` apontando para `/api/v1/sessions/{id}/media`, bloqueio claro para sessões ativas ou sem mídia, metadados resumidos e **aviso explícito de compatibilidade não garantida para MKV/H.264 (`A04`)** com tratamento de erro do navegador sem sugerir remux/upload.
6. **About (`/about`):** exibe a versão consultada dinamicamente (`__version__`, `0.5.0` durante I5a/I5b e `0.6.0` no encerramento), schemas suportados, **limites distinguidos (`A06`)**, limitação aceita **`I4B-06`** (leitura prévia de 64 MiB + janela TOCTOU residual + método `_session_dir`), ausência de transação conjunta de relatórios, advertências fixas e `experimental_evaluation: not_evaluated`.

---

## 10. Estratégia de testes (RED → GREEN → REFACTOR)

Sem inventar metas numéricas de quantidade de testes nem medições de desempenho:

1. **Preservação dos 727 testes existentes e isolamento opcional (`A01`):**
   - `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider` executando os 727 testes anteriores sem modificações.
   - Teste dedicado comprovando que os sete comandos anteriores (`validate-config`, `create`, `list`, `show`, `record`, `analyze`, `report`) executam normalmente mesmo simulando ausência de `fastapi`/`pydantic`/`uvicorn` (via `sys.modules` / bloqueio de import), e que `dashboard` falha de forma controlada (código `1`, mensagem clara) nesse cenário.
2. **Backend I5a (`pytest` + `httpx`, fixtures sintéticas em `tmp_path` + barreiras `autouse`):**
   - **Contratos e projeções (`A02`, `Q3`, `Q4`, `A05`, `A06`):** catálogo v1/v2/v3 e inválidos; paginação e `max_catalog_entries`; fallback restrito quando `report.json` falta; garantia de que campos extras ou não allowlisted em `report.json`/`manifest.json` não vazam na API; `version` igual a `__version__` dinâmico; ausência de qualquer leitura de `quality.json`/`resources.jsonl` para computar estatísticas/séries.
   - **Mídia (`A04`):** apenas arquivos multimídia genéricos sintéticos; `200`, `HEAD`, `206` (faixas válidas), `416` (faixas inválidas), recusa `409` em sessão ativa, recusa de symlink/FIFO/diretório.
   - **Segurança, privacidade e ausência de efeitos colaterais:** bind não-loopback recusado; `Host` inválido recusado; `405` em métodos não-leitura; headers CSP/nosniff/no-referrer/DENY/no-store presentes; path traversal e symlinks recusados; segredos fictícios (`SECRETS`, `/home/alice`, `~/`, `sessions_root`) ausentes em todas as respostas e erros HTTP; snapshot e `mtime_ns` de toda a sessão idênticos antes e depois das requisições; limites de leitura (64 MiB) e tamanho de resposta testados em fronteira.
   - **Integração CLI loopback:** execução real em `127.0.0.1` porta `0` sobre `tmp_path` e encerramento gracioso.
3. **Frontend I5b (`Vitest` + `React Testing Library` + `a11y`):**
   - Estados loading, vazio, erro sanitizado, ausente (`null` nunca vira `0`), inconsistente e `not_evaluated` nas 6 páginas.
   - Roteamento, paginação/filtros, alternância de tema claro/escuro, aviso de compatibilidade no `Playback` (`MEDIA_ERR_SRC_NOT_SUPPORTED`), verificação `a11y` por teclado e roles.
   - Verificação de que o bundle compilado não contém URLs `http(s)://` externas nem referências a CDNs.
4. **E2E sintético no I5b (`Q6` condicional):**
   - Avaliar primeiro Playwright apontando para `/usr/bin/google-chrome` existente antes de solicitar qualquer download de navegador.
   - Caso habilitado no I5b: percorrer as 6 páginas contra backend real em `127.0.0.1:<porta>` e `tmp_path` sintético, falhando em qualquer requisição externa ao loopback, testando mídia sintética genérica e verificando snapshot inalterado da sessão.

---

## 11. Critérios de aceitação, riscos e limitações

### Critérios de aceitação verificáveis

1. **Loopback, offline e read-only (`CA-08`, `RF-06`, `CA-09`):** bind exclusivo loopback, validação de `Host`, `GET`/`HEAD` apenas, CSP `default-src 'self'`, zero requisições externas e zero alterações em `sessions_root`.
2. **Privacidade e projeção segura (`A02`, `RNF-05`):** nenhum `report.json`/`manifest.json` bruto exposto; `sessions_root`, caminhos absolutos e segredos fictícios ausentes de API, erros e DOM.
3. **Escopo e fidelidade epistêmica (`Q3`, `Q4`, `A03`, `RES-09`):** sem séries temporais de `resources.jsonl`, sem novas análises de gravação; `experimental_evaluation = not_evaluated`; `null` ≠ `0`; grupos máquina/árvore/`final_sample` separados.
4. **Dependências e versionamento (`Q2`, `A01`, `A05`):** `requirements.txt` intacto; `requirements-dashboard.txt` adotado após protocolo de instalação; 7 comandos anteriores independentes das novas deps; `__version__` dinâmica (`0.5.0` durante I5a/I5b, `0.6.0` apenas no encerramento).
5. **Reprodução sintética e limites (`A04`, `A06`):** streaming `Range` validado somente com mídia genérica sintética sem transcodificação/remux; limites de leitura, entradas, resposta e paginação distintos e documentados; `I4B-06` preservado e documentado.
6. **Baseline e auditoria:** 727 testes anteriores preservados com `-W error`; módulos protegidos inalterados; auditorias independentes I5a e I5b com parecer `APPROVED`.

### Riscos e limitações mantidos

- **Compatibilidade de MKV/H.264 em navegadores (`A04`):** sem garantia universal; Firefox pode recusar MKV e mesmo Chromium depende do suporte local de codecs; mitigado por diagnóstico explícito na página Playback sem remux.
- **Limitação aceita `I4B-06` (`A06`):** `SessionStorage.read` permanece sem limite próprio em módulo protegido; mantém-se leitura prévia limitada de 64 MiB e janela TOCTOU residual documentada na página `About`.
- **Dependência de build manual do frontend (`Q5`):** como `dist/` não é versionado, o usuário/desenvolvedor precisa rodar `npm --prefix frontend run build` localmente para que a rota `/` sirva a SPA completa (ou usar modo dev com Vite no desenvolvimento).
- **Avaliação de Playwright com `/usr/bin/google-chrome` (`Q6`):** dependerá da compatibilidade entre versão do Playwright e o Chrome local existente no momento do I5b, testada apenas em ambiente autorizado.
- **Bloqueio do launcher nesta sessão:** a execução efetiva de comandos depende de nova sessão CLI/terminal do operador até o reinício do processo.

---

## 12. Ordem de implementação e desvios em relação ao rascunho

### Ordem de execução (somente após autorizações específicas)

1. **Abertura e autorização do I5a:** persistir `docs/I5_AUTHORIZATION.md`, executar checkpoint e protocolo controlado de instalação (`fastapi`, `pydantic`, `uvicorn` em `neuropilot/`), fixar `requirements-dashboard.txt`, rodar `pip check` e confirmar os `727 passed` antes de codificar.
2. **I5a (RED → GREEN → REFACTOR):** implementar backend + testes (com `__version__ = "0.5.0"`), verificar independência dos 7 comandos (`A01`), submeter à auditoria independente (`docs/I5A_AUDIT.md`) e eventual `I5a.1`.
3. **Autorização e implementação do I5b (RED → GREEN → REFACTOR):** atualizar `.gitignore`, configurar `frontend/` sem CDN, implementar as 6 páginas, rodar Vitest/RTL/a11y + Playwright condicional com `/usr/bin/google-chrome`, submeter à auditoria independente (`docs/I5B_AUDIT.md`) e eventual `I5b.1`.
4. **Encerramento e versão `0.6.0`:** elevar `__version__` para `0.6.0`, reconciliar os seis documentos vigentes (inclusive registro do commit `aac8c10` do I4b/I4b.1), executar verificações finais e aguardar aprovação humana para commit.

### Desvios consolidados frente a [I5_PLAN_draft.md](I5_PLAN_draft.md)

1. **Remoção do endpoint `/api/v1/sessions/{session_id}/resources/series` e da leitura temporal de `resources.jsonl` (`Q4`, `A03`):** o rascunho previa `D3` e um endpoint de séries temporais com downsampling; a decisão definitiva adotou a Opção B (somente estatísticas consolidadas existentes em `report.json`).
2. **Proibição de retornar `report.json` bruto (`A02`):** substituído por projeções Pydantic tipadas com allowlists explícitas e sanitização.
3. **Política explícita de dependências opcionais (`Q2`, `A01`):** `requirements-dashboard.txt` preservando `requirements.txt`, importações localizadas garantindo o funcionamento integral dos 7 comandos anteriores, e protocolo rigoroso com checkpoint/resolução/proibição de upgrades ou downgrades implícitos.
4. **Versionamento dinâmico em duas etapas (`A05`):** `__version__` consultada dinamicamente, mantendo `0.5.0` durante I5a e I5b e subindo para `0.6.0` somente no encerramento.
5. **Classificação de limites e preservação de `I4B-06` (`A06`):** separação explícita entre limites de leitura, quantidade de entradas, tamanho de resposta e paginação (`default=50`, `max=200`).
6. **Reprodução manual e E2E (`A04`, `Q6`):** ênfase explícita contra prometer compatibilidade universal com MKV/H.264 e uso exclusivo de mídia genérica sintética; Playwright condicionado à avaliação prévia do `/usr/bin/google-chrome` existente antes de pedir novos navegadores.
7. **Baseline atualizada por confirmação do operador (`Q8`):** commit `aac8c10e7858d75b8a78f9fe4b1c5c054516b57d`, Python `3.12.3`, Node.js `v22.18.0`, npm `10.9.3`, Chrome/Firefox locais e `727 passed in 4.53s` confirmados pelo operador.
