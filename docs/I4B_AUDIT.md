# NeuroPilot — Relatório de Auditoria Independente do I4b (Report Builder)

- **Escopo auditado:** implementação offline e genérica do Report Builder (`report.py`, subcomando `report` em `cli.py`, versão `0.5.0` em `__init__.py`, 128 casos sintéticos em `tests/test_report.py` e atualização documental sobre a baseline `49110fac82279043c294b74bd729c46617c1c5a7`).
- **Natureza da auditoria:** exclusivamente de leitura; nenhuma alteração foi feita em código, testes ou documentação durante a auditoria.
- **Separação de evidências:** achados de código, testes e documentação foram **observados diretamente pelo auditor** via leitura integral dos arquivos; execuções de `pytest` e `git` reportadas em [I4B_IMPLEMENTATION_REPORT.md](I4B_IMPLEMENTATION_REPORT.md) são registradas como **evidências fornecidas pelo implementador**, não reproduzidas na sessão de auditoria devido a bloqueio do launcher do ambiente de execução (detalhado na Seção 2).

---

## 1. Parecer geral

**Parecer:** **`APPROVED WITH MINOR CHANGES`**

A implementação do I4b é arquiteturalmente sólida, concisa, aderente ao escopo genérico/offline e respeita os princípios centrais de [I4B_AUTHORIZATION.md](I4B_AUTHORIZATION.md) (decisões D1–D8 e ajustes A01–A06), sem alterações em módulos protegidos, sem julgamento de critérios CA-* (`experimental_evaluation = "not_evaluated"` preservado integralmente) e sem ampliação de escopo.

Não foram encontrados defeitos **CRITICAL** nem **HIGH**. Foram identificados **2 achados MEDIUM** e **5 achados LOW**:

- **Bloqueadores para encerramento (MEDIUM):** `I4B-01` (imprecisão de proveniência em `provenance.resources.schema_version` e `resources.origin` quando `resources.jsonl` é ausente, vazio, inválido, de schema desconhecido ou inconsistente) e `I4B-02` (contradições textuais remanescentes em [REQUIREMENTS.md](REQUIREMENTS.md) e [AGENTS.md](../AGENTS.md), descumprindo parcialmente a instrução explícita de corrigir o status de versionamento do I4a).
- **Condição adicional obrigatória antes do encerramento:** reprodução independente dos comandos `pytest -W error`, `git diff --check`, `git diff --check 49110fa` e verificação de baseline/arquivos protegidos em sessão com shell funcional, uma vez que o launcher de comandos do sandbox falhou nesta sessão.

---

## 2. Resultado das verificações executadas

### 2.1 Verificações de execução de comandos (bloqueio ambiental)

Todas as tentativas de executar os comandos autorizados no sandbox (`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider`, `git diff --check`, `git diff --check 49110fa`) falharam antes de iniciar o processo filho com erro do binário do launcher do ambiente:

```text
Command failed to run: fork/exec /home/felipe/.local/bin/agy.1796901864526454472.old: no such file or directory.
```

Em conformidade com [AGENTS.md](../AGENTS.md) (*"Trabalhar no sandbox; nesta fase, não solicitar acesso fora dele"*) e `RES-09`, o auditor **não** solicitou execução fora do sandbox e **não** declara como reproduzidos os resultados de execução.

| Verificação autorizada | Estado nesta auditoria | Evidência disponível |
| --- | --- | --- |
| `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider` | **Não reproduzida pelo auditor** (bloqueio do launcher) | Reportada pelo implementador: `682 passed in 3.84s` ([I4B_IMPLEMENTATION_REPORT.md](I4B_IMPLEMENTATION_REPORT.md#L208)). Contagem estática conferida pelo auditor em [test_report.py](../tests/test_report.py): **65 funções, 128 casos parametrizados** (`554 + 128 = 682`). |
| `git diff --check` e `git diff --check 49110fa` | **Não reproduzidas pelo auditor** (bloqueio do launcher) | Reportadas pelo implementador com código `0` ([I4B_IMPLEMENTATION_REPORT.md](I4B_IMPLEMENTATION_REPORT.md#L209-L210)). |
| Integridade de arquivos protegidos / `git status` | **Inspeção estática parcial** (`read_file`); conferência Git/SHA-256 **não reproduzida** | Implementador reportou SHA-256 conferido em 37 arquivos, apenas `cli.py` e `__init__.py` modificados em código ([I4B_IMPLEMENTATION_REPORT.md](I4B_IMPLEMENTATION_REPORT.md#L148-L160)). |

### 2.2 Verificações estáticas realizadas diretamente pelo auditor

- Leitura integral dos 13 documentos obrigatórios: [AGENTS.md](../AGENTS.md), [README.md](../README.md), [ROADMAP.md](../ROADMAP.md), [ARCHITECTURE.md](ARCHITECTURE.md), [REQUIREMENTS.md](REQUIREMENTS.md), [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md), [I4A_AUDIT.md](I4A_AUDIT.md), [I4A_REVIEW_FIXES.md](I4A_REVIEW_FIXES.md), [I4A_FINAL_AUDIT.md](I4A_FINAL_AUDIT.md), [I4B_PLAN_draft.md](I4B_PLAN_draft.md), [I4B_AUTHORIZATION.md](I4B_AUTHORIZATION.md), [I4B_PLAN.md](I4B_PLAN.md) e [I4B_IMPLEMENTATION_REPORT.md](I4B_IMPLEMENTATION_REPORT.md).
- Leitura integral linha a linha dos arquivos prioritários: [report.py](../src/neuropilot_local/report.py) (1.139 linhas), [cli.py](../src/neuropilot_local/cli.py) (178 linhas), [__init__.py](../src/neuropilot_local/__init__.py) (3 linhas) e [test_report.py](../tests/test_report.py) (1.223 linhas).
- Inspeção de compatibilidade de contratos nos módulos anteriores: [paths.py](../src/neuropilot_local/paths.py), [json_io.py](../src/neuropilot_local/json_io.py), [config.py](../src/neuropilot_local/config.py), [manifest.py](../src/neuropilot_local/manifest.py), [storage.py](../src/neuropilot_local/storage.py), [session.py](../src/neuropilot_local/session.py), [resources.py](../src/neuropilot_local/resources.py), [quality.py](../src/neuropilot_local/quality.py) e [test_cli.py](../tests/test_cli.py).

---

## 3. Matriz D1–D8 ([I4B_AUTHORIZATION.md](I4B_AUTHORIZATION.md))

| ID | Requisito original | Evidência encontrada na implementação | Testes correspondentes | Limitações identificadas | Classificação |
| --- | --- | --- | --- | --- | --- |
| **D1** | Aceitar v1 em `created` (somente administrativo/config/limites; gravação, qualidade e recursos ausentes); aceitar v2/v3 encerrados (`completed`/`failed`/`interrupted`); recusar `created`/`recording`/`stopping` em v2/v3 e manifestos inválidos/ausentes/desconhecidos. | `_check_state` ([report.py](../src/neuropilot_local/report.py#L1074-L1077)) e `SessionStorage.read` ([report.py](../src/neuropilot_local/report.py#L1098-L1099)); v1 tratado em `_Builder.session`/`resources`/`storage` ([report.py](../src/neuropilot_local/report.py#L326-L327), [L484-L492](../src/neuropilot_local/report.py#L484-L492), [L605-L607](../src/neuropilot_local/report.py#L605-L607)). `quality.json` solto em v1 é rejeitado como `inconsistent` em [L395](../src/neuropilot_local/report.py#L395). | 19 casos em [test_report.py](../tests/test_report.py#L321-L414) (v1/v2/v3, estados finais e motivos de parada, 6 combinações ativas recusadas, 4 manifestos inválidos/desconhecidos, sessão ausente). | Não há teste explícito de `quality.json` órfão em sessão v1 (embora o código cubra). | **RESOLVED** |
| **D2** | Permitir geração com artefatos opcionais ausentes, inválidos, incompletos, inconsistentes ou de schema desconhecido, registrando motivos/proveniência sem promover dados inválidos/inconsistentes; abortar em violações de segurança, limites ou E/S preservando anteriores; saída 0 = apenas geração bem-sucedida. | `quality()` ([report.py](../src/neuropilot_local/report.py#L344-L410)) retorna `checks=None`/`summary=None` fora de `present_valid`. `resources()` ([report.py](../src/neuropilot_local/report.py#L480-L525)) retorna `metrics=None` fora de `present_valid`/`incomplete`. Erros de segurança/limite/E/S propagam de `_open_regular`/`_read_file`/`_JsonlReader` antes da persistência. | [test_report.py](../tests/test_report.py#L418-L494), [L541-L664](../tests/test_report.py#L541-L664), [L1029-L1164](../tests/test_report.py#L1029-L1164). | **`I4B-01` (MEDIUM):** `provenance.resources.schema_version` grava `1` em arquivos vazios/inválidos e `resources.origin` afirma `jsonl_schema_version: 1` mesmo com `resources.jsonl` ausente, inválido, `unknown_schema` ou inconsistente. | **PARTIALLY RESOLVED** |
| **D3** | `--replace` preserva integralmente os relatórios anteriores em qualquer falha antes da primeira substituição (leitura, validação, segurança, serialização, preparação de temporários, limites). | Toda leitura, validação, serialização (`render_markdown` + `json.dumps`), rechecagem `_check_targets` e escrita + `fsync` dos dois temporários ocorrem antes do primeiro `_replace_file` ([report.py](../src/neuropilot_local/report.py#L1111-L1138), [L1042-L1050](../src/neuropilot_local/report.py#L1042-L1050)). | [test_report.py](../tests/test_report.py#L803-L842), [L1117-L1142](../tests/test_report.py#L1117-L1142). | Nenhum desvio identificado no contrato D3. | **RESOLVED** |
| **D4** | Preparar e sincronizar (`fsync`) ambos os temporários antes das substituições; substituir `report.md` antes de `report.json`; preservar JSON anterior se a 2ª substituição falhar com aviso explícito de dessincronização; `verify_report_pair()` somente leitura, sem reparo automático, sem alegar transação conjunta. | `_persist` ([report.py](../src/neuropilot_local/report.py#L1042-L1071)) executa `md_temp` + `json_temp` (cada um com `_fsync`), substitui `REPORT_MD`, depois `REPORT_JSON`; em `OSError` na 2ª substituição lança `NeuroPilotError` com aviso explícito de dessincronização e sem reparo. `verify_report_pair` ([L951-L993](../src/neuropilot_local/report.py#L951-L993)) nunca escreve. | [test_report.py](../tests/test_report.py#L803-L886), [L964-L1024](../tests/test_report.py#L964-L1024). | Frase da exceção em [L1058](../src/neuropilot_local/report.py#L1058) assume existência de `report.json` anterior mesmo em primeira geração (`replace=False`); `I4B-07` em `verify_report_pair`. Não comprometem o núcleo de D4. | **RESOLVED** |
| **D5** | Omitir `configuration.sessions_root`; seleção explícita de campos (allowlist); sem cópia indiscriminada de configurações/diagnósticos/erros; sem vazamento de caminhos privados ou credenciais. | `_Builder.session` ([report.py](../src/neuropilot_local/report.py#L315-L324)) usa allowlist fixa sem `sessions_root`; `_quality_summary` copia apenas `messages_count` (sem `sample`); `final_sample.errors` omite `detail`; `sanitize_text` ([L146-L165](../src/neuropilot_local/report.py#L146-L165)) aplicado a campos textuais e erros da CLI `report`. | [test_report.py](../tests/test_report.py#L666-L674), [L691-L727](../tests/test_report.py#L691-L727). | `I4B-05` (LOW): chave de métrica desconhecida pode aparecer em `inconsistencies[].detail` em caso de `resources_valid_count_mismatch` (caminhos/segredos continuam redigidos por `sanitize_text`). | **PARTIALLY RESOLVED** |
| **D6** | Estatísticas computacionais genéricas sobre fixtures sintéticas; separar máquina global vs árvore de processos; usar periódicas (`tick`) e `final` separada; documentar convenção de percentis/desvio padrão; preservar unidades, disponibilidade e motivos; nunca transformar ausente em zero; sem métricas de pilotagem/drones. | `METRIC_GROUPS` ([report.py](../src/neuropilot_local/report.py#L67-L75)) separa `host_global`, `neuropilot_tree` e `video_growth`; `_resource_details` ([L558-L598](../src/neuropilot_local/report.py#L558-L598)) usa `Fraction` + `quality.describe` exclusivamente em `ticks`, mantém `final_sample` à parte, `null` para denominadores zero/ausentes e documenta convenção em `FIXED_WARNINGS` ([L91-L95](../src/neuropilot_local/report.py#L91-L95)). | [test_report.py](../tests/test_report.py#L498-L548). | `I4B-04` (LOW): colisão de chaves pós-sanitização em `unavailable_reasons` sobrescreve contagem em vez de somar. Múltiplas amostras `final` não são recusadas estruturalmente (usa apenas `finals[-1]`). | **PARTIALLY RESOLVED** |
| **D7** | Elevar versão para `0.5.0`; reutilizar funções compatíveis sem modificar módulos protegidos (`quality.py`, `manifest.py`, `resources.py`, `recorder.py`, `session.py`, etc.). | `__version__ = "0.5.0"` em [__init__.py](../src/neuropilot_local/__init__.py#L3). Reutiliza `analysis_digest`, `describe`, `QUALITY_FILE`, `QUALITY_SCHEMA`, `RESOURCES_FILE`, `RESOURCES_SCHEMA`, `recording_lock`, `utc_now`, `SessionStorage`, `path_argument`, `reject_symlinks`, `_object`, `_constant`. Inspeção estática confirma compatibilidade dos contratos. | Verificado em [test_report.py](../tests/test_report.py#L340) (`__version__ == "0.5.0"`). | Verificação por `git diff --exit-code 49110fa` nos arquivos protegidos não pôde ser executada pelo auditor (bloqueio do launcher); depende de conferência no ambiente. | **RESOLVED** *(condicionado à conferência Git)* |
| **D8** | Somente fixtures sintéticas genéricas em `tmp_path`; sem sessões reais, dados privados, drones ou simuladores; não iniciar I5/I6. | [test_report.py](../tests/test_report.py#L37-L64) usa exclusivamente `tmp_path` e barreiras `autouse` bloqueando `shutil.which`, `shutil.disk_usage`, `subprocess.run`, `mss`, `mss.exception` e `psutil`. Nenhuma menção ou funcionalidade de I5/I6 ou pilotagem/drones. | Toda a suíte [test_report.py](../tests/test_report.py) (128 casos). | Nenhuma limitação no código/testes. | **RESOLVED** |

---

## 4. Matriz A01–A06 ([I4B_AUTHORIZATION.md](I4B_AUTHORIZATION.md))

| ID | Requisito original | Evidência encontrada na implementação | Testes correspondentes | Limitações identificadas | Classificação |
| --- | --- | --- | --- | --- | --- |
| **A01** | Diferenciar `KeyboardInterrupt` antes vs durante a persistência; informar quando anteriores estão preservados e quando estado final é indeterminado/dessincronizado; preservar código `130`; testes sintéticos por fase; sem garantias falsas. | `ReportInterrupted(phase)` ([report.py](../src/neuropilot_local/report.py#L119-L125)), `_Phase` + `_checkpoint` em `_persist` ([L1048-L1063](../src/neuropilot_local/report.py#L1048-L1063)) e `REPORT_INTERRUPT_MESSAGES` / `REPORT_INTERRUPT_UNKNOWN` em [cli.py](../src/neuropilot_local/cli.py#L64-L80), [L163-L174](../src/neuropilot_local/cli.py#L163-L174). Código `130` preservado; nenhuma fase pós-persistência promete preservação integral. | 9 casos em [test_report.py](../tests/test_report.py#L890-L960) cobrindo `before_persistence`, `replacing_markdown`, `markdown_replaced`, `replacing_json` e `KeyboardInterrupt` sem fase. | Fase `"completed"` existe em `_checkpoint`/`REPORT_INTERRUPT_MESSAGES`, mas não está parametrizada nos testes (menor; comportamento é honesto). | **RESOLVED** |
| **A02** | `report.json` canônico; preparar e sincronizar ambos temporários; substituir `report.md` antes de `report.json`; preservar JSON anterior em falha da 2ª substituição; avisar dessincronização; documentar ausência de transação conjunta; preservar exceção original em falha secundária de limpeza. | `_persist` ([report.py](../src/neuropilot_local/report.py#L1042-L1071)) executa `fsync` em ambos, substitui `report.md` → `report.json`, avisa dessincronização em `OSError` da 2ª substituição e usa `error.add_note(...)` sem caminho do host quando `_unlink` falha. Documentado em `report.py`, `cli.py --help`, [I4B_PLAN.md](I4B_PLAN.md) e [ARCHITECTURE.md](ARCHITECTURE.md). | [test_report.py](../tests/test_report.py#L803-L886) (falha nos 2 `fsync`, 1ª e 2ª substituição, falha de limpeza preservando exceção original e sem vazar caminho). | Texto da exceção da 2ª substituição ([L1058](../src/neuropilot_local/report.py#L1058)) diz *"o report.json anterior foi preservado"* mesmo quando não existia relatório anterior (pequeno ajuste redacional). | **RESOLVED** |
| **A03** | Privacidade além de `sessions_root`: allowlist explícita, sem cópias indiscriminadas, sanitização de textos/erros/diagnósticos, sem exposição de caminhos privados e credenciais, testes com segredos fictícios em múltiplos campos. | Allowlist em `_Builder.session`/`_checks`/`_quality_summary`/`_resource_details`/`storage`; `sanitize_text` ([report.py](../src/neuropilot_local/report.py#L146-L165)) remove raízes privadas, caminhos absolutos, `~/`, `Bearer`, userinfo de URL, `chave=valor` e `AKIA*` e trunca em 240 chars; erros da CLI `report` sanitizados em [cli.py](../src/neuropilot_local/cli.py#L160). | [test_report.py](../tests/test_report.py#L666-L674), [L691-L727](../tests/test_report.py#L691-L727), [L868-L885](../tests/test_report.py#L868-L885). | `I4B-05` (LOW): nome de métrica não reconhecida pode vazar em `inconsistencies[].detail` (se não casar com regex de segredo). Teste de segredos não exercita `~/` nem erros da CLI com código 1 (`OSError` contendo caminho absoluto). | **PARTIALLY RESOLVED** |
| **A04** | Limites padrão (64 MiB quality, 128 MiB resources, 64 MiB relatório anterior, 200.000 linhas, 1 MiB/linha), validação de configuráveis, aplicação durante a leitura efetiva, sem bloqueio em FIFO (`O_NONBLOCK`), recusa de symlinks e não regulares, testes de fronteira, preservar anteriores, não equiparar limite de arquivo a limite de memória do processo. | `ReportOptions` ([report.py](../src/neuropilot_local/report.py#L101-L116)) valida `type(v) is int and v >= 1` com defaults exatos; `_open_regular` ([L186-L203](../src/neuropilot_local/report.py#L186-L203)) usa `O_RDONLY \| O_NOFOLLOW \| O_CLOEXEC \| O_NONBLOCK` + `S_ISREG`; `_read_capped` ([L174-L183](../src/neuropilot_local/report.py#L174-L183)) e `_JsonlReader` ([L230-L269](../src/neuropilot_local/report.py#L230-L269)) aplicam limites nos bytes lidos (mesmo após erro estrutural no JSONL). Docstring e docs distinguem limite de arquivo de limite de memória. | 22 casos em [test_report.py](../tests/test_report.py#L1029-L1164) (symlinks, FIFO/diretório em fontes, validação e defaults de `ReportOptions`, fronteiras exatas `N` vs `N-1`, pipe no `_read_capped`, preservação de anteriores). | `I4B-06` (LOW): `MANIFEST_READ_LIMIT` (64 MiB) só atua na 3ª leitura, após `SessionStorage.read()` ler sem limite. `_JsonlReader` ([L262](../src/neuropilot_local/report.py#L262)) rejeita linha final sem `\n` de exatos `max_line_bytes` (conservador por 1 byte). | **RESOLVED** *(com ressalva LOW `I4B-06`)* |
| **A05** | `verify_report_pair()` cobrindo 7 estados (`absent`, `missing_json`, `missing_markdown`, `invalid_json`, `invalid_markdown`, `mismatch`, `consistent`), nomenclatura documentada e testada, estritamente somente leitura e sem reparo. | `PAIR_STATES` ([report.py](../src/neuropilot_local/report.py#L61-L62)) e `verify_report_pair` ([L951-L993](../src/neuropilot_local/report.py#L951-L993)) implementam exatamente os 7 estados, rederivando o Markdown e verificando marcador e SHA-256 sem nenhuma escrita. Documentado em [I4B_PLAN.md](I4B_PLAN.md#L244-L256). | 12 casos em [test_report.py](../tests/test_report.py#L964-L1025) verificando `PAIR_STATES`, todos os 7 estados e imutabilidade do snapshot + links. | `I4B-07` (LOW): não valida `isinstance(options, ReportOptions)`; JSON estruturalmente incompleto com digest válido pode cair em `missing_markdown`/`mismatch` em vez de `invalid_json`; caminho relativo não ancora `cwd` antes de `reject_symlinks`. | **PARTIALLY RESOLVED** |
| **A06** | Código de saída `0` significa exclusivamente sucesso na geração (não aprova integridade, disponibilidade, CA-* ou desempenho); preservar `failed`/`inconclusive`, ausências e inconsistências; `experimental_evaluation = not_evaluated`. | `FIXED_WARNINGS` ([report.py](../src/neuropilot_local/report.py#L85-L90)), `_report_result` e `--help` em [cli.py](../src/neuropilot_local/cli.py#L54-L56), [L82-L94](../src/neuropilot_local/cli.py#L82-L94); `experimental_evaluation` fixo em `"not_evaluated"` ([report.py](../src/neuropilot_local/report.py#L645)); vereditos reproduzidos literalmente. | [test_report.py](../tests/test_report.py#L471-L494), [L1183-L1190](../tests/test_report.py#L1183-L1190), [L1217-L1223](../tests/test_report.py#L1217-L1223). | Nenhuma limitação identificada. | **RESOLVED** |

---

## 5. Achados classificados por severidade

**Resumo:** `0 CRITICAL` · `0 HIGH` · `2 MEDIUM` · `5 LOW`

### CRITICAL
Nenhum achado.

### HIGH
Nenhum achado.

### MEDIUM

#### `I4B-01` — Proveniência e origem de `resources.jsonl` registram `schema_version = 1` mesmo quando o arquivo é vazio, inválido, ausente, inconsistente ou de esquema desconhecido
- **Arquivo e linhas:** [report.py](../src/neuropilot_local/report.py#L494-L495), [report.py](../src/neuropilot_local/report.py#L514-L516)
- **Descrição objetiva:**
  1. Em `provenance["resources"]` ([L514-L515](../src/neuropilot_local/report.py#L514-L515)), o código grava `"schema_version": RESOURCES_SCHEMA if status != "unknown_schema" else None`. Quando `resources.jsonl` está vazio (`b""`), corrompido ou sem cabeçalho (`status == "invalid"`), `status != "unknown_schema"` é verdadeiro e o relatório afirma `schema_version: 1` sem jamais ter lido um cabeçalho válido. Além disso, para `unknown_schema` (ex.: `schema_version: 2`), o valor observado não é preservado (diferentemente de `quality.json` em [L361-L362](../src/neuropilot_local/report.py#L361-L362), que só registra o inteiro realmente observado).
  2. Em `block["origin"]` ([L494-L495](../src/neuropilot_local/report.py#L494-L495)), `{"manifest_monitoring": True, "jsonl_file": "resources.jsonl", "jsonl_schema_version": 1}` é preenchido **antes** de abrir/validar `resources.jsonl`. Assim, mesmo nos estados `missing_referenced`, `invalid`, `unknown_schema` ou `inconsistent`, `report.resources.origin` continua atribuindo origem a `resources.jsonl` esquema 1.
- **Evidência:** leitura direta de `_Builder.resources` em [report.py](../src/neuropilot_local/report.py#L493-L524).
- **Impacto:** violação de precisão epistêmica e proveniência (D2 / RNF-09): o JSON canônico declara uma versão de esquema não observada e atribui origem a um arquivo inexistente, corrompido ou rejeitado.
- **Recomendação:** rastrear em `_ResourcesParser` o `observed_schema_version` efetivamente encontrado no cabeçalho (padrão `None`, exigindo `type(v) is int`), usá-lo em `provenance["resources"]["schema_version"]`, e preencher `jsonl_file`/`jsonl_schema_version` em `block["origin"]` apenas quando `resources.jsonl` for efetivamente consolidado (`present_valid` ou `incomplete`), mantendo `None` nos demais casos (preservando `"manifest_monitoring": True`). Adicionar testes de regressão para todos esses estados.
- **Correção antes do encerramento:** **Sim (obrigatória).**

#### `I4B-02` — Contradições remanescentes na documentação de fase e no status de versionamento do I4a
- **Arquivos e linhas:** [REQUIREMENTS.md](REQUIREMENTS.md#L64), [REQUIREMENTS.md](REQUIREMENTS.md#L66), [AGENTS.md](../AGENTS.md#L7) *(e erro de pontuação menor em [README.md](../README.md#L36))*
- **Descrição objetiva:**
  1. [REQUIREMENTS.md](REQUIREMENTS.md#L66) mantém no fim do bloco do I4a/I4a.1: *"O versionamento/commit aguarda aprovação humana"* e *"pertencem ao I4b, não autorizado"*, contradizendo [L7](REQUIREMENTS.md#L7), [L54](REQUIREMENTS.md#L54) e [L68](REQUIREMENTS.md#L68) do mesmo arquivo e descumprindo parcialmente a determinação explícita de [I4B_AUTHORIZATION.md](I4B_AUTHORIZATION.md#L316) (*"Corrigir o status de versionamento do I4a e a versão desatualizada no README"*).
  2. [REQUIREMENTS.md](REQUIREMENTS.md#L64) ainda termina com *"e I4b (relatórios, ainda não autorizado)"*.
  3. [AGENTS.md](../AGENTS.md#L7) ainda afirma *"Não modificar código ou testes fora do escopo autorizado, iniciar I4b ou posteriores..."* no mesmo parágrafo em que registra o I4b como autorizado e implementado.
  4. [README.md](../README.md#L36) omite vírgula entre `em primeiro plano` e `` `resources.py` ``.
- **Evidência:** leitura direta das linhas citadas nos arquivos do repositório.
- **Impacto:** diretrizes conflitantes para agentes subsequentes ([AGENTS.md](../AGENTS.md)) e registro contraditório do estado de versionamento do I4a e de autorização do I4b nos requisitos oficiais.
- **Recomendação:** alinhar [REQUIREMENTS.md](REQUIREMENTS.md#L64) e [L66](REQUIREMENTS.md#L66) (registrando I4a/I4a.1 versionado em `49110fa` e I4b autorizado/implementado sem julgamento de CA-*), corrigir [AGENTS.md](../AGENTS.md#L7) para `iniciar I5 ou posteriores`, e inserir a vírgula em [README.md](../README.md#L36).
- **Correção antes do encerramento:** **Sim (obrigatória).**

### LOW

#### `I4B-03` — Booleanos JSON (`true`/`false`) aceitos como inteiros `1`/`0` em validações de `schema_version` e comparações cruzadas
- **Arquivo e linhas:** [report.py](../src/neuropilot_local/report.py#L363), [L393](../src/neuropilot_local/report.py#L393), [L695](../src/neuropilot_local/report.py#L695), [L731](../src/neuropilot_local/report.py#L731), [L781](../src/neuropilot_local/report.py#L781), [L784](../src/neuropilot_local/report.py#L784), [L821](../src/neuropilot_local/report.py#L821), [L927](../src/neuropilot_local/report.py#L927)
- **Descrição objetiva:** em Python, `True == 1` e `False == 0`. Em [L361](../src/neuropilot_local/report.py#L361) o código exige `type(...) is int` para `provenance["schema_version"]`, mas em [L363](../src/neuropilot_local/report.py#L363) compara `document.get("schema_version") != QUALITY_SCHEMA` (`1`) — aceitando `"schema_version": true` como schema 1 enquanto deixa `provenance.schema_version = None`. O mesmo padrão ocorre no cabeçalho/linhas de `resources.jsonl`, em `render_markdown`, em `_valid_document` e nas comparações de `summary` ([L781](../src/neuropilot_local/report.py#L781), [L784](../src/neuropilot_local/report.py#L784), onde `"missed": false` equivale a `0` e `"final_samples": true` equivale a `1`).
- **Evidência:** inspeção estática das comparações `!=` sem guarda de tipo.
- **Impacto:** arquivos JSON malformados ou adulterados com booleanos no lugar de `0`/`1` não são rejeitados como `unknown_schema`/`invalid`/`inconsistent`.
- **Recomendação:** aplicar verificação estrita de tipo (`type(v) is int and v == ...`) para `schema_version` e igualdade sensível a tipo nas verificações cruzadas de `summary` e `context`.
- **Correção antes do encerramento:** Recomendada (não bloqueadora isoladamente, mas trivial de corrigir junto com `I4B-01`).

#### `I4B-04` — Colisão pós-sanitização em `unavailable_reasons` e `errors_by_source` sobrescreve contagens em vez de somá-las
- **Arquivo e linhas:** [report.py](../src/neuropilot_local/report.py#L533-L534), [L569-L575](../src/neuropilot_local/report.py#L569-L575)
- **Descrição objetiva:** `reasons` acumula contagens pelas chaves brutas ([L569-L570](../src/neuropilot_local/report.py#L569-L570)) e só sanitiza ao construir o dicionário final `{self.text(k): v for k, v in sorted(reasons.items())}` ([L575](../src/neuropilot_local/report.py#L575)). Se dois motivos distintos colapsarem para o mesmo texto sanitizado (por exemplo, dois caminhos absolutos distintos virando `"<caminho>"`), o segundo sobrescreve o primeiro e `sum(unavailable_reasons.values()) < missing_samples`. O mesmo vale para `errors_by_source` ([L533-L534](../src/neuropilot_local/report.py#L533-L534)).
- **Evidência:** leitura direta das compreensões de dicionário em `_resource_details`.
- **Impacto:** perda silenciosa de contagem quando múltiplos textos brutos compartilham a mesma representação sanitizada.
- **Recomendação:** sanitizar a chave antes de somar no acumulador (`key = self.text(raw); acc[key] = acc.get(key, 0) + count`) e ordenar o dicionário resultante.
- **Correção antes do encerramento:** Recomendada (não bloqueadora).

#### `I4B-05` — Nomes de métricas não reconhecidas podem aparecer em `inconsistencies[].detail` em `resources_valid_count_mismatch`
- **Arquivo e linhas:** [report.py](../src/neuropilot_local/report.py#L769-L774) (em contraste com [L555-L557](../src/neuropilot_local/report.py#L555-L557))
- **Descrição objetiva:** em `_resource_details` ([L555-L557](../src/neuropilot_local/report.py#L555-L557)), métricas fora de `METRIC_GROUPS` são contadas sem copiar seus nomes. Entretanto, em `_ResourcesParser._cross_check` ([L772-L774](../src/neuropilot_local/report.py#L772-L774)), se uma métrica não reconhecida tiver divergência de contagem entre `resources.jsonl` e `manifest.json`, o texto `f"métrica {key}: ..."` copia `key` para `inconsistencies[].detail` (caminhos/credenciais ainda são redigidos por `sanitize_text`, mas identificadores arbitrários fora da allowlist passam).
- **Evidência:** inspeção direta de `_cross_check` vs `_resource_details`.
- **Impacto:** pequena brecha na política estrita de allowlist de nomes de métricas (A03).
- **Recomendação:** incluir `key` em `detail` apenas quando `_group(key) is not None` ou `key in GROUP_REASON_KEYS`; caso contrário, registrar `"métrica não reconhecida"`.
- **Correção antes do encerramento:** Recomendada (não bloqueadora).

#### `I4B-06` — `MANIFEST_READ_LIMIT` (64 MiB) é aplicado apenas na terceira leitura de `manifest.json`, após duas leituras ilimitadas por `SessionStorage.read()`
- **Arquivo e linhas:** [report.py](../src/neuropilot_local/report.py#L55), [L1098](../src/neuropilot_local/report.py#L1098), [L1111](../src/neuropilot_local/report.py#L1111), [L1116](../src/neuropilot_local/report.py#L1116) (chamando [storage.py](../src/neuropilot_local/storage.py#L125) → [json_io.py](../src/neuropilot_local/json_io.py#L27))
- **Descrição objetiva:** `report.py` define `MANIFEST_READ_LIMIT = 64 * MIB` e lê `manifest_bytes` com `_read_file(..., MANIFEST_READ_LIMIT, ...)` em [L1116](../src/neuropilot_local/report.py#L1116). Contudo, as chamadas prévias `storage.read(session_id)` em [L1098](../src/neuropilot_local/report.py#L1098) e [L1111](../src/neuropilot_local/report.py#L1111) usam `read_json(target)` → `path.read_text()`, que não possui limite de tamanho. Um `manifest.json` artificialmente gigante (> 64 MiB) é carregado inteiro antes de `MANIFEST_READ_LIMIT` atuar.
- **Evidência:** rastreamento direto de `_generate` → `SessionStorage.read` → `read_json`.
- **Impacto:** baixo (A04 não exigiu limite configurável para `manifest.json`, e `storage.py` é protegido; ainda assim, `MANIFEST_READ_LIMIT` no código sugere proteção anterior à leitura que hoje não ocorre antes de `storage.read()`).
- **Recomendação:** sem alterar `storage.py`, executar uma checagem/leitura limitada de `manifest.json` (após `validate_session_id` e `reject_symlinks`) antes de chamar `storage.read(session_id)`, ou deixar explícito que a leitura validada via `SessionStorage` é ilimitada e o teto de 64 MiB se aplica apenas à releitura para hash (conforme já parcialmente observado em [I4B_IMPLEMENTATION_REPORT.md](I4B_IMPLEMENTATION_REPORT.md#L169)).
- **Correção antes do encerramento:** Opcional.

#### `I4B-07` — Validações de entrada e classificação estrutural em `verify_report_pair()`
- **Arquivo e linhas:** [report.py](../src/neuropilot_local/report.py#L922-L939), [L951-L992](../src/neuropilot_local/report.py#L951-L992)
- **Descrição objetiva:**
  1. Ao contrário de `report_session` ([L1083-L1084](../src/neuropilot_local/report.py#L1083-L1084)), `verify_report_pair` não valida `isinstance(options, ReportOptions)`: um argumento inválido levanta `AttributeError` em vez de `ValidationError`.
  2. `_valid_document` ([L922-L939](../src/neuropilot_local/report.py#L922-L939)) não verifica a estrutura mínima interna de `document["report"]` (ex.: se é rederivável por `render_markdown`). Se um `report.json` tiver `report: {}` com `report_digest` consistente e `execution.outputs.markdown_sha256` textual, ele é aceito como válido por `_previous()` e, em `verify_report_pair()`, resulta em `missing_markdown` (se `report.md` faltar) ou `mismatch` (se `report.md` existir e `render_markdown` levantar `KeyError` em [L988-L989](../src/neuropilot_local/report.py#L988-L989)) em vez de `invalid_json`.
  3. Quando `session_dir` é um caminho relativo, `reject_symlinks(directory)` ([L954](../src/neuropilot_local/report.py#L954)) não ancora em `Path.cwd()` antes da checagem (diferentemente de `normalize_root` em [paths.py](../src/neuropilot_local/paths.py#L42-L45)).
- **Evidência:** leitura direta de `_valid_document` e `verify_report_pair`.
- **Impacto:** pequeno desvio de ergonomia de API e de classificação em casos sintéticos extremos de `report.json` truncado estruturalmente mas com digest recalculado.
- **Recomendação:** validar `isinstance(options, ReportOptions)` em `verify_report_pair`, normalizar/verificar ancestrais do caminho quando relativo e validar se `render_markdown(document)` é executável dentro de `_valid_document` (classificando falha estrutural do JSON como `invalid_json`).
- **Correção antes do encerramento:** Opcional.

---

## 6. Avaliação da estratégia de testes

### 6.1 Cobertura e qualidade dos 128 casos em [test_report.py](../tests/test_report.py)

- **Contagem estática confirmada:** 65 funções de teste expandindo para **128 casos parametrizados** (alinhado ao número reportado pelo implementador).
- **Barreiras de isolamento (`autouse`):** [forbid_real_tools_and_sensors](../tests/test_report.py#L37-L64) bloqueia `shutil.which`, `shutil.disk_usage`, `subprocess.run`, `mss`, `mss.exception` e `psutil`. A barreira é completa e segue o endurecimento consolidado no I4a.1.
- **Qualidade das asserções:** os testes verificam comportamento real (estatísticas exatas, `null` vs zero, 9 casos estruturais de JSONL com número da linha, 5 divergências de contexto em `quality.json`, preservação integral em falhas de `fsync` e 1ª substituição, dessincronização controlada na 2ª substituição + `verify_report_pair == "mismatch"`, interrupções por fase, fronteiras exatas `N` vs `N-1`, pipe real para `_read_capped` independente de `stat`, FIFO real com `os.mkfifo` comprovando não bloqueio). Não foram encontrados testes triviais ou que passem por razões incorretas na versão final.
- **Lacunas pontuais de cobertura (não bloqueadoras, úteis caso haja rodada de ajustes):**
  1. Interrupção na fase `"completed"` (`_checkpoint("completed")` / `REPORT_INTERRUPT_MESSAGES["completed"]`) não está testada.
  2. Validação de argumentos inválidos em `report_session(..., replace=1, options="x")` e `verify_report_pair(..., options="x")` não está testada.
  3. Teste de privacidade ([L700-L727](../tests/test_report.py#L700-L727)) não cobre `~/...`, nem campos textuais adicionais (`conformance.items.*.reason`, `completeness.notes`, `unavailable`), nem sanitização de erro da CLI com código `1` (ex.: `OSError` contendo caminho absoluto do host).
  4. `verify_report_pair` não testa `report.md` como symlink/FIFO nem relatórios acima de `max_previous_report_bytes`; `_check_targets` não testa FIFO/diretório como alvo existente (`report.json`/`report.md`) com `--replace`.
  5. Ausência de teste verificando `provenance["resources"]["schema_version"]` e `resources["origin"]` em `resources.jsonl` vazio/inválido/desconhecido/ausente (justamente onde `I4B-01` escapou).

### 6.2 Avaliação crítica das evidências RED → GREEN → REFACTOR

As evidências em [I4B_IMPLEMENTATION_REPORT.md](I4B_IMPLEMENTATION_REPORT.md#L91-L118) e [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md#L19-L24) não puderam ser verificadas historicamente por logs externos, mas apresentam **alta transparência metodológica**:
- O implementador distinguiu corretamente **RED 1** (`ImportError` na coleta) de **RED 2** (esqueleto com `NotImplementedError` → `127 failed, 555 passed`) e **reconheceu explicitamente** que `test_cli_syntax_error_is_exit_2` passou em RED 2 pelo motivo errado (subcomando ausente já devolvia código 2 no `argparse`).
- No **GREEN**, relatou com honestidade a falha real encontrada em `md_marker` (digest adulterado com 65 dígitos hexadecimais não casava com `{64}` e caía em `invalid_markdown` em vez de `mismatch`, motivando o ajuste do regex `MARKER` para `[0-9a-f]+`).
- No **REFACTOR**, removeu estado compartilhado de classe (`_ResourcesParser.last` → `self.parsed`), eliminou duplicação com `_no_previous()` e removeu `repr` de `OSError` na nota de limpeza — novamente sinalizando com honestidade que o reforço do teste de nota de limpeza não configurou evidência RED.

---

## 7. Preservação da baseline (`49110fa`)

- **Escopo de código inspecionado:** em [__init__.py](../src/neuropilot_local/__init__.py) apenas `__version__` foi atualizado (`0.4.0` → `0.5.0`); em [cli.py](../src/neuropilot_local/cli.py) foi adicionado somente o subcomando `report` e seus helpers (`REPORT_INTERRUPT_MESSAGES`, `REPORT_INTERRUPT_UNKNOWN`, `_report_result`), preservando intactos `validate-config`, `create`, `list`, `show`, `record` e `analyze` (inclusive `PROTECTIVE_EXIT = 3` e `_record_outcome`).
- **Módulos anteriores consultados:** [paths.py](../src/neuropilot_local/paths.py), [json_io.py](../src/neuropilot_local/json_io.py), [config.py](../src/neuropilot_local/config.py), [manifest.py](../src/neuropilot_local/manifest.py), [storage.py](../src/neuropilot_local/storage.py), [session.py](../src/neuropilot_local/session.py), [resources.py](../src/neuropilot_local/resources.py), [quality.py](../src/neuropilot_local/quality.py) e [test_cli.py](../tests/test_cli.py) não apresentam sinais de alteração.
- **Ressalva obrigatória:** a confirmação mecânica via `git status`, `git diff --exit-code 49110fa -- <protegidos>` e `pytest` dos 554 testes anteriores **não foi reproduzida pelo auditor** devido ao bloqueio do launcher (Seção 2.1), permanecendo como evidência reportada pelo implementador a ser confirmada pelo operador antes de qualquer commit.

---

## 8. Segurança e privacidade

- **Confinamento e links simbólicos:** `SessionStorage.read` confina `session_id` (UUID v4 canônico) e rejeita symlinks no diretório e nos artefatos; `_open_regular` usa `reject_symlinks` + `os.open(..., O_RDONLY | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK)` + `stat.S_ISREG(fstat)`; `_check_targets` rejeita symlinks (inclusive quebrados) e alvos não regulares antes de ler ou substituir, e revalida antes da persistência; lock `.recording.lock` como symlink propaga `ValidationError` sem mascaramento como concorrência ([report.py](../src/neuropilot_local/report.py#L1106-L1110)).
- **Arquivos especiais e limites:** `O_NONBLOCK` + `S_ISREG` impede bloqueio em FIFOs; `_read_capped` e `_JsonlReader` aplicam tetos sobre bytes efetivamente lidos (com ressalva menor `I4B-06` para a leitura inicial de `manifest.json` via `SessionStorage.read`).
- **Persistência e permissões:** temporários criados com `tempfile.mkstemp` (`0o600`), escritos completamente via `memoryview` e sincronizados com `fsync` antes de qualquer `os.replace`; limpeza no `except BaseException` preserva a exceção original via `add_note` usando apenas `path.name` e `strerror` (sem vazar caminho do host).
- **Privacidade:** `sessions_root` nunca é copiado; `packets`/`decode` copiam apenas `messages_count` (sem amostras de stderr); `final_sample.errors` omite `detail`; `sanitize_text` cobre raízes privadas, caminhos absolutos (sem destruir razões como `1/1000` ou `60/1`), `~/`, `Bearer`, userinfo de URL, `chave=valor` e chaves `AKIA*`; erros da CLI `report` passam por `sanitize_text`. Ressalva menor `I4B-05` sobre nomes de métricas desconhecidas em `inconsistencies`.
- **Isolamento de estado:** todas as estruturas mutáveis (`_Builder`, `_ResourcesParser`, `_JsonlReader`, `_Phase`) são estritamente por instância; `ReportOptions` é `@dataclass(frozen=True)`.

---

## 9. Consistência documental

- [I4B_AUTHORIZATION.md](I4B_AUTHORIZATION.md) e [I4B_PLAN.md](I4B_PLAN.md) refletem com fidelidade a autorização e o contrato efetivamente implementado (incluindo os 7 estados de `verify_report_pair`, as fases de interrupção, os limites padrão e a precedência da autorização sobre [I4B_PLAN_draft.md](I4B_PLAN_draft.md)).
- [ARCHITECTURE.md](ARCHITECTURE.md), [ROADMAP.md](../ROADMAP.md) e [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md) estão coerentes com o estado atual (I4a/I4a.1 em `49110fa`; I4b implementado em `0.5.0`, aguardando auditoria; I5/I6 não autorizados).
- **Divergências encontradas (consolidadas em `I4B-02`):** frases obsoletas remanescentes em [REQUIREMENTS.md](REQUIREMENTS.md#L64), [L66](REQUIREMENTS.md#L66) e [AGENTS.md](../AGENTS.md#L7), além da vírgula ausente em [README.md](../README.md#L36).

---

## 10. Limitações e dívidas técnicas

### 10.1 Verificação das limitações declaradas pelo implementador ([I4B_IMPLEMENTATION_REPORT.md](I4B_IMPLEMENTATION_REPORT.md#L162-L171))

Todas as 7 limitações declaradas pelo implementador correspondem ao comportamento real do código, com **um acréscimo importante**:
- O implementador declara corretamente que `quality.json` (até 64 MiB) é carregado inteiro em memória e que limites de arquivo não são limites de memória do processo; cabe acrescentar que `resources.jsonl` (até 128 MiB / 200.000 linhas) também mantém todas as amostras periódicas (`ticks`) em memória durante o parse e converte valores para `Fraction` no cálculo exato de percentis/desvio padrão (compatível com A04, pois limites de arquivo não são apresentados como limites de RAM).
- O implementador declara corretamente que a releitura do manifesto usa limite fixo de 64 MiB enquanto a leitura validada segue `SessionStorage` (corroborando o comportamento observado em `I4B-06`).

### 10.2 Limitações desta auditoria e dívidas técnicas futuras

- **Limitação da auditoria:** impossibilidade de executar `pytest` e `git` localmente por erro de `fork/exec` no launcher do sandbox; toda validação de runtime precisa ser confirmada diretamente pelo operador ou em sessão restaurada.
- **Limitações operacionais preservadas:** validação exclusivamente sintética em `tmp_path`; nenhuma sessão real consolidada; `experimental_evaluation` permanece `"not_evaluated"`; sem transação atômica conjunta entre `report.md` e `report.json`; sem `fsync` do diretório pai; sanitização textual é heurística (mitigada por allowlist).
- **Dívidas técnicas opcionais (fora do escopo do I4b):** subcomando CLI dedicado para `verify_report_pair`, recusa explícita de múltiplas amostras `trigger="final"` no mesmo `resources.jsonl`, ajuste redacional da mensagem de falha na 2ª substituição quando não havia `report.json` anterior, e posterior avaliação experimental de critérios CA-* quando explicitamente autorizada.

---

## 11. Recomendação de encerramento ou correção

**Recomendação:** **não encerrar nem commitar o I4b ainda**; executar uma rodada curta e pontual de correções (`I4b.1`):

1. **Obrigatório antes do encerramento:**
   - Corrigir **`I4B-01`** (precisão de `provenance.resources.schema_version` e `resources.origin` para `resources.jsonl` ausente/vazio/inválido/desconhecido/inconsistente) com regressões.
   - Corrigir **`I4B-02`** (remover contradições residuais em [REQUIREMENTS.md](REQUIREMENTS.md#L64), [L66](REQUIREMENTS.md#L66), [AGENTS.md](../AGENTS.md#L7) e a vírgula em [README.md](../README.md#L36)).
   - Executar e registrar independentemente (em ambiente com shell operacional): `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider`, `git diff --check`, `git diff --check 49110fa` e conferência de `git status`/arquivos protegidos.
2. **Recomendado na mesma rodada pontual (baixo custo, maior rigor):**
   - Aplicar `I4B-03` (rejeitar booleanos como `0`/`1`), `I4B-04` (somar contagens pós-sanitização em `unavailable_reasons`/`errors_by_source`), `I4B-05` (não copiar nomes de métricas desconhecidas em `inconsistencies`), e opcionalmente `I4B-06`/`I4B-07`.

---

*Relatório persistido integralmente em `docs/I4B_AUDIT.md` mediante autorização humana, antes de qualquer encaminhamento de correções.*
