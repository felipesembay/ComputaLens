# NeuroPilot — Relatório de implementação do I5a (Backend do Dashboard Local)

- **Data:** 2026-12-10.
- **Autorização:** [I5_AUTHORIZATION.md](I5_AUTHORIZATION.md) (operador humano; decisões Q1–Q8 e ajustes A01–A06 do [plano consolidado](I5_PLAN.md)).
- **Estado:** **implementação concluída em escopo sintético; não auditada.** Este relatório não atribui parecer de auditoria. O I5a só estará encerrado após auditoria independente (`docs/I5A_AUDIT.md`) e decisão humana.
- **Categorias:** *observado pelo agente* (comando executado nesta sessão, com saída registrada), *fornecido pelo operador* (não reproduzido), *não verificado*.

## 1. Baseline confirmada

Observado pelo agente:

- `git rev-parse HEAD` → `aac8c10e7858d75b8a78f9fe4b1c5c054516b57d` (branch `main`). Nenhum fetch executado (proibido); o alinhamento com `origin/main` (`0 / 0`) é evidência do operador.
- `neuropilot/bin/python --version` → `Python 3.12.3`.
- `__version__` = `0.5.0` em `src/neuropilot_local/__init__.py` (inalterado).
- Suíte antes de qualquer código do I5a (com as dependências já instaladas, ver §5): `727 passed in 4.32s`.
- `requirements.txt`: SHA-256 `e80abf64…0688`, idêntico a `git show aac8c10:requirements.txt`.
- `docs/I5_PLAN.md` (348 linhas, SHA-256 `b0cc6807…9c03`) e `docs/I5_PLAN_draft.md` (406 linhas, SHA-256 `5feda02b…55f6`): contagens de linhas iguais às esperadas pela autorização; não modificados nesta sessão.

Fornecido pelo operador: `727 passed in 4.53s`, Node.js 22.18.0, npm 10.9.3, Chrome/Firefox disponíveis, alinhamento `0 / 0` com `origin/main`. Node, npm e navegadores não foram usados.

## 2. Matriz das decisões Q1–Q8

| ID | Decisão | Implementação |
| --- | --- | --- |
| Q1 | FastAPI, Pydantic v2, Uvicorn sem extras; frontend futuro React/TS/Vite/Tailwind/shadcn/Recharts | Backend com as três bibliotecas; nenhum artefato, dependência ou ferramenta de frontend criado/instalado. |
| Q2 | `requirements-dashboard.txt`; `requirements.txt` intacto | Criado com 3 diretas + 7 transitivas fixadas; `requirements.txt` com hash idêntico ao de `aac8c10`. |
| Q3 | `report.json` canônico; fallback seguro | Projeção somente quando `verify_report_pair` = `consistent`, `report.json` relido/revalidado e pertencente à sessão; caso contrário `report_projection = null`, `fallback_note` orientando o comando `report`, metadados administrativos projetados e disponibilidade de artefatos. `report.py` não foi reimplementado (reuso de `verify_report_pair`, `_valid_document`, `_read_file`, `_open_regular`, `_REDACTIONS`). |
| Q4 | Só estatísticas consolidadas; sem `resources/series` | Estatísticas vêm só da projeção de `report.json`. Sem endpoint de séries, sem leitura de `resources.jsonl`/`quality.json` (apenas `lstat`). Teste com ambos em modo `000` comprova que não são lidos. |
| Q5 | Distribuição futura (lockfile, sem build) | Nada de frontend nesta etapa. |
| Q6 | Playwright reservado ao I5b | Não instalado nem usado. |
| Q7 | `dashboard`, `127.0.0.1:8765`, loopback, primeiro plano, sem navegador, porta 0 para testes, portas não privilegiadas | Implementado; hosts não loopback e portas 1–1023/>65535 recusados antes do bind. Nenhum diretório estático é servido (ver §12). |
| Q8 | Baseline `aac8c10`, 0.5.0, 727 testes | Preservados (§10, §11). |

## 3. Matriz dos ajustes A01–A06

| ID | Ajuste | Implementação e evidência |
| --- | --- | --- |
| A01 | Dependências opcionais | `cli.py` importa `dashboard_server` apenas dentro de `_dashboard()`; `dashboard_service.py` é Python puro. Sem dependências, `dashboard` retorna 1 com mensagem citando `requirements-dashboard.txt`, sem traceback. Teste bloqueia `fastapi`, `pydantic`, `pydantic_core`, `uvicorn` e `starlette` em `sys.modules` e executa `validate-config`, `create`, `list`, `show`, `report` (sucesso), `analyze` e `record` (caminhos de validação, sem ferramentas), verificando que nenhum módulo `dashboard_*` foi importado. Teste AST confirma ausência de importação de topo. |
| A02 | Projeção segura | Contratos Pydantic v2 com `extra="forbid"`; allowlist explícita (`REPORT_SPEC`, `MANIFEST_SPEC`) espelhando `report._Builder.build`; textos sanitizados com as redações do Report Builder, raiz autorizada substituída por `<raiz>` e limite de 1024 caracteres; chaves dinâmicas só por regex (nomes de métricas de `METRIC_GROUPS`); campos fora da allowlist e tipos inesperados contados em `projection_notes`, nunca copiados. `sessions_root` e caminhos absolutos não aparecem; `execution.limits`/`previous_report` não são expostos. |
| A03 | Escopo | Sem análise nova, processamento de quadros, séries temporais, avaliação de pilotagem ou treinamento. |
| A04 | Reprodução manual | `/media`: somente sessões v2/v3 em estado final, vídeo regular sem link (`O_NOFOLLOW`), contêiner `.mkv`/`.mp4`/`.webm`; `Range` de intervalo único, `206`/`416`, `HEAD`, blocos de 128 KiB via `pread`; sem transcodificação/remux. `compatibility_note` declara que MKV/H.264 não tem compatibilidade garantida. Testes apenas com bytes sintéticos (não é vídeo decodificável). |
| A05 | Versionamento | `current_version()` consulta `neuropilot_local.__version__` a cada chamada; teste com `monkeypatch` comprova reflexo em `health`/`about`. Versão permanece 0.5.0. (O campo `info.version` do OpenAPI é fixado na criação da aplicação.) |
| A06 | Limites | `DashboardLimits`: `manifest_read_bytes` (64 MiB), `report_read_bytes` (64 MiB, `report.json`/`report.md`), `max_catalog_entries` (2000), `max_response_bytes` (16 MiB, corpo JSON), `default_limit` 50 / `max_limit` 200. Publicados separadamente em `/api/v1/about` com nota de que a paginação não limita a leitura; `known_limitations` inclui `I4B-06`, ausência de transação conjunta, enumeração não limitada da raiz, ausência de lock e de proteção absoluta. |

## 4. Dependências diretas e transitivas adicionadas

Fixadas em [requirements-dashboard.txt](../requirements-dashboard.txt):

| Pacote | Versão | Tipo | Motivo |
| --- | --- | --- | --- |
| fastapi | 0.167.0 | direta | Q1 |
| pydantic | 2.14.4 | direta | Q1 |
| uvicorn | 0.56.0 | direta (sem extras) | Q1 |
| starlette | 1.10.0 | transitiva | fastapi |
| pydantic_core | 2.50.5 | transitiva | pydantic |
| annotated-types | 0.8.0 | transitiva | pydantic |
| typing-inspection | 0.4.5 | transitiva | pydantic/fastapi |
| annotated-doc | 0.0.7 | transitiva | fastapi |
| opentelemetry-api | 1.46.1 | transitiva | requisito **obrigatório** de fastapi 0.167.0 (`opentelemetry-api>=1.44.0`) |
| click | 8.5.1 | transitiva | uvicorn |

Já presentes e não repetidas: `anyio` 4.16.0, `h11` 0.16.0, `idna` 3.21, `typing_extensions` 4.16.0, `httpx` 0.29.0 (fixados em `requirements.txt`).

Observações: `opentelemetry-api` é apenas a API (sem SDK nem exportador instalados; nenhum módulo do dashboard o usa) — não há telemetria emitida. Os extras `standard` de FastAPI/Uvicorn não foram instalados. `httpx2` não foi instalado (ver §12, TestClient).

## 5. Checkpoints A, B e C

### Checkpoint A — antes da instalação (**não reproduzível; desvio**)

A instalação e a fixação em `requirements-dashboard.txt` foram feitas numa sessão anterior do agente, interrompida antes de redigir este relatório. **Não há registro persistido** de `git status`, `pip check`, inventário prévio, resolução `--dry-run` nem da suíte pré-instalação daquela sessão, e o agente não os inventa. Evidências indiretas observadas nesta sessão:

- `site-packages`: exatamente 10 diretórios `*.dist-info` têm mtime `2026-12-10 18:24:09` — os 10 pacotes da tabela §4; todos os demais são de `2026-12-09` (nenhum pacote preexistente foi reinstalado, atualizado ou rebaixado nesse momento).
- Todos os pacotes fixados em `requirements.txt` estão instalados exatamente nas versões fixadas (verificação por `importlib.metadata`: 0 divergências).
- `requirements.txt` idêntico ao de `aac8c10`.

A comparação literal de inventários anterior/posterior exigida pelo Checkpoint B não pode ser feita sem o inventário anterior; as evidências acima são o substituto disponível. **Pendente de decisão do auditor/operador.**

### Checkpoint B — após a instalação (observado, antes de qualquer código do I5a)

- `neuropilot/bin/python -m pip check` → `No broken requirements found.`
- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider` → `727 passed in 4.32s`.
- Inventário pós-instalação: `pip list --format=freeze`, 122 pacotes.
- Nenhuma versão preexistente alterada (evidência indireta acima); `requirements.txt` preservado.

### Checkpoint C — verificações finais

Ver §16 (resultados literais).

## 6. Arquitetura implementada

| Módulo | Dependências | Responsabilidade |
| --- | --- | --- |
| `dashboard_service.py` | só biblioteca padrão e módulos do projeto | `DashboardLimits`, `DashboardError` (código + status HTTP + mensagem sanitizada), `DashboardService` (`health`, `about`, `overview`, `sessions`, `session_detail`, `open_media`), `MediaFile`, `parse_range`, projeção por allowlist. Exige raiz existente (não a cria); catálogo por `os.scandir` ordenado e truncado em `max_catalog_entries`; para cada entrada: id UUID v4 e ausência de links (`SessionStorage._session_dir`), leitura prévia limitada de `manifest.json`, `SessionStorage.read`, `verify_report_pair`. Sem efeitos colaterais. |
| `dashboard_schemas.py` | pydantic | Modelos de resposta imutáveis com `extra="forbid"`, estados explícitos (`PairStatus`, `Availability`, `ErrorCode`) e `experimental_evaluation: Literal["not_evaluated"]`. |
| `dashboard_api.py` | fastapi, starlette, pydantic | `create_app(service, port=...)`; rotas GET (+HEAD fora do OpenAPI); middleware ASGI `LocalSecurityMiddleware`; respostas validadas e limitadas; envelope de erro único; sem `/docs`/`/redoc` (dependem de CDN). |
| `dashboard_server.py` | uvicorn | `validate_server_config` (loopback, porta, raiz existente), `DashboardServer` (socket próprio ligado antes do Uvicorn; porta efetiva; `lifespan="off"`, sem log de acesso, sem cabeçalho `server`, `proxy_headers=False`), subclasse que trata SIGINT/SIGTERM sem re-levantar o sinal. |
| `cli.py` | — | Subcomando `dashboard` e função `_dashboard` com importação localizada; demais comandos inalterados. |

## 7. Contratos da API

Somente `GET`/`HEAD`; `Host` deve ser `127.0.0.1:<porta>`, `localhost:<porta>` ou `[::1]:<porta>` (senão `400 host_not_allowed`); `Origin` diferente da própria origem ou `Sec-Fetch-Site` diferente de `same-origin`/`none` → `403 origin_not_allowed`; outros métodos → `405 method_not_allowed` com `Allow: GET, HEAD` (antes do roteamento). Cabeçalhos em todas as respostas: `Content-Security-Policy: default-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`, `Cache-Control: no-store`, `Cross-Origin-Resource-Policy: same-origin`, `Cross-Origin-Opener-Policy: same-origin`; cabeçalhos `Access-Control-*` são removidos.

| Rota | Resposta |
| --- | --- |
| `GET /` | HTML mínimo, sem script nem URL externa, informando que a interface (I5b) não existe. |
| `GET /api/v1/health` | `Health`: `status`, `read_only`, `version` dinâmica, `experimental_evaluation`. |
| `GET /api/v1/about` | `About`: versão, Python, esquemas suportados (manifesto 1–3, quality 1, resources 1, report 1), `limits` em quatro categorias, `known_limitations`, `warnings_and_limitations`. |
| `GET /api/v1/overview` | `Overview`: entradas totais/válidas/inválidas, `catalog_truncated`, contagem por estado (incl. `invalid`), por estado do par, `reports_considered`, `inconsistencies_total`, vereditos técnicos por verificação (`technical_integrity_only: true`), nota de que não são CA-*. |
| `GET /api/v1/sessions` | `SessionPage`: `state`, `report_status`, `search` (prefixo `[0-9a-f-]{1,36}`), `limit` (1–200, padrão 50), `offset` (≥ 0); parâmetros desconhecidos ou repetidos → 400. Itens: `session_id`, `status`, `state`, `manifest_schema_version`, `created_at`, `stop_reason`, `report_pair_status`, `error` sanitizado. |
| `GET /api/v1/sessions/{id}` | `SessionDetail`: 400 id inválido, 404 inexistente; para diretório inválido, `status: invalid` + `error`. Para válido: `manifest` (projeção sem `sessions_root`), `artifacts_availability` (`present`/`absent`/`unsafe`/`unknown`, por `lstat`), `report_pair`, `report_projection` ou `null` + `report_unavailable_reason` + `fallback_note`, `media_info`. |
| `GET/HEAD /api/v1/sessions/{id}/media` | Vídeo da sessão: `200`/`206`/`416`, `Accept-Ranges`, `Content-Range`, `Content-Disposition: inline`; `409 session_active` para `recording`/`stopping`; `404 media_not_available` para v1, ausente, não regular, link ou contêiner não suportado. |
| `GET /api/v1/openapi.json` | Contrato OpenAPI (apenas operações `get`). |

Envelope de erro: `{"error": {"code": ..., "message": ...}}`, sem eco da entrada, stack trace ou caminho. Erro inesperado → `500 internal_error`; resposta acima de `max_response_bytes` → `500 response_too_large`; parâmetros inválidos → `400 invalid_parameter`; rota inexistente → `404 not_found`.

## 8. Arquivos criados e modificados

Criados: `docs/I5_AUTHORIZATION.md` (sessão anterior; conteúdo idêntico à autorização vigente), `docs/I5A_IMPLEMENTATION_REPORT.md`, `requirements-dashboard.txt` (sessão anterior), `src/neuropilot_local/dashboard_schemas.py` (rascunho da sessão anterior, ajustado nesta), `dashboard_service.py`, `dashboard_api.py`, `dashboard_server.py`, `tests/test_dashboard_service.py`, `tests/test_dashboard_api.py`, `tests/test_dashboard_cli.py`.

Modificados (localizados): `src/neuropilot_local/cli.py` (subcomando e `_dashboard`; nenhum comando anterior alterado), `AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`, `docs/DEVELOPMENT_LOG.md`.

## 9. Evidências RED, GREEN e REFACTOR

- **RED 1 (coleta):** testes escritos antes dos módulos → `ModuleNotFoundError: No module named 'neuropilot_local.dashboard_service'` / `dashboard_api`; `2 errors during collection`.
- **RED 2 (esqueletos com nomes públicos levantando `NotImplementedError`):** `85 failed, 3 passed, 70 errors in 2.37s` (158 testes). Os 3 aprovados: `test_previous_commands_are_still_registered`, `test_cli_has_no_top_level_dashboard_imports`, `test_previous_commands_work_without_dashboard_dependencies` (comportamentos já garantidos pela baseline e que deviam continuar valendo).
- **GREEN:** serviço `63 passed`, API `72 passed`, CLI `23 passed`; suíte completa `885 passed in 7.08s`. Correções de teste feitas durante o GREEN (não de produto): `stop_reason` sintético inválido (`ffmpeg` → `error`, motivo aceito pelo manifesto); adulterações de `report.json` ajustadas para continuarem rederiváveis em Markdown (senão o par nem seria `consistent`); fechamento garantido dos pipes do subprocesso em caminho de falha (`ResourceWarning`).
- **Correção de produto no GREEN:** rotas GET+HEAD no mesmo `api_route` geravam `operation_id` duplicado no OpenAPI (`UserWarning`, erro com `-W error`); HEAD passou a ser registrado separadamente, fora do esquema.
- **REFACTOR:** conjunto constante de cabeçalhos gerenciados no middleware; verificação AST de importações não usadas (nenhuma, exceto o fixture autouse reaproveitado intencionalmente em `test_dashboard_api.py`). Suíte repetida 3 vezes: `885 passed in 7.01s`, `6.94s`, `7.05s`.

## 10. Resultados dos testes

- Anteriores: 727, sem modificação (nenhum arquivo de teste anterior alterado).
- Novos: **158** (`test_dashboard_service.py` 63, `test_dashboard_api.py` 72, `test_dashboard_cli.py` 23, contando parametrizações).
- Total: **885 passed** com `-W error`.
- Barreiras: o `conftest.py` existente bloqueia subprocessos e conexões; os testes de serviço/API acrescentam bloqueio de `shutil.which`, `shutil.disk_usage` e `subprocess.run`. Testes de API usam `httpx.ASGITransport` (memória, sem socket). Só os testes de integração reabrem conexões, com asserção de destino loopback, e um subprocesso do próprio `dashboard` sobre `tmp_path`.
- Cobertura temática: manifestos v1/v2/v3, catálogo vazio, entradas inválidas (não UUID, sem manifesto, JSON corrompido, link simbólico, nome com segredo), relatórios ausentes/inválidos/`mismatch`/`missing_markdown`/de outra sessão, projeção allowlisted e sanitização com segredos fictícios, preservação de `null`, versão dinâmica, métodos não permitidos, `Host`/origem, limites de leitura/entradas/resposta/paginação, ausência de efeitos colaterais (snapshot de conteúdo e `mtime_ns` de toda a árvore), dependências opcionais, compatibilidade dos comandos anteriores, mídia (`200`/`HEAD`/`206`/`416`/`409`, FIFO, ausente, contêiner não suportado) e encerramento ordenado (thread com `stop()`, com porta liberada ao final; processo real do comando com SIGINT e SIGTERM, código 0 em menos de 10 s).
- Não há medição de cobertura de código nem benchmark.

## 11. Preservação dos módulos protegidos

`git diff --stat aac8c10 --` sobre `storage.py`, `manifest.py`, `quality.py`, `resources.py`, `report.py`, `recorder.py`, `session.py`, `paths.py`, `json_io.py`, `config.py`, `errors.py`, `__init__.py`, `requirements.txt`, `.gitignore`, todos os testes anteriores (incl. `conftest.py`), `docs/` rastreados (auditorias e planos históricos), `src/controller/` e `src/dataset/` → **sem saída** (nenhuma alteração). `docs/I5_PLAN.md` e `docs/I5_PLAN_draft.md` não são rastreados; preservação evidenciada por contagem de linhas e SHA-256 (§1) e por não terem sido editados nesta sessão.

## 12. Desvios do planejamento

1. **Checkpoint A sem evidência** (§5): instalação feita em sessão anterior sem registro persistido.
2. **Testes opcionais em `test_dashboard_cli.py`:** o plano citava `tests/test_dashboard_cli_optional.py`; a autorização (§12) lista apenas três arquivos de teste, então esses testes ficaram em `test_dashboard_cli.py`.
3. **Sem rota `report/markdown`:** opcional na autorização ("eventuais"); omitida para não servir Markdown bruto. O conteúdo equivalente está na projeção de `report.json`.
4. **Sem `--static-dir`:** nenhum build existe e o frontend não está autorizado; `/` serve página mínima. Elimina a superfície de servir diretórios.
5. **`TestClient` do Starlette não usado:** com `httpx` 0.29 ele emite `StarletteDeprecationWarning` (erro com `-W error`) e pede `httpx2`, não autorizado. Os testes usam `httpx.ASGITransport`.
6. **Encerramento por sinal:** Uvicorn re-levanta SIGINT/SIGTERM após o shutdown (o processo terminaria por sinal/130). `dashboard_server` sobrescreve `capture_signals` para encerrar com código 0 — depende de API interna do Uvicorn 0.56.0 fixado.
7. **`opentelemetry-api`** foi adicionada por ser dependência obrigatória do FastAPI 0.167.0 (não prevista nominalmente no plano).
8. **Códigos de erro adicionais** além do envelope do plano: `invalid_parameter`, `host_not_allowed`, `origin_not_allowed`, `not_found`, `media_not_available`, `internal_error`.
9. **Artefatos inspecionados apenas por `lstat`:** `quality`/`resources` aparecem como `present` sem garantia de conteúdo válido (a validade vem de `report.json`).

## 13. Limitações e dívidas técnicas

- **`I4B-06` (herdada, aceita):** `SessionStorage.read` sem limite próprio; leitura prévia limitada e janela residual entre as leituras. O dashboard também usa `SessionStorage._session_dir`.
- **Acoplamento a nomes privados de `report.py`** (`_REDACTIONS`, `_read_file`, `_open_regular`, `_valid_document`) — reuso somente leitura, sem alteração; uma mudança futura nesses nomes quebrará o dashboard (coberto pelos testes).
- **Sem transação conjunta** entre `report.json`/`report.md`; `report.json` é relido e revalidado após `verify_report_pair`, mas a substituição concorrente entre leituras não é excluída.
- **Custo por consulta:** `sessions` e `overview` leem até `max_catalog_entries` manifestos e pares de relatório (até 64 MiB cada arquivo) por requisição, sem cache; a enumeração de nomes da raiz não é limitada. A paginação não reduz leitura.
- **Sem lock do gravador:** processos locais concorrentes podem alterar arquivos durante a consulta; sem proteção absoluta. Mídia: se o arquivo encolher durante o streaming, a resposta termina antes do `Content-Length` anunciado.
- **Logs locais:** erros inesperados são registrados pelo Uvicorn/Starlette no `stderr` do terminal local (com traceback); não chegam à resposta HTTP.
- **Validação de `Host`/origem** cobre DNS rebinding e requisições cross-site de navegador; não protege contra outros processos/usuários locais com acesso ao loopback.
- **Sanitização heurística** (mesmas regras do I4b), mitigada pela allowlist; textos cortados em 1024 caracteres.
- **Compatibilidade de MKV/H.264** em navegadores não verificada (sem navegador, sem vídeo decodificável nos testes).
- **OpenAPI `info.version`** é fixado na criação da aplicação (as respostas usam a versão dinâmica).

## 14. Verificações não realizadas

| Verificação | Motivo |
| --- | --- |
| Checkpoint A (inventário, `pip check`, suíte e dry-run pré-instalação) | Instalação já ocorrera em sessão anterior sem registro (§5). |
| Reprodução em navegador real, compatibilidade MKV/H.264 | Navegadores e frontend fora do I5a; sem vídeo real. |
| Uso com gravações reais / `data/sessions/` | Proibido pela autorização. |
| Bind IPv6 `::1` real | Validado apenas em `validate_server_config`; os testes de integração usam `127.0.0.1`. |
| Concorrência com gravação/análise/relatório simultâneos | Não exercitada; documentada como limitação. |
| Desempenho com catálogos grandes (2000 entradas, arquivos de 64 MiB) | Sem benchmark; limites testados com valores pequenos em fronteira. |
| Cobertura de código | Ferramenta não instalada; não estimada. |

## 15. Restrições preservadas

Sem acesso a `data/sessions/`, `configs/local/`, gravações privadas ou credenciais; sem captura, sensores, GPU, FFmpeg/FFprobe; sem controle, pilotagem, treinamento ou datasets; sem avaliação experimental (`experimental_evaluation = not_evaluated` em todas as respostas); sem instalação nesta sessão; sem Node.js/npm/Playwright/navegadores; sem alteração do sistema operacional; sem I5b/I6; versão 0.5.0; sem commit, fetch, pull ou push. Nenhuma rede externa foi usada nesta sessão.

## 16. Estado final do Git (Checkpoint C)

Observado pelo agente após a redação dos documentos (o próprio relatório já está entre os não rastreados):

```text
$ PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider
885 passed in 7.19s
$ neuropilot/bin/python -m pip check
No broken requirements found.
$ git diff --check            → sem saída (rc=0)
$ git diff --check aac8c10    → sem saída (rc=0)
$ git status --short
 M AGENTS.md
 M README.md
 M ROADMAP.md
 M docs/ARCHITECTURE.md
 M docs/DEVELOPMENT_LOG.md
 M docs/REQUIREMENTS.md
 M src/neuropilot_local/cli.py
?? docs/I5A_IMPLEMENTATION_REPORT.md
?? docs/I5_AUTHORIZATION.md
?? docs/I5_PLAN.md
?? docs/I5_PLAN_draft.md
?? requirements-dashboard.txt
?? src/neuropilot_local/dashboard_api.py
?? src/neuropilot_local/dashboard_schemas.py
?? src/neuropilot_local/dashboard_server.py
?? src/neuropilot_local/dashboard_service.py
?? tests/test_dashboard_api.py
?? tests/test_dashboard_cli.py
?? tests/test_dashboard_service.py
$ git rev-parse HEAD
aac8c10e7858d75b8a78f9fe4b1c5c054516b57d
```

- Arquivos não rastreados (não cobertos por `git diff --check`): verificados por script — nenhum espaço/tabulação final e todos terminam com quebra de linha. Todos aparecem como `??`, portanto não são ignorados pelo `.gitignore`.
- Links relativos dos sete documentos alterados/criados: 132 verificados (arquivo e âncora), 0 problemas.
- 727 testes anteriores preservados; 158 novos; nenhuma regressão; módulos protegidos sem diff (§11); `requirements.txt` preservado; planos I5 preservados; `__version__ = "0.5.0"`; `experimental_evaluation = "not_evaluated"` constante em todos os contratos; snapshot de conteúdo e `mtime_ns` das fixtures inalterado após as consultas (testes de ausência de efeitos colaterais).
- Nenhum commit, stage, fetch, pull ou push.

## 17. Pendências para auditoria independente

1. Decidir sobre a ausência de evidência do Checkpoint A (§5) e se as evidências indiretas bastam.
2. Revisar a allowlist (`REPORT_SPEC`/`MANIFEST_SPEC`) contra `report._Builder` e a sanitização de textos.
3. Revisar o middleware (`Host`, origem, `Sec-Fetch-Site`, métodos, cabeçalhos) e a ausência de CORS.
4. Revisar o streaming de mídia (`Range`, descritores, sessões ativas) e o acoplamento a nomes privados de `report.py` e à API interna do Uvicorn (`capture_signals`).
5. Avaliar os desvios §12 (sem Markdown, sem `--static-dir`, `opentelemetry-api`, `ASGITransport`).
6. Reproduzir a suíte (`885 passed`) e as verificações do Checkpoint C.
7. Persistir o parecer integral em `docs/I5A_AUDIT.md` antes de qualquer correção (`AGENTS.md`).
