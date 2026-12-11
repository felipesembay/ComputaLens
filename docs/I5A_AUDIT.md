# NeuroPilot — Relatório de Auditoria Independente do I5a (Backend do Dashboard Local)

- **Escopo auditado:** implementação sintética do **I5a — Backend do Dashboard Local** ([requirements-dashboard.txt](../requirements-dashboard.txt), [dashboard_schemas.py](../src/neuropilot_local/dashboard_schemas.py), [dashboard_service.py](../src/neuropilot_local/dashboard_service.py), [dashboard_api.py](../src/neuropilot_local/dashboard_api.py), [dashboard_server.py](../src/neuropilot_local/dashboard_server.py), integração localizada em [cli.py](../src/neuropilot_local/cli.py), 158 casos sintéticos em [test_dashboard_service.py](../tests/test_dashboard_service.py), [test_dashboard_api.py](../tests/test_dashboard_api.py) e [test_dashboard_cli.py](../tests/test_dashboard_cli.py), e reconciliação documental) sobre o commit-base `aac8c10e7858d75b8a78f9fe4b1c5c054516b57d` (`main`, versão `0.5.0`).
- **Natureza da auditoria:** estritamente somente leitura; nenhum arquivo do repositório foi criado, editado ou preparado no Git durante a auditoria, nenhuma dependência foi alterada e nenhum artefato privado (`data/sessions/`, `configs/local/`, credenciais), captura, FFmpeg/FFprobe, sensor ou rede externa foi acessado.
- **Separação de categorias de evidência:**
  - **Observado pelo auditor:** comandos de terminal, suíte de testes (`885 passed`), auditoria de pacotes, reproduções sintéticas em memória/`TemporaryDirectory` e inspeção integral linha a linha de todos os documentos, módulos e testes listados nas Seções 2–5.
  - **Evidência fornecida pelo operador (não reproduzida historicamente):** execução prévia `727 passed in 4.53s` antes do I5a, disponibilidade de Node.js `22.18.0`, npm `10.9.3`, Chrome/Firefox e alinhamento `0 / 0` com `origin/main`.
  - **Evidência histórica reportada pelo implementador:** ciclo RED → GREEN → REFACTOR, Checkpoint B pré-código (`727 passed in 4.32s`) e mtimes de `site-packages` reportados em [I5A_IMPLEMENTATION_REPORT.md](I5A_IMPLEMENTATION_REPORT.md).

---

## 1. Resumo executivo

**Parecer:** **`APPROVED WITH MINOR CHANGES`**

A implementação do **I5a** é enxuta, bem estruturada, 100% aderente ao modo somente leitura/loopback e preserva integralmente a baseline `aac8c10` (versão `0.5.0`, todos os **727 testes anteriores**, todos os **111 pacotes** de [requirements.txt](../requirements.txt) nas versões exatas e **zero alterações** em módulos, testes ou documentos protegidos). Diferentemente das sessões anteriores, o launcher funcionou integralmente nesta auditoria, permitindo **reprodução mecânica independente** dos **885 testes aprovados com `-W error`** (`727` anteriores + `158` novos).

Não foram identificados defeitos **CRITICAL** nem **HIGH**. Foram identificados **2 achados MEDIUM** e **2 achados LOW**:

- **`I5A-01` (MEDIUM — violação documental parcial da Seção 4 da autorização / `RNF-09`):** reconciliação incompleta em [README.md](../README.md#L36) ([L187](../README.md#L187)), [ROADMAP.md](../ROADMAP.md#L22) e [REQUIREMENTS.md](REQUIREMENTS.md#L68), que mantêm afirmações contraditórias de que *"Nenhuma dependência foi instalada"*, de que o versionamento do I4b *"aguarda aprovação humana"* e de que *"I5 e I6 permanecem não autorizados"*.
- **`I5A-02` (MEDIUM — defeito funcional comprovado entre bind loopback e middleware `Host`):** `validate_server_config`, a CLI (`--help`) e o [README.md](../README.md#L172) aceitam e anunciam qualquer endereço loopback em `127.0.0.0/8` (ex.: `127.0.0.2`, inclusive testado em [test_dashboard_cli.py](../tests/test_dashboard_cli.py#L115)), mas `LocalSecurityMiddleware` ([dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L70)) fixa apenas `127.0.0.1`, `localhost` e `[::1]` (com comparação sensível a maiúsculas), fazendo o servidor rejeitar com `400 host_not_allowed` requisições dirigidas à própria `server.url` que ele acabou de anunciar.
- **`I5A-03` (LOW):** exceções `OSError`/`NeuroPilotError` durante `server.serve()` escapam da sanitização de caminhos do host em [cli.py](../src/neuropilot_local/cli.py#L98) ([L201](../src/neuropilot_local/cli.py#L201)).
- **`I5A-04` (LOW):** `LocalSecurityMiddleware._refuse` ([dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L73-L80)) envia corpo não vazio na mensagem ASGI `http.response.body` em recusas `400`/`403` de requisições `HEAD` (mitigado no fio pelo `h11_impl` do Uvicorn `0.56.0`, mas inconsistente com a invariante ASGI declarada pela classe).
- **Checkpoint A (`INCOMPLETE — Historical evidence unavailable`):** o desvio processual de ausência de registro pré-instalação é **tecnicamente aceitável** pelas fortes evidências mecânicas atuais (111/111 versões de [requirements.txt](../requirements.txt) intactas, 0 conflitos em `pip check`, 727 testes da baseline preservados), ficando sua aceitação formal sujeita à decisão humana do operador.

---

## 2. Baseline efetivamente verificada

Valores **observados diretamente pelo auditor** nesta sessão:

| Item | Valor verificado pelo auditor | Conformidade |
| --- | --- | --- |
| Diretório de trabalho (`pwd`) | `/home/felipe/Projeto/NeuroPilot` (`~/Projeto/NeuroPilot`) | OK |
| Commit-base (`git rev-parse HEAD`) | `aac8c10e7858d75b8a78f9fe4b1c5c054516b57d` (`aac8c10`) | OK |
| Python (`neuropilot/bin/python --version`) | `Python 3.12.3` | OK |
| Versão da aplicação ([__init__.py](../src/neuropilot_local/__init__.py#L3)) | `__version__ = "0.5.0"` (SHA-256 `be38ad2e…baad`, sem diff) | OK (`A05`) |
| Arquivos modificados rastreados (`git status --short`) | **7** (`AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/DEVELOPMENT_LOG.md`, `docs/REQUIREMENTS.md`, `src/neuropilot_local/cli.py`) | OK (§12 autorização) |
| Arquivos novos não rastreados (`git status --short --untracked-files=all`) | **12** antes da persistência desta auditoria (10 novos do I5a + os 2 planos preexistentes `docs/I5_PLAN.md` e `docs/I5_PLAN_draft.md`) | OK (§2 e §12 autorização) |
| Preservação de [requirements.txt](../requirements.txt) | 111 linhas, SHA-256 `e80abf64f95c89a7c2835209d5f009ccf752aed5eca9d8d8a6573e14c4bd0688`, `git diff --exit-code aac8c10` = `0` | OK (`Q2`) |
| Preservação de [I5_PLAN.md](I5_PLAN.md) | 348 linhas, SHA-256 `b0cc6807b7860f902becc0d7d4e5a7992972c215f1bfa805b2926053b3498c03` | OK (§2 e §13 autorização) |
| Preservação de [I5_PLAN_draft.md](I5_PLAN_draft.md) | 406 linhas, SHA-256 `5feda02b574fe2b23c2522e336db8191ef0020fec1299150409e06ba92f055f6` | OK (§2 e §13 autorização) |
| Suíte anterior isolada (`--ignore` nos 3 arquivos novos) | **`727 passed in 5.12s`** (`-W error -p no:cacheprovider`) | OK (`Q8`) |
| Novos testes isolados (3 arquivos `test_dashboard_*.py`) | **`158 passed in 3.46s`** (`63` service + `72` api + `23` cli) | OK |
| Suíte completa (`pytest -q -W error -p no:cacheprovider`) | **`885 passed in 8.17s`** | OK |

---

## 3. Verificações executadas e não executadas

### 3.1 Verificações independentes executadas pelo auditor

| Verificação | Comando / Método executado | Resultado observado |
| --- | --- | --- |
| Estado da árvore Git | `git status --short` e `git status --short --untracked-files=all` | 7 modificados (`M`), 12 não rastreados (`??`), 0 no stage, 0 alterações inesperadas |
| Revisão `HEAD` | `git rev-parse HEAD` | `aac8c10e7858d75b8a78f9fe4b1c5c054516b57d` |
| Estatística de diff contra baseline | `git diff --stat aac8c10` | `7 files changed, 93 insertions(+), 10 deletions(-)` |
| Higiene de formatação (rastreados) | `git diff --check` e `git diff --check aac8c10` | Código `0`, sem saída |
| Higiene de formatação (12 não rastreados) | Verificação em Python (espaços/tabs finais, CRLF, `\n` final) | `0` problemas nos 12 arquivos |
| Links relativos Markdown | Verificação em Python nos 10 documentos Markdown do escopo | `170` links locais verificados, `0` quebrados |
| Integridade de dependências | `neuropilot/bin/python -m pip check` | `No broken requirements found.` (código `0`) |
| Inventário de pacotes e metadados | `pip list --format=json` + `importlib.metadata` | `122` pacotes (`111` base + `10` dashboard + `pip==26.3`), `0` divergências de versão |
| Suíte completa com avisos como erro | `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider` | **`885 passed in 8.17s`** (código `0`) |
| Preservação mecânica dos 727 anteriores | `pytest -q -W error -p no:cacheprovider --ignore=tests/test_dashboard_*.py` | **`727 passed in 5.12s`** (código `0`) |
| Contagem e execução dos 158 novos | `pytest` sobre `test_dashboard_service.py` (63), `test_dashboard_api.py` (72), `test_dashboard_cli.py` (23) | **`158 passed in 3.46s`** (código `0`) |
| Preservação dos arquivos protegidos | `git diff --exit-code aac8c10 -- <40 arquivos protegidos>` + `ls -la src/controller src/dataset` | Código `0`, sem saída; `src/controller/` e `src/dataset/` vazios |
| Projeção sintética v1/v2/v3 | Validação cruzada `report_session` → `DashboardService` → `dashboard_schemas` em `TemporaryDirectory` | 4 relatórios sintéticos (v1, v2, v3 completo, v3 sem `quality.json`) projetados com `projection_notes == []` |
| Verificação empírica HTTP/ASGI | Teste somente leitura em `TemporaryDirectory` para `127.0.0.2`, `HEAD` com recusa e `NativeTelemetry.enabled()` | Reproduziu `I5A-02` (`400` em `127.0.0.2`), `I5A-04` (corpo ASGI em `HEAD`) e confirmou `NativeTelemetry.enabled() == False` |
| Leitura documental e de código | Leitura integral dos 11 documentos obrigatórios (+ `I4B_AUDIT.md`), 5 arquivos de código, 3 de testes e contratos protegidos | 100% concluída |

### 3.2 Verificações não executadas e motivos

| Verificação não executada | Motivo |
| --- | --- |
| Sincronismo remoto (`git fetch`) | Expressamente proibido pela Seção 12 (*"Não realizar stage, commit, fetch, pull ou push"*). |
| Reconstrução do Checkpoint A por reinstalação | Expressamente proibido pela Seção 6 (*"Não desinstale ou reinstale dependências para tentar reconstruir evidências históricas"*). |
| Consulta a `data/sessions/` ou `configs/local/` | Expressamente proibido pela Seção 12 (proteção de artefatos privados). |
| Reprodução de vídeo real em navegador / compatibilidade MKV/H.264 | Fora do escopo do I5a (sem frontend, sem navegadores, uso exclusivo de bytes sintéticos conforme `A04`). |
| Execução de FFmpeg, FFprobe, captura X11 ou sensores | Expressamente proibido pela Seção 12. |
| Cobertura percentual de código (`pytest-cov`/`coverage`) | Ferramenta não instalada no ambiente virtual e instalação proibida. |

---

## 4. Matriz Q1–Q8

| ID | Decisão aprovada | Evidência concreta (arquivos e linhas) | Classificação |
| --- | --- | --- | --- |
| **Q1** | Stack backend: FastAPI, Pydantic v2, Uvicorn sem extras em Python 3.12.3; stack frontend aprovada apenas arquiteturalmente para o futuro I5b. | [requirements-dashboard.txt](../requirements-dashboard.txt#L6-L8) (`fastapi==0.167.0`, `pydantic==2.14.4`, `uvicorn==0.56.0` sem `[standard]`); [dashboard_schemas.py](../src/neuropilot_local/dashboard_schemas.py#L13-L33); [dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L14-L18); [dashboard_server.py](../src/neuropilot_local/dashboard_server.py#L19). Nenhum diretório `frontend/`, `package.json`, `node_modules` ou pacote Node instalado (verificado em `ls -la`). Frontend reservado ao I5b. | **COMPLIANT** |
| **Q2** | Criar `requirements-dashboard.txt`, preservar `requirements.txt` integralmente e registrar versões efetivamente resolvidas. | [requirements-dashboard.txt](../requirements-dashboard.txt#L1-L16) fixa 3 diretas + 7 transitivas com `==`; [requirements.txt](../requirements.txt) intacto (`git diff --exit-code aac8c10 -- requirements.txt` = `0`, SHA-256 `e80abf64…0688`). Ressalva apenas processual quanto ao registro histórico do Checkpoint A (ver Seção 6). | **COMPLIANT WITH LIMITATION** *(processo Checkpoint A)* |
| **Q3** | `report.json` como fonte canônica; quando ausente/inválido/inconsistente, apresentar apenas metadados administrativos seguros e disponibilidade; reutilizar contratos existentes sem reimplementar o Report Builder. | `DashboardService._report` ([dashboard_service.py](../src/neuropilot_local/dashboard_service.py#L414-L433)) exige `verify_report_pair == "consistent"`, relê com limite, valida via `_valid_document` e confere `report_id == session_id` e `session.session_id == session_id`; fora disso retorna `report_projection = None`, `FALLBACK_NOTE` ([L50-L52](../src/neuropilot_local/dashboard_service.py#L50-L52)), `_manifest_projection` ([L504-L510](../src/neuropilot_local/dashboard_service.py#L504-L510)) e `_artifacts` por `lstat` ([L453-L478](../src/neuropilot_local/dashboard_service.py#L453-L478)). | **COMPLIANT** |
| **Q4** | Exclusivamente estatísticas computacionais genéricas já consolidadas em `report.json`; sem `resources/series`, sem leitura temporal de `resources.jsonl`, downsampling ou processamento de quadros. | `REPORT_SPEC["resources"]` ([dashboard_service.py](../src/neuropilot_local/dashboard_service.py#L192-L205)) projeta apenas o bloco consolidado de `report.json`. `quality.json` e `resources.jsonl` só sofrem `os.lstat` ([L458](../src/neuropilot_local/dashboard_service.py#L458)), comprovado por `chmod(0)` em [test_dashboard_service.py](../tests/test_dashboard_service.py#L419-L431). Rota `resources/series` ausente e retorna `404` ([test_dashboard_api.py](../tests/test_dashboard_api.py#L135-L139)). | **COMPLIANT** |
| **Q5** | No futuro I5b, versionar código-fonte e lockfile do frontend, sem builds/`node_modules`; não criar frontend nesta etapa. | Nenhum arquivo de frontend criado nesta etapa; `/` serve apenas `INDEX_HTML` estático mínimo offline ([dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L42-L54)). Políticas de `frontend/package-lock.json` e `.gitignore` legitimamente diferidas ao I5b. | **DEFERRED AS AUTHORIZED** |
| **Q6** | Playwright reservado ao I5b (avaliando Chrome local antes de instalar navegadores); não instalar Playwright nesta etapa. | Playwright não instalado em Python (`pip list`) nem via Node; nenhum navegador executado. | **DEFERRED AS AUTHORIZED** |
| **Q7** | Subcomando `dashboard`: porta padrão `8765`, host padrão `127.0.0.1`, bind exclusivamente loopback, primeiro plano, sem abrir navegador, porta `0` para testes e portas não privilegiadas (`1024–65535`). | [cli.py](../src/neuropilot_local/cli.py#L61-L71), [L82-L100](../src/neuropilot_local/cli.py#L82-L100); [dashboard_server.py](../src/neuropilot_local/dashboard_server.py#L26-L56), [L74-L112](../src/neuropilot_local/dashboard_server.py#L74-L112). Suporte a `--static-dir` não implementado (sem exposição do filesystem). **Ressalva (`I5A-02`):** endereços `127.0.0.0/8` diferentes de `127.0.0.1` fazem bind e anunciam URL, mas são recusados com `400` pelo middleware `Host`. | **PARTIALLY COMPLIANT** *(`I5A-02`)* |
| **Q8** | Preservar commit-base `aac8c10`, versão `0.5.0` e os 727 testes existentes. | `HEAD` = `aac8c10e7858d75b8a78f9fe4b1c5c054516b57d`; `__version__ == "0.5.0"` ([__init__.py](../src/neuropilot_local/__init__.py#L3)); `727 passed in 5.12s` verificados isoladamente pelo auditor sem nenhuma modificação nos arquivos de teste anteriores. | **COMPLIANT** |

---

## 5. Matriz A01–A06

| ID | Ajuste arquitetural | Evidência concreta (arquivos e linhas) | Classificação |
| --- | --- | --- | --- |
| **A01** | Importações localizadas; os 7 comandos anteriores funcionando sem FastAPI/Pydantic/Uvicorn; erro claro, sanitizado e documentado quando ausentes. | [cli.py](../src/neuropilot_local/cli.py#L10-L18) não importa `dashboard_*` no topo; `_dashboard` ([L82-L90](../src/neuropilot_local/cli.py#L82-L90)) importa `dashboard_server` localmente e captura `ImportError` para `DASHBOARD_DEPENDENCIES`, retornando `1` com `DASHBOARD_MISSING` sem traceback. [dashboard_service.py](../src/neuropilot_local/dashboard_service.py#L14-L35) usa apenas stdlib e módulos internos. Ressalva menor `I5A-03` em erro de runtime durante `server.serve()`. | **COMPLIANT WITH LIMITATION** *(`I5A-03`)* |
| **A02** | Nunca retornar `report.json` ou `manifest.json` bruto; contratos Pydantic v2, allowlists explícitas e sanitização; conteúdo tratado como não confiável; sem expor caminhos absolutos, credenciais ou diagnósticos brutos. | Modelos imutáveis com `extra="forbid"` em [dashboard_schemas.py](../src/neuropilot_local/dashboard_schemas.py#L29-L33); `REPORT_SPEC`, `EXECUTION_SPEC`, `MANIFEST_SPEC` e `_Projector` em [dashboard_service.py](../src/neuropilot_local/dashboard_service.py#L153-L309); sanitização `clean()` ([L111-L120](../src/neuropilot_local/dashboard_service.py#L111-L120)) removendo caracteres de controle, `<raiz>`, caminhos absolutos e padrões de segredos; envelope de erro sem eco em [dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L57-L63), [L146-L165](../src/neuropilot_local/dashboard_api.py#L146-L165). | **COMPLIANT** |
| **A03** | Consumir exclusivamente metadados administrativos, relatórios genéricos de integridade e estatísticas consolidadas; sem novas análises, quadros, avaliação de pilotagem, séries temporais ou treinamento. | Verificado integralmente nos 4 módulos `dashboard_*`: zero chamadas a `ffmpeg`/`ffprobe`/`psutil`/`nvidia-smi`/`mss`, zero parsing de `quality.json` ou `resources.jsonl`, zero código de controle, pilotagem ou ML. | **COMPLIANT** |
| **A04** | Reprodução multimídia genérica, manual e somente leitura; não prometer compatibilidade universal com MKV/H.264; sem transcodificação/remux; testes apenas com fixtures sintéticas genéricas. | `COMPATIBILITY_NOTE` ([dashboard_service.py](../src/neuropilot_local/dashboard_service.py#L48-L49)); `MediaFile` + `parse_range` + `open_media` ([L313-L361](../src/neuropilot_local/dashboard_service.py#L313-L361), [L647-L665](../src/neuropilot_local/dashboard_service.py#L647-L665)) usando `os.pread` em blocos de 128 KiB e `_open_regular` (`O_NOFOLLOW \| O_NONBLOCK` + `S_ISREG`); rota `/api/v1/sessions/{id}/media` ([dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L206-L237)). UI do player `<video>` reservada ao I5b. | **COMPLIANT** |
| **A05** | Consultar dinamicamente `__version__`; preservar `0.5.0` durante I5a e I5b; `0.6.0` somente no encerramento completo do I5. | `current_version()` ([dashboard_service.py](../src/neuropilot_local/dashboard_service.py#L106-L108)) consulta `import_module(__package__).__version__` a cada chamada de `health()` e `about()`; [__init__.py](../src/neuropilot_local/__init__.py#L3) mantido em `"0.5.0"`. (`openapi.json` fixa `info.version` na criação do app em `create_app`, limitação menor documentada pelo implementador.) | **COMPLIANT** |
| **A06** | Distinguir limites de leitura, quantidade de entradas, tamanho das respostas, paginação e limitações herdadas; preservar e documentar `I4B-06`; não apresentar paginação como limite de leitura nem garantias não demonstradas. | `DashboardLimits` ([dashboard_service.py](../src/neuropilot_local/dashboard_service.py#L87-L104)), schemas `ReadLimits`/`CatalogLimits`/`ResponseLimits`/`PaginationLimits` ([dashboard_schemas.py](../src/neuropilot_local/dashboard_schemas.py#L51-L79)), `KNOWN_LIMITATIONS` ([dashboard_service.py](../src/neuropilot_local/dashboard_service.py#L54-L69)) e `about()` ([L546-L566](../src/neuropilot_local/dashboard_service.py#L546-L566)). | **COMPLIANT** |

---

## 6. Parecer sobre o Checkpoint A

- **Classificação:** **`INCOMPLETE — Historical evidence unavailable`**
- **Fatos verificados:** conforme relatado com transparência pelo implementador em [I5A_IMPLEMENTATION_REPORT.md](I5A_IMPLEMENTATION_REPORT.md#5-checkpoints-a-b-e-c), a instalação dos pacotes de [requirements-dashboard.txt](../requirements-dashboard.txt) ocorreu em uma sessão anterior interrompida antes da persistência do relatório, sem registro salvo do `git status`, `pip check`, `pip list --format=freeze`, `--dry-run` e execução formal da suíte imediatamente antes do comando `pip install`.
- **Avaliação técnica das evidências substitutivas verificadas independentemente pelo auditor:**
  1. [requirements.txt](../requirements.txt) é byte a byte idêntico ao commit-base `aac8c10` (`111` pacotes fixados com `==`, SHA-256 `e80abf64…0688`).
  2. A inspeção via `importlib.metadata` executada pelo auditor comprovou **correspondência exata de 100% (`111/111`, zero divergências)** entre todas as versões fixadas em [requirements.txt](../requirements.txt) e as versões atualmente instaladas em `neuropilot/`.
  3. A união disjunta de [requirements.txt](../requirements.txt) (`111` pacotes) + [requirements-dashboard.txt](../requirements-dashboard.txt) (`10` pacotes, interseção vazia) + `pip==26.3` (`1` pacote) totaliza exatamente os **`122` pacotes** presentes em `neuropilot/bin/python -m pip list --format=json`, demonstrando que nenhum pacote extra oculto permaneceu instalado e nenhuma versão fixada na baseline sofreu upgrade, downgrade ou remoção.
  4. `neuropilot/bin/python -m pip check` retorna `No broken requirements found.`, o operador havia confirmado `727 passed in 4.53s` antes do I5a, o implementador registrou `727 passed in 4.32s` no Checkpoint B pós-instalação e o auditor reproduziu independentemente `727 passed in 5.12s` (suíte anterior) e `885 passed in 8.17s` (suíte total).
- **Recomendação do auditor:** embora mtimes em `site-packages` sejam apenas indícios auxiliares, a prova algébrica do inventário atual (`111 + 10 + 1 = 122`, com `0` divergências em relação a [requirements.txt](../requirements.txt)) comprova materialmente que a integridade do ambiente foi preservada. **Recomenda-se ao operador humano aceitar formalmente este desvio histórico de processo**, sem desinstalar nem reinstalar pacotes. A decisão final cabe exclusivamente à aprovação humana.

---

## 7. Auditoria das dependências

Auditoria mecânica executada sobre [requirements.txt](../requirements.txt), [requirements-dashboard.txt](../requirements-dashboard.txt), `pip list --format=json` e `importlib.metadata`:

| Pacote em `requirements-dashboard.txt` | Versão fixada e instalada | Categoria | Exigido diretamente por (`Requires-Dist` verificado) | Avaliação |
| --- | --- | --- | --- | --- |
| `fastapi` | `0.167.0` | Direta (`Q1`) | Autorização §7 | Necessária e autorizada |
| `pydantic` | `2.14.4` | Direta (`Q1`) | Autorização §7 e `fastapi>=2.9.0` | Necessária e autorizada (Pydantic v2) |
| `uvicorn` | `0.56.0` | Direta (`Q1`) | Autorização §7 (instalada **sem** `[standard]`) | Necessária e autorizada; não puxou `uvloop`, `httptools`, `watchfiles` nem `websockets` |
| `starlette` | `1.10.0` | Transitiva | `fastapi==0.167.0` (`starlette>=1.6.0`) | Estritamente necessária (autorização §7) |
| `pydantic_core` | `2.50.5` | Transitiva | `pydantic==2.14.4` (`pydantic-core==2.50.5`) | Estritamente necessária |
| `annotated-types` | `0.8.0` | Transitiva | `pydantic==2.14.4` (`annotated-types>=0.6.0`) | Estritamente necessária |
| `typing-inspection` | `0.4.5` | Transitiva | `pydantic==2.14.4` (`>=0.4.4`) e `fastapi==0.167.0` (`>=0.4.2`) | Estritamente necessária |
| `annotated-doc` | `0.0.7` | Transitiva | `fastapi==0.167.0` (`annotated-doc>=0.0.2`) | Estritamente necessária |
| `opentelemetry-api` | `1.46.1` | Transitiva | `fastapi==0.167.0` (`opentelemetry-api>=1.44.0`, incondicional) | Requisito obrigatório do metadado de `fastapi==0.167.0`; sem SDK/exportadores (ver Seção 10.3) |
| `click` | `8.5.1` | Transitiva | `uvicorn==0.56.0` (`click>=7.0`) | Estritamente necessária |

- **Dependências preexistentes reaproveitadas sem alteração:** `anyio==4.16.0`, `h11==0.16.0`, `idna==3.21`, `typing_extensions==4.16.0` e `httpx==0.29.0` permaneceram exatamente nas versões de [requirements.txt](../requirements.txt) e não foram duplicadas em [requirements-dashboard.txt](../requirements-dashboard.txt).
- **Ausência de dependências frontend e extras desnecessários:** nenhum pacote Node/npm, Playwright, `httpx2`, `uvloop`, `watchfiles`, `python-multipart`, `email-validator` ou `opentelemetry-sdk` foi instalado.

---

## 8. Auditoria dos contratos da API

Verificação de [dashboard_api.py](../src/neuropilot_local/dashboard_api.py), [dashboard_schemas.py](../src/neuropilot_local/dashboard_schemas.py) e [dashboard_service.py](../src/neuropilot_local/dashboard_service.py) frente a [I5_AUTHORIZATION.md](I5_AUTHORIZATION.md) (§9) e [I5_PLAN.md](I5_PLAN.md) (§7):

| Rota | Métodos | Contrato verificado | Conformidade |
| --- | --- | --- | --- |
| `GET /` | `GET`, `HEAD` | HTML mínimo offline (`INDEX_HTML`), zero `<script>`, zero URLs externas, informando ausência da UI I5b e `experimental_evaluation: not_evaluated`. | **Conforme** |
| `GET /api/v1/health` | `GET`, `HEAD` | Schema `Health` (`status="ok"`, `read_only=True`, `version` dinâmica, `experimental_evaluation="not_evaluated"`). | **Conforme** |
| `GET /api/v1/about` | `GET`, `HEAD` | Schema `About`: versão dinâmica, Python, `schemas` (`manifest: [1,2,3]`, `quality: 1`, `resources: 1`, `report: 1`), `limits` separados em 4 categorias (`read_limits`, `catalog_limits`, `response_limits`, `pagination`), `known_limitations` (incluindo `I4B-06` e MKV), `warnings_and_limitations` e `experimental_evaluation="not_evaluated"`. | **Conforme** |
| `GET /api/v1/overview` | `GET`, `HEAD` | Schema `Overview`: `total_entries`, `valid_entries`, `invalid_entries`, `catalog_truncated`, `max_catalog_entries`, `by_state` (6 estados + `invalid`), `report_pair` (7 `PAIR_STATES`), `reports_considered`, `inconsistencies_total`, `technical_integrity_only=True`, `technical_verdicts` (`passed`/`failed`/`inconclusive`/`unavailable` por check), `note` explícita contra equivalência a CA-* e `experimental_evaluation="not_evaluated"`. | **Conforme** |
| `GET /api/v1/sessions` | `GET`, `HEAD` | Schema `SessionPage`: filtros `state`, `report_status`, `search` (regex `[0-9a-f-]{1,36}`), `limit` (`1..200`, padrão `50`), `offset` (`>= 0`); rejeita parâmetros desconhecidos ou repetidos com `400 invalid_parameter` sem eco; nunca expõe `sessions_root`. | **Conforme** |
| `GET /api/v1/sessions/{session_id}` | `GET`, `HEAD` | Schema `SessionDetail`: UUID v4 canônico (`400` inválido, `404` ausente); diretórios inválidos retornam `status="invalid"` + `error` sanitizado; sessões válidas retornam `ManifestProjection` (allowlisted sem `sessions_root`), `ArtifactsAvailability` (`lstat` sem ler `quality.json`/`resources.jsonl`), `ReportPairState`, `ReportProjection` allowlisted (ou `None` + `report_unavailable_reason` + `fallback_note` quando par != `consistent` ou de outra sessão), `MediaInfo` e `experimental_evaluation="not_evaluated"`. | **Conforme** |
| `GET /api/v1/sessions/{session_id}/media` | `GET`, `HEAD` | Somente leitura, restrito a sessões v2/v3 em `FINAL_STATES` (`409 session_active` para `recording`/`stopping`; `404 media_not_available` para v1, ausente, não regular, link ou extensão fora de `.mkv`/`.mp4`/`.webm`). Suporta `HEAD`, `200`, `206 Partial Content` (intervalo único RFC 9110 via `os.pread` em chunks de 128 KiB), `416 Range Not Satisfiable` com `Content-Range: bytes */<size>` e `Content-Disposition: inline; filename="..."` sanitizado por regex. | **Conforme** |
| `GET /api/v1/openapi.json` | `GET` | Esquema local gerado sem `/docs` nem `/redoc` (evitando páginas dependentes de CDN). | **Conforme** |

Confirmações adicionais obrigatórias (Seção 10):
- `report.json` bruto e `manifest.json` bruto **nunca** são retornados (`404` como rota direta; projeção estrita via `REPORT_SPEC`/`MANIFEST_SPEC` + Pydantic `extra="forbid"`).
- `/api/v1/sessions/{id}/resources/series` **não existe** (`404`).
- Não existem rotas de escrita (`POST`, `PUT`, `PATCH`, `DELETE`, `OPTIONS`, `TRACE`, `CONNECT` → `405` com `Allow: GET, HEAD` antes do roteamento; WebSockets fechados com código `1008`).
- Não existem endpoints de gravação, processamento, transcodificação, controle ou treinamento.
- `experimental_evaluation` permanece constante em `"not_evaluated"` em todos os contratos.
- Estados administrativos (`manifest.state`), disponibilidade física (`artifacts_availability` por `lstat`), estado do par (`report_pair`), integridade técnica (`quality.checks`) e inconsistências permanecem claramente separados.
- Valores indisponíveis permanecem `null` (`None`), jamais convertidos em `0` (verificado tanto no código de `_Projector` quanto em testes sobre métricas ausentes e `longest_gap_seconds = None`).

---

## 9. Auditoria de segurança e privacidade

| Controle exigido | Implementação verificada | Cobertura de testes | Avaliação |
| --- | --- | --- | --- |
| Bind exclusivamente loopback | `validate_server_config` ([dashboard_server.py](../src/neuropilot_local/dashboard_server.py#L39-L55)) resolve `"localhost"` localmente para `"127.0.0.1"` sem DNS do sistema e exige `ipaddress.ip_address(host).is_loopback`; `DashboardServer` cria o socket com `set_inheritable(False)` antes do Uvicorn ([L81-L90](../src/neuropilot_local/dashboard_server.py#L81-L90)). | [test_dashboard_cli.py](../tests/test_dashboard_cli.py#L92-L116), [L206-L213](../tests/test_dashboard_cli.py#L206-L213) (`0.0.0.0`, `::`, IPs LAN, domínios recusados sem bind). | **Sólido** |
| Validação de `Host` | `LocalSecurityMiddleware` ([dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L70), [L91-L95](../src/neuropilot_local/dashboard_api.py#L91-L95)) exige exatamente 1 header `Host` em `self.hosts`. **Defeito funcional `I5A-02`:** omite o IP loopback efetivamente vinculado quando distinto de `127.0.0.1`/`::1` (ex.: `127.0.0.2`) e não normaliza caixa (`LOCALHOST`). Falha fechada (sem risco de DNS rebinding). | [test_dashboard_api.py](../tests/test_dashboard_api.py#L170-L180). Falta teste com `127.0.0.2` em HTTP. | **Seguro (falha fechada), com defeito funcional `I5A-02`** |
| Validação de `Origin` / `Sec-Fetch-Site` e ausência de CORS | Recusa `403 origin_not_allowed` se `Origin` estiver fora de `self.origins` (mesmo `I5A-02` para `127.0.0.2`) ou `Sec-Fetch-Site` fora de `same-origin`/`none` ([dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L96-L101)); remove qualquer header `Access-Control-*` ([L110-L111](../src/neuropilot_local/dashboard_api.py#L110-L111)). | [test_dashboard_api.py](../tests/test_dashboard_api.py#L182-L194). | **Sólido** *(sujeito ao ajuste conjunto de `I5A-02`)* |
| Cabeçalhos HTTP de segurança | Em todas as respostas (inclusive erros `400`/`403`/`404`/`405`/`500`): `Content-Security-Policy: default-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`, `Cache-Control: no-store`, `Cross-Origin-Resource-Policy: same-origin`, `Cross-Origin-Opener-Policy: same-origin`; `server_header=False` e `proxy_headers=False` no Uvicorn. | [test_dashboard_api.py](../tests/test_dashboard_api.py#L59-L69), [L196-L216](../tests/test_dashboard_api.py#L196-L216); [test_dashboard_cli.py](../tests/test_dashboard_cli.py#L191). | **Excelente** *(nota para I5b na Seção 15)* |
| Métodos somente leitura | `ALLOWED_METHODS = ("GET", "HEAD")` aplicado no middleware ASGI antes do roteamento ([dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L102-L106)); `HEAD` zera corpo em `secured_send` (ressalva ASGI menor `I5A-04` em `_refuse`). | 28 combinações método × rota em [test_dashboard_api.py](../tests/test_dashboard_api.py#L150-L168). | **Sólido** *(ressalva menor `I5A-04`)* |
| Confinamento, travessia, symlinks e arquivos especiais | Raiz normalizada por `SessionStorage` (`normalize_root`, sem criar pasta inexistente); `validate_session_id` exige UUID v4 canônico; artefatos validados por `SessionStorage._check_location` (`validate_reference` + `reject_symlinks` + `is_relative_to`); leituras via `_open_regular` (`O_RDONLY \| O_NOFOLLOW \| O_CLOEXEC \| O_NONBLOCK` + `S_ISREG`), impedindo seguir symlinks ou bloquear em FIFOs. | [test_dashboard_service.py](../tests/test_dashboard_service.py#L91-L108), [L136-L158](../tests/test_dashboard_service.py#L136-L158), [L251-L260](../tests/test_dashboard_service.py#L251-L260), [L433-L443](../tests/test_dashboard_service.py#L433-L443), [L516-L536](../tests/test_dashboard_service.py#L516-L536). | **Sólido** |
| Limites de leitura, entradas, resposta, paginação e `I4B-06` | `manifest_read_bytes` (64 MiB prévio a `SessionStorage.read`, mitigando `I4B-06` e documentando a janela residual em `KNOWN_LIMITATIONS`), `report_read_bytes` (64 MiB), `max_catalog_entries` (2.000 com `catalog_truncated`), `max_response_bytes` (16 MiB em `typed()`, retornando `500 response_too_large`), paginação `default=50`/`max=200`. | [test_dashboard_service.py](../tests/test_dashboard_service.py#L169-L247); [test_dashboard_api.py](../tests/test_dashboard_api.py#L218-L224). | **Sólido** |
| Projeções allowlisted, sanitização e ausência de efeitos colaterais | `_Projector` descarta chaves fora de `REPORT_SPEC`/`MANIFEST_SPEC` e tipos malformados (registrando contagem em `projection_notes`); `clean()` redige `<raiz>`, caminhos absolutos, `~/`, `Bearer`, userinfo de URLs, `chave=valor` e `AKIA*`; `Exception` inesperada retorna mensagem fixa sem traceback. Ressalva menor `I5A-03` em erro de runtime no `stderr` da CLI. `tree_snapshot` comprova conteúdo e `mtime_ns` idênticos antes e depois de todas as consultas. | [test_dashboard_service.py](../tests/test_dashboard_service.py#L358-L415), [L566-L581](../tests/test_dashboard_service.py#L566-L581); [test_dashboard_api.py](../tests/test_dashboard_api.py#L204-L216), [L226-L240](../tests/test_dashboard_api.py#L226-L240), [L286-L296](../tests/test_dashboard_api.py#L286-L296). | **Sólido** *(ressalva menor `I5A-03`)* |

---

## 10. Avaliação dos desvios técnicos e pontos prioritários

### 10.1 Dependências opcionais (Seção 8.1)
- **Verificação:** `cli.py` mantém no topo exclusivamente importações do núcleo existente (`config`, `errors`, `quality`, `recorder`, `report`, `resources`, `session`, `storage`). A importação de `dashboard_server` ocorre unicamente dentro de `_dashboard()` ([cli.py](../src/neuropilot_local/cli.py#L85)). `dashboard_service.py` não importa FastAPI, Pydantic nem Uvicorn.
- **Qualidade dos testes:** [test_dashboard_cli.py](../tests/test_dashboard_cli.py#L128-L172) combina inspeção estática via `ast.parse` de `cli.py` com bloqueio efetivo em `sys.modules` (`monkeypatch.setitem(sys.modules, name, None)` para `fastapi`, `pydantic`, `pydantic_core`, `uvicorn` e `starlette`, após remover qualquer cache de `dashboard_*`), executando os **7 comandos anteriores** (`validate-config`, `create`, `list`, `show`, `report`, `analyze`, `record`) e verificando que nenhum módulo `dashboard_*` foi carregado, além de validar que `dashboard` falha com código `1` e mensagem limpa citando `requirements-dashboard.txt`. A verificação é rigorosa e não exigiu desinstalação de pacotes.

### 10.2 Ciclo de vida do servidor e sobrescrita de `capture_signals` (Seção 8.2)
- **Inspeção direta do Uvicorn `0.56.0`:** o auditor inspecionou o código-fonte instalado de `uvicorn.Server.capture_signals`, `handle_exit`, `run` e `serve`. No Uvicorn `0.56.0`, `serve()` envolve `await self._serve(sockets)` em `with self.capture_signals():`, e o `capture_signals()` original termina reenviando todos os sinais capturados ao próprio processo (`for captured_signal in reversed(self._captured_signals): signal.raise_signal(captured_signal)`). Sem a sobrescrita, um `SIGINT` ou `SIGTERM` faria o processo encerrar abruptamente por sinal após `server.serve()` (ou levantar `KeyboardInterrupt` na linha 98 de `cli.py`, caindo em `return 130` sem imprimir `"Dashboard encerrado."` e com `SIGTERM` matando o processo com código `143`/`-15` em vez de `0`).
- **Compatibilidade e comportamento:** `_ForegroundServer.capture_signals` ([dashboard_server.py](../src/neuropilot_local/dashboard_server.py#L58-L72)) replica fielmente o gerenciador de contexto do Uvicorn `0.56.0` (guarda de `main_thread()`, registro de `self.handle_exit` para `SIGINT`/`SIGTERM` e restauração no `finally`), omitindo apenas o `signal.raise_signal` pós-encerramento. Isso preserva: (1) drenagem graciosa até `SHUTDOWN_TIMEOUT_SECONDS = 5`, (2) saída forçada no segundo `Ctrl+C` (`handle_exit` define `self.force_exit = True` quando `self.should_exit` já é `True`) e (3) fechamento garantido do socket no `finally` de `DashboardServer.serve()`.
- **Possibilidade de ocultar falhas:** **não oculta falhas reais**. O `try ... finally` de `capture_signals` não captura exceções: qualquer erro de inicialização ou runtime em `_serve(sockets)` propaga normalmente e restaura os handlers originais de sinal. Além disso, o `bind()` e `listen()` ocorrem em `DashboardServer.__init__` antes mesmo de `serve()`.
- **Acoplamento e alternativas públicas:** `capture_signals` é um método sem sublinhado inicial em `uvicorn.Server` (substituindo o antigo `install_signal_handlers`), porém não é documentado como contrato público estável entre versões menores do Uvicorn. Como `uvicorn==0.56.0` está estritamente fixado em [requirements-dashboard.txt](../requirements-dashboard.txt#L8) e há teste real de subprocesso para `SIGINT` e `SIGTERM` ([test_dashboard_cli.py](../tests/test_dashboard_cli.py#L228-L251)), o risco atual é baixo. Uma alternativa sem sobrescrita exigiria rodar o loop do Uvicorn fora da main thread e gerenciar sinais manualmente na thread principal via `should_exit` (mais complexa). **Classificação:** decisão técnica justificada e **dívida técnica aceitável**, protegida por versão fixada e teste de integração.

### 10.3 Presença de `opentelemetry-api` (Seção 8.3)
- **Árvore de dependências:** verificado via `importlib.metadata` que `fastapi==0.167.0` declara incondicionalmente `Requires-Dist: opentelemetry-api>=1.44.0` (novo módulo interno `fastapi.telemetry`). Não era possível instalar `fastapi==0.167.0` com `pip check` limpo sem `opentelemetry-api`.
- **Ausência de SDK, exportadores e instrumentação ativa:**
  1. Apenas `opentelemetry-api==1.46.1` está instalado (`OTEL_PACKAGES_INSTALLED: [('opentelemetry-api', '1.46.1')]`); **não** existem `opentelemetry-sdk`, `opentelemetry-exporter-*` nem pacotes `opentelemetry-instrumentation-*` no ambiente.
  2. `opentelemetry.trace.get_tracer_provider()` retorna `ProxyTracerProvider` delegando a `NoOpTracerProvider` (puro no-op em memória, zero threads, zero I/O, zero rede).
  3. O auditor instanciou `create_app(...)` e verificou diretamente `app.app._native_telemetry.enabled() == False` e `app.app._telemetry["auto_configure"] == False`. Além disso, `DashboardServer` roda com `lifespan="off"` ([dashboard_server.py](../src/neuropilot_local/dashboard_server.py#L95)), de modo que o hook `fastapi.telemetry._runtime.lifespan` sequer é executado.
- **Conclusão:** a presença do pacote `opentelemetry-api` **não** constitui telemetria ativa e **não** viola a restrição de ausência de telemetria (§10 da autorização). Como recomendação opcional de defesa em profundidade (Seção 15), `create_app` pode passar explicitamente `telemetry={"tracing": False, "metrics": False, "logs": False, "auto_configure": False}` ao construtor `FastAPI(...)`.

### 10.4 Uso de `httpx.ASGITransport` em vez de `Starlette TestClient` (Seção 8.4)
- **Justificativa técnica comprovada pelo auditor:** ao importar `starlette.testclient` em `starlette==1.10.0` com `httpx==0.29.0` (sem `httpx2`), o Starlette emite imediatamente `StarletteDeprecationWarning: Using 'httpx' with 'starlette.testclient' is deprecated; install 'httpx2' instead.` — o que aborta toda a suíte sob `-W error`, enquanto instalar `httpx2` violaria o escopo de dependências autorizadas.
- **Aspectos exercitados e limitações:** `httpx.ASGITransport` exercita toda a pilha ASGI (`LocalSecurityMiddleware` → roteador FastAPI → handlers → serialização Pydantic → exception handlers), mas **não** exercita socket TCP real, parser HTTP/1.1 (`h11`), `lifespan` nem sinais do processo. Essa limitação é adequadamente compensada pelos testes reais de socket loopback e subprocesso em [test_dashboard_cli.py](../tests/test_dashboard_cli.py#L176-L251) (embora a ausência de um teste HTTP real com `--host 127.0.0.2` tenha permitido que `I5A-02` passasse despercebido). **Classificação:** escolha técnica correta e compatível.

### 10.5 Acoplamento a nomes internos de `report.py` (Seção 8.5)
- **Identificação:** [dashboard_service.py](../src/neuropilot_local/dashboard_service.py#L28-L32) importa quatro símbolos privados de [report.py](../src/neuropilot_local/report.py): `_REDACTIONS`, `_open_regular`, `_read_file` e `_valid_document` (além de chamar `self.storage._session_dir` em [L400](../src/neuropilot_local/dashboard_service.py#L400), acoplamento já aceito em `I4B-06`).
- **Avaliação:** como `report.py` e `storage.py` são **arquivos protegidos** na Seção 13 de [I5_AUTHORIZATION.md](I5_AUTHORIZATION.md#13-arquivos-protegidos), o implementador não podia renomear essas funções para públicas em `report.py`, e duplicá-las em `dashboard_service.py` introduziria risco real de divergência semântica entre a validação/redação do Report Builder e a do Dashboard (contrariando `Q3`). Como o acoplamento é estritamente intra-pacote (`neuropilot_local`) e 100% coberto pela suíte de 885 testes, **não exige correção imediata** e deve ser mantido como **dívida técnica aceitável**.

### 10.6 Síntese dos desvios documentados (Seção 8.6)

| Desvio documentado | Classificação | Justificativa |
| --- | --- | --- |
| Ausência da rota `/report/markdown` | **Escolha permitida / não violação** | A autorização (§9) tratou rotas Markdown como *"Eventuais"* e proibiu servir Markdown bruto com dados privados; `ReportProjection` já entrega 100% dos dados estruturados necessários às 6 páginas do I5b. |
| Ausência de `--static-dir` no I5a | **Funcionalidade legitimamente reservada ao I5b** | Não há build estático autorizado no I5a (`Q1`, `Q5`); omitir `--static-dir` agora evita código morto e superfície de exposição de arquivos antes do I5b. |
| Ausência de cache em memória | **Limitação aceitável** | Preserva simplicidade (`RNF-06`) e leitura sempre fresca do filesystem sem invalidação complexa; limites `max_catalog_entries` e `read_limits` são explícitos em `/api/v1/about`. |
| Sobrescrita de `capture_signals` | **Dívida técnica aceitável** | Necessária para código de saída `0` em `SIGINT`/`SIGTERM` com `uvicorn==0.56.0` fixado; não mascara falhas. |
| Uso de `httpx.ASGITransport` | **Adequado / conforme** | Evita `StarletteDeprecationWarning` sob `-W error` sem instalar `httpx2`, complementado por testes reais de socket/subprocesso em `test_dashboard_cli.py`. |
| Presença de `opentelemetry-api` | **Conforme (transitiva obrigatória inativa)** | Dependência obrigatória de `fastapi==0.167.0`; sem SDK/exportadores e com `NativeTelemetry.enabled() == False`. |
| Ausência de evidência histórica do Checkpoint A | **Desvio de processo (`INCOMPLETE`)** | Evidência material atual comprova 111/111 pacotes base intactos; aceitação sujeita ao operador (Seção 6). |

---

## 11. Avaliação dos testes

- **Contagem confirmada mecanicamente pelo auditor:**
  - Baseline preservada: **`727` testes** (`0` arquivos de teste anteriores modificados).
  - Novos testes do I5a: **`158` testes** — `63` em [test_dashboard_service.py](../tests/test_dashboard_service.py), `72` em [test_dashboard_api.py](../tests/test_dashboard_api.py) e `23` em [test_dashboard_cli.py](../tests/test_dashboard_cli.py).
  - Total reproduzido pelo auditor: **`885 passed in 8.17s`** com `-W error -p no:cacheprovider`.
- **Evidências históricas do implementador (não reproduzidas historicamente pelo auditor):** o ciclo RED 1 (erro de coleta), RED 2 (`85 failed, 3 passed, 70 errors`), GREEN e REFACTOR (4 execuções completas com 885 aprovados) reportado em [I5A_IMPLEMENTATION_REPORT.md](I5A_IMPLEMENTATION_REPORT.md#9-evidências-red-green-e-refactor) é registrado exclusivamente como **evidência histórica do implementador**, apresentando coerência interna (os 3 testes que passaram no RED 2 são exatamente as guardas de não regressão da CLI preexistente). Quantidade de testes não é interpretada como percentual de cobertura de código.
- **Qualidade das asserções, isolamento e barreiras:**
  - Uso exclusivo de fixtures sintéticas em `tmp_path` reaproveitando `test_report.Session` e o `report_session` real, sem qualquer acesso a `data/sessions/`, `configs/local/`, FFmpeg/FFprobe, GPU ou sensores.
  - [conftest.py](../tests/conftest.py#L38-L48) bloqueia globalmente `subprocess.Popen`, `os.system` e conexões de socket; [test_dashboard_service.py](../tests/test_dashboard_service.py#L32-L38) (reutilizado em `test_dashboard_api.py`) bloqueia adicionalmente `shutil.which`, `shutil.disk_usage` e `subprocess.run`. Apenas os testes de integração em `test_dashboard_cli.py` reabrem sockets com asserção `ipaddress.ip_address(...).is_loopback` e um subprocesso do próprio comando `dashboard` com ambiente mínimo sanitizado.
  - Excelente cobertura de contratos Pydantic, allowlist com adulteração consistente (`rewrite_report`), não promoção de tipos malformados, `chmod(0)` comprovando não leitura de `quality.json`/`resources.jsonl`, `os.mkfifo` comprovando não bloqueio em FIFO, preservação de `null`, versão dinâmica, `Range` `200`/`206`/`416`/`HEAD`/`409`, `tree_snapshot` (conteúdo + `mtime_ns`) e encerramento real por `SIGINT` e `SIGTERM` com código `0`.
- **Cenários relevantes não contemplados nos testes atuais:**
  1. Requisição HTTP real contra servidor iniciado em endereço `127.0.0.0/8` distinto de `127.0.0.1` (ex.: `--host 127.0.0.2`) ou `Host: LOCALHOST:<porta>` — lacuna que permitiu o defeito `I5A-02`.
  2. Requisição `HEAD` em cenários de recusa do middleware (`400 host_not_allowed`, `403 origin_not_allowed`) verificando mensagens ASGI brutas (`I5A-04`) e `HEAD` com `Range` válido (`206`) / inválido (`416`) em `/media`.
  3. Teste de bind real em IPv6 `::1` (condicional à disponibilidade de IPv6 loopback no ambiente).
  4. Sanitização de erro quando `DashboardServer.serve()` levanta `OSError` contendo caminho do host (`I5A-03`).
  5. Arquivo de mídia regular com `0` bytes (`empty.mkv` em sessão `failed`) em `GET` sem `Range` (`200`, `Content-Length: 0`) e com `Range: bytes=0-0` (`416`).

---

## 12. Preservação dos módulos protegidos

Confirmado mecanicamente pelo auditor via `git diff --exit-code aac8c10 -- ...` (saída vazia, código `0`), inspeção de diretórios e `sha256sum`:

- **Módulos Python protegidos intactos (0 bytes alterados):** [storage.py](../src/neuropilot_local/storage.py), [manifest.py](../src/neuropilot_local/manifest.py), [quality.py](../src/neuropilot_local/quality.py), [resources.py](../src/neuropilot_local/resources.py), [report.py](../src/neuropilot_local/report.py), [recorder.py](../src/neuropilot_local/recorder.py), [session.py](../src/neuropilot_local/session.py), [paths.py](../src/neuropilot_local/paths.py), [json_io.py](../src/neuropilot_local/json_io.py), [config.py](../src/neuropilot_local/config.py), [errors.py](../src/neuropilot_local/errors.py) e [__init__.py](../src/neuropilot_local/__init__.py) (`0.5.0`).
- **Configuração e dependências protegidas intactas:** [requirements.txt](../requirements.txt) e [.gitignore](../.gitignore).
- **Testes anteriores intactos:** [conftest.py](../tests/conftest.py) e todos os 12 arquivos `tests/test_*.py` anteriores (727 casos).
- **Auditorias e planejamentos históricos intactos:** todos os documentos `docs/I1_*`, `docs/I2_*`, `docs/I3_*`, `docs/I4A_*`, `docs/I4B_*`, além de [I5_PLAN_draft.md](I5_PLAN_draft.md) (406 linhas) e [I5_PLAN.md](I5_PLAN.md) (348 linhas).
- **Diretórios históricos reservados vazios:** `src/controller/` e `src/dataset/` permanecem completamente vazios.

---

## 13. Achados classificados por severidade

**Resumo:** `0 CRITICAL` · `0 HIGH` · `2 MEDIUM` · `2 LOW`

### CRITICAL
Nenhum achado.

### HIGH
Nenhum achado.

### MEDIUM

#### `I5A-01` — Reconciliação documental incompleta e contraditória em `README.md`, `ROADMAP.md` e `docs/REQUIREMENTS.md` (violação de requisito documental)
- **Severidade:** **MEDIUM** *(Violação de requisito — [I5_AUTHORIZATION.md](I5_AUTHORIZATION.md#4-persistência-da-autorização) §4 itens 3–4 e `RNF-09`)*
- **Arquivos e linhas:**
  - [README.md](../README.md#L36) e [README.md](../README.md#L187)
  - [ROADMAP.md](../ROADMAP.md#L22)
  - [REQUIREMENTS.md](REQUIREMENTS.md#L68)
- **Evidência concreta:**
  1. [README.md](../README.md#L36) foi editado para listar `dashboard_schemas.py`, `dashboard_service.py`, `dashboard_api.py` e `dashboard_server.py`, mas manteve no final do mesmo parágrafo a frase `"Versão local da aplicação: 0.5.0. Nenhuma dependência foi instalada."`, contradizendo a instalação efetiva dos 10 pacotes opcionais em `neuropilot/` ([requirements-dashboard.txt](../requirements-dashboard.txt)) e a própria linha 166 do mesmo arquivo.
  2. [README.md](../README.md#L187) manteve no encerramento do documento: `"**versionamento aguarda aprovação humana**, sem commit. **I5 e I6 permanecem não autorizados.**"`, contradizendo [README.md](../README.md#L162-L175) e o commit `aac8c10`.
  3. [ROADMAP.md](../ROADMAP.md#L22) (tabela principal de estado dos incrementos, linha `I4`) manteve `"versionamento aguarda aprovação humana"`, contradizendo [ROADMAP.md](../ROADMAP.md#L9) e [L138](../ROADMAP.md#L138) (`versionado e enviado em aac8c10`).
  4. [REQUIREMENTS.md](REQUIREMENTS.md#L68) manteve ao fim de `Estado de I4b / I4b.1`: `"**Versionamento aguarda aprovação humana; I5 e I6 permanecem não autorizados.**"`, imediatamente antes de `Estado do I5a` ([L70](REQUIREMENTS.md#L70)) e contradizendo [L7](REQUIREMENTS.md#L7) e [L54](REQUIREMENTS.md#L54).
- **Impacto:** contradições factuais internas em três dos seis documentos principais do projeto e afirmação inverídica sobre o estado das dependências instaladas no ambiente virtual, descumprindo parcialmente os itens 3 e 4 da Seção 4 da autorização formal.
- **Recomendação:** corrigir [README.md](../README.md#L36) (esclarecendo que `requirements.txt` permanece inalterado e que apenas as dependências opcionais de `requirements-dashboard.txt` foram instaladas em `neuropilot/` para o subcomando `dashboard`), e reconciliar [README.md](../README.md#L187), [ROADMAP.md](../ROADMAP.md#L22) e [REQUIREMENTS.md](REQUIREMENTS.md#L68) com o commit `aac8c10` do I4b/I4b.1 e a autorização restrita ao I5a (mantendo I5b e I6 não autorizados).
- **Necessidade de correção antes do I5b:** **Sim (obrigatória).**

#### `I5A-02` — `LocalSecurityMiddleware` rejeita endereços loopback válidos de `127.0.0.0/8` aceitos e anunciados por `DashboardServer` (e `Host` com caixa alta)
- **Severidade:** **MEDIUM** *(Defeito comprovado — inconsistência funcional entre servidor/CLI e middleware HTTP)*
- **Arquivos e linhas:**
  - [dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L68-L71), [L91-L99](../src/neuropilot_local/dashboard_api.py#L91-L99), [L120-L128](../src/neuropilot_local/dashboard_api.py#L120-L128)
  - [dashboard_server.py](../src/neuropilot_local/dashboard_server.py#L40-L48), [L91-L96](../src/neuropilot_local/dashboard_server.py#L91-L96)
  - [cli.py](../src/neuropilot_local/cli.py#L68-L69), [L97](../src/neuropilot_local/cli.py#L97)
- **Evidência concreta:** `cli.py --help` ([L69](../src/neuropilot_local/cli.py#L69)) e `validate_server_config` ([dashboard_server.py](../src/neuropilot_local/dashboard_server.py#L47-L48)) aceitam qualquer endereço loopback `127.0.0.0/8` (inclusive testado com `"127.0.0.2"` em [test_dashboard_cli.py](../tests/test_dashboard_cli.py#L115)). `DashboardServer` faz o `bind` em `127.0.0.2`, define `self.url = "http://127.0.0.2:<port>/"` e chama `create_app(service, port=self.port)` sem informar `self.host`. Em [dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L70), `LocalSecurityMiddleware` aceita apenas `{"127.0.0.1:<port>", "localhost:<port>", "[::1]:<port>"}` e compara `hosts[0]` e `origins[0]` com sensibilidade a maiúsculas. Na reprodução independente executada pelo auditor com `DashboardServer(..., host="127.0.0.2", port=0)`, `GET /api/v1/health` para a própria `server.url` anunciada retornou **`400` (`host_not_allowed`)** com a mensagem `"Host não permitido; use o endereço loopback anunciado pelo servidor."`.
- **Impacto:** qualquer uso de `--host` em `127.0.0.0/8` fora de `127.0.0.1` resulta em servidor iniciado que recusa 100% das requisições HTTP e `Origin` da própria URL anunciada (além de recusar `Host: LOCALHOST:<porta>`, válido segundo RFC 9110 §7.2). O defeito falha fechado (sem exposição externa), mas quebra funcionalidade explicitamente anunciada na CLI e afeta a validação de `Host`/`Origin` que servirá de base ao frontend do I5b.
- **Recomendação:** aceitar `host: str = "127.0.0.1"` (validado como loopback) em `create_app` / `LocalSecurityMiddleware`, incluindo o `shown:port` efetivamente vinculado em `self.hosts` e `http://{shown}:{port}` em `self.origins`, normalizando `Host` e esquema/host de `Origin` em minúsculas, e adicionar regressão HTTP com `127.0.0.2` e `LOCALHOST`.
- **Necessidade de correção antes do I5b:** **Sim (obrigatória).**

### LOW

#### `I5A-03` — Erros `OSError`/`NeuroPilotError` durante `server.serve()` não passam por `sanitize_text` na CLI
- **Severidade:** **LOW** *(Defeito menor de sanitização em caminho de falha da CLI — `A01`/`A02`)*
- **Arquivo e linhas:** [cli.py](../src/neuropilot_local/cli.py#L91-L98), [cli.py](../src/neuropilot_local/cli.py#L200-L203)
- **Evidência concreta:** em `_dashboard()`, o bloco `try ... except (NeuroPilotError, OSError)` com `sanitize_text` cobre apenas a instanciação `DashboardServer(...)` ([L91-L96](../src/neuropilot_local/cli.py#L91-L96)), enquanto `server.serve()` ([L98](../src/neuropilot_local/cli.py#L98)) fica fora dele e cai no handler geral de `main()` ([L201](../src/neuropilot_local/cli.py#L201)), onde `sanitize_text` só é aplicado quando `args.command == "report"`. Adicionalmente, `sanitize_text(detail)` na linha 95 não recebe `private=(str(args.root),)` para redigir eventual caminho relativo informado.
- **Impacto:** baixo (restrito a `stderr` do terminal local do próprio operador em falha pós-bind), mas pode imprimir caminho do host sem redação no comando `dashboard`.
- **Recomendação:** estender a guarda da linha 201 para `args.command in ("report", "dashboard")` (ou englobar `server.serve()` no `try/except` sanitizado de `_dashboard` passando `private`).
- **Necessidade de correção antes do I5b:** Recomendada na mesma rodada curta `I5a.1` (não bloqueadora isoladamente).

#### `I5A-04` — `LocalSecurityMiddleware._refuse` emite corpo não vazio na mensagem ASGI `http.response.body` em recusas de requisições `HEAD`
- **Severidade:** **LOW** *(Inconsistência menor de protocolo ASGI)*
- **Arquivo e linhas:** [dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L66), [L73-L80](../src/neuropilot_local/dashboard_api.py#L73-L80), [L92-L101](../src/neuropilot_local/dashboard_api.py#L92-L101), [L113-L114](../src/neuropilot_local/dashboard_api.py#L113-L114)
- **Evidência concreta:** a docstring de `LocalSecurityMiddleware` promete `"no body on HEAD (pure ASGI)"`, cumprido por `secured_send` ([L113-L114](../src/neuropilot_local/dashboard_api.py#L113-L114)). Porém, `_refuse()` envia `{"type": "http.response.body", "body": body}` diretamente ao `send` externo mesmo quando `scope["method"] == "HEAD"` (comprovado pelo auditor invocando o app ASGI diretamente em recusa `400`/`403`). No transporte HTTP/1.1 real sob Uvicorn `0.56.0`, `uvicorn.protocols.http.h11_impl` zera `data` em `HEAD`, evitando envio de bytes no socket TCP.
- **Impacto:** baixo (mitigado pelo Uvicorn `0.56.0`), mas viola a própria invariante ASGI do middleware quando consumido fora do `h11_impl`.
- **Recomendação:** suprimir `body` em `_refuse()` quando `scope["method"] == "HEAD"` (`b"" if head else body`, preservando o header `Content-Length` do envelope).
- **Necessidade de correção antes do I5b:** Recomendada em `I5a.1` (não bloqueadora isoladamente).

---

## 14. Correções obrigatórias (antes de iniciar o I5b)

Após autorização humana para persistir `docs/I5A_AUDIT.md`, executar uma rodada pontual e mínima **`I5a.1`**:

1. **Resolver `I5A-01`:** reconciliar as quatro passagens contraditórias remanescentes em [README.md](../README.md#L36) ([L187](../README.md#L187)), [ROADMAP.md](../ROADMAP.md#L22) e [REQUIREMENTS.md](REQUIREMENTS.md#L68).
2. **Resolver `I5A-02`:** propagar o endereço loopback efetivamente vinculado por `DashboardServer` para `create_app` / `LocalSecurityMiddleware` (aceitando qualquer IP de `127.0.0.0/8` ao qual o servidor esteja vinculado e normalizando caixa de `Host`/`Origin`), com teste HTTP cobrindo `127.0.0.2` e `LOCALHOST`.
3. **Decisão humana sobre o Checkpoint A:** registrar a decisão do operador quanto à aceitação formal do Checkpoint A (`INCOMPLETE — Historical evidence unavailable`) com base na preservação integral comprovada dos 111 pacotes de [requirements.txt](../requirements.txt).

---

## 15. Recomendações opcionais

1. **Incluir `I5A-03` e `I5A-04` na mesma rodada `I5a.1`:** sanitização de erros pós-bind de `dashboard` em [cli.py](../src/neuropilot_local/cli.py#L201) e corpo ASGI vazio em `_refuse()` para `HEAD` em [dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L79), acompanhados de testes unitários curtos.
2. **Defesa em profundidade no construtor `FastAPI`:** passar `telemetry={"tracing": False, "metrics": False, "logs": False, "auto_configure": False}` em `create_app()` ([dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L126)), tornando explícito no código que os hooks nativos do FastAPI 0.167.0 permanecem desativados mesmo se algum chamador futuro importar SDKs no mesmo processo Python.
3. **Observação preventiva para a abertura do I5b (CSP):** a política atual `Content-Security-Policy: default-src 'none'` é ideal para respostas JSON de `/api/v1/*`, mas no I5b deverá ser diferenciada entre rotas JSON (`default-src 'none'`) e rotas HTML/SPA/visualização direta de mídia (`default-src 'self'`, sem CDN nem `unsafe-inline` de scripts), pois navegadores bloqueiam scripts/estilos/player `<video>` sob `default-src 'none'`.

---

## 16. Limitações e dívidas técnicas

- **Limitações herdadas e preservadas (não classificadas como defeito):**
  - **`I4B-06` (herdada e aceita no I4b.1):** `SessionStorage.read` continua sem limite próprio em módulo protegido; o dashboard executa leitura prévia limitada de 64 MiB (`_read_file`) antes de `SessionStorage.read`, usa `SessionStorage._session_dir` e documenta a janela TOCTOU residual em `/api/v1/about`.
  - **Ausência de transação conjunta de relatórios:** `verify_report_pair` e a releitura de `report.json` em `_report()` ocorrem em operações separadas sem lock do gravador; alterações concorrentes no disco são tratadas de forma conservadora (`report_projection = None`), sem proteção absoluta contra escritores concorrentes locais.
  - **Compatibilidade de MKV/H.264 em navegadores (`A04`):** não garantida universalmente; não há remux nem transcodificação.
- **Dívidas técnicas próprias do I5a (aceitáveis):**
  - Acoplamento intra-pacote a quatro funções/constantes privadas de [report.py](../src/neuropilot_local/report.py) (`_REDACTIONS`, `_open_regular`, `_read_file`, `_valid_document`) para respeitar a imutabilidade de módulos protegidos sem duplicar lógica sensível de segurança.
  - Sobrescrita de `uvicorn.Server.capture_signals` em [dashboard_server.py](../src/neuropilot_local/dashboard_server.py#L58-L72), vinculada ao comportamento de `uvicorn==0.56.0` fixado.
  - Leitura sem cache em `/api/v1/sessions` e `/api/v1/overview` (limitada a `max_catalog_entries = 2.000`, com releituras redundantes de `report.json` dentro de `overview()`, sem impacto funcional em catálogos locais usuais) e enumeração `os.scandir` da raiz não limitada antes do corte.
  - `info.version` de `/api/v1/openapi.json` fixado no momento de `create_app()`, enquanto os payloads de `/api/v1/health` e `/api/v1/about` consultam `current_version()` a cada requisição.
- **Funcionalidades legitimamente reservadas ao I5b (fora do I5a):** SPA React/TypeScript/Vite/Tailwind/shadcn seletivo/Recharts (6 páginas), suporte a build estático (`frontend/dist` / `--static-dir`), regras de frontend no `.gitignore`, testes Vitest/RTL/a11y, avaliação condicional do Playwright com Chrome local (`Q6`) e elevação final para `0.6.0` no encerramento completo do I5 (`A05`).

---

## 17. Estado final do Git

Confirmado ao término da auditoria (`git status --short --untracked-files=all`), **idêntico** ao diagnóstico inicial (nenhum arquivo criado, modificado ou adicionado ao índice durante a execução da auditoria, antes da persistência autorizada deste relatório em `docs/I5A_AUDIT.md`):

```text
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
```

`HEAD` permanece em `aac8c10e7858d75b8a78f9fe4b1c5c054516b57d`.

---

## 18. Parecer final

**Parecer final:** **`APPROVED WITH MINOR CHANGES`**

O backend local do dashboard (**I5a**) cumpre com alto rigor arquitetural os contratos de leitura confinada, projeção tipada allowlisted, sanitização, ausência de efeitos colaterais, independência de dependências opcionais para os sete comandos anteriores, preservação dos 111 pacotes da baseline e aprovação independente dos **885 testes (`-W error`)**. Recomenda-se:

1. Persistir integralmente este relatório em `docs/I5A_AUDIT.md` (conforme regra institucional de [AGENTS.md](../AGENTS.md#L22));
2. Decidir sobre a aceitação formal do desvio histórico do **Checkpoint A** (recomendada como aceitável pelas evidências mecânicas atuais);
3. Executar uma rodada curta de hardening **`I5a.1`** para corrigir obrigatoriamente **`I5A-01`** e **`I5A-02`** (e recomendavelmente **`I5A-03`** e **`I5A-04`**) antes de iniciar o **I5b**.

---

*Relatório de auditoria independente persistido integralmente em `docs/I5A_AUDIT.md` mediante autorização humana, antes de qualquer encaminhamento de correções.*
