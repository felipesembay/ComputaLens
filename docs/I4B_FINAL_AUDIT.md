# NeuroPilot — Relatório de Auditoria Independente Final do I4b/I4b.1 (Report Builder)

- **Escopo auditado:** implementação do I4b ([report.py](../src/neuropilot_local/report.py), [cli.py](../src/neuropilot_local/cli.py), [__init__.py](../src/neuropilot_local/__init__.py), [test_report.py](../tests/test_report.py)) e hardening I4b.1 ([test_report_hardening.py](../tests/test_report_hardening.py), [I4B_REVIEW_FIXES.md](I4B_REVIEW_FIXES.md) e documentação atualizada), sobre a baseline `49110fac82279043c294b74bd729c46617c1c5a7` (`main`, versão `0.5.0`).
- **Natureza da auditoria:** exclusivamente de leitura; nenhuma alteração foi feita em código, testes ou documentação durante a auditoria.
- **Separação rigorosa de evidências:**
  - **Observado pelo auditor:** leitura integral dos 12 documentos obrigatórios e dos 5 arquivos prioritários de código/testes, contagem estática de testes e verificação contratual linha a linha.
  - **Evidência fornecida pelo operador humano (não reproduzida pelo auditor):** Antigravity CLI `1.5.28` disponível, `727 passed in 4.48s`, `git diff --check` sem erros e `HEAD` em `49110fa`.
  - **Evidência histórica reportada pelo implementador (não reproduzida pelo auditor):** ciclo RED/GREEN/REFACTOR, `727 passed in 4.24s`, preservação dos 682 IDs de teste anteriores, fuzz sintético de 5.000 mutações, `git diff --check` / `git diff --check 49110fa` e instantâneos SHA-256 de 43/37 arquivos.

---

## 1. Parecer geral

**Parecer:** **`APPROVED`**

Os **7 achados originais** de [I4B_AUDIT.md](I4B_AUDIT.md) (`I4B-01` a `I4B-07`) e todas as **5 lacunas de cobertura** da Seção 6.1 foram tratados de forma limpa, proporcional e sem alterações em módulos protegidos: **6 achados `RESOLVED`** e **1 achado `RESOLVED WITH ACCEPTED LIMITATION`** (`I4B-06`, cuja limitação residual é aceitável no modelo de segurança local estabelecido e fica registrada como dívida técnica opcional).

- **Novos bloqueadores:** **0 CRITICAL, 0 HIGH, 0 MEDIUM, 0 LOW bloqueadores.**
- **Ressalva operacional de verificação:** nesta sessão ativa da CLI, o launcher de subprocessos do sandbox continuou falhando com referência ao binário antigo removido (Seção 2.1), impedindo a reprodução direta dos comandos de `pytest` e `git` pelo auditor. O parecer técnico sobre código, testes e documentação é `APPROVED`, apoiado na verificação estática integral do auditor e na execução independente já confirmada pelo operador (`727 passed in 4.48s`, `git diff --check` limpo, `HEAD` em `49110fa`); recomenda-se apenas que o operador confirme localmente `git status --short` e os arquivos não rastreados antes de criar o commit (Seção 10).

---

## 2. Verificações efetivamente executadas

### 2.1 Bloqueio do launcher na execução de comandos (Seção 7)

Ao tentar executar `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider` no sandbox, o comando falhou imediatamente antes do spawn com o mesmo erro da auditoria anterior:

```text
Command failed to run: fork/exec /home/felipe/.local/bin/agy.1796901864526454472.old: no such file or directory.
```

**Causa provável:** embora o Antigravity CLI `1.5.28` já esteja instalado em disco, **esta instância ativa da conversa** foi iniciada sob o executável anterior (posteriormente renomeado para `.old` e removido na atualização), mantendo a referência obsoleta até o reinício do processo da CLI. Em estrito cumprimento de [AGENTS.md](../AGENTS.md) e da Seção 7 (*"Se o launcher falhar novamente, registrar o bloqueio e não declarar as verificações como reproduzidas"*), o auditor **não** solicitou `BypassSandbox` e **não** declara reproduzidos os comandos:

| Comando obrigatório (Seção 7) | Reproduzido pelo auditor? | Estado das evidências disponíveis |
| --- | --- | --- |
| `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider` | **Não** (bloqueio do launcher) | **Fornecido pelo operador:** `727 passed in 4.48s`. **Reportado pelo implementador:** `727 passed in 4.24s`. **Conferido estaticamente pelo auditor:** `128` casos em [test_report.py](../tests/test_report.py) + `45` casos em [test_report_hardening.py](../tests/test_report_hardening.py) (`554 + 128 + 45 = 727`). |
| `git diff --check` | **Não** (bloqueio do launcher) | **Fornecido pelo operador:** sem erros. **Reportado pelo implementador:** código `0`. |
| `git diff --check 49110fa` | **Não** (bloqueio do launcher) | **Reportado pelo implementador:** código `0` ([I4B_REVIEW_FIXES.md](I4B_REVIEW_FIXES.md#L219)). |
| `git status --short` | **Não** (bloqueio do launcher) | **Reportado pelo implementador:** 8 modificados e 9 não rastreados ([I4B_REVIEW_FIXES.md](I4B_REVIEW_FIXES.md#L226-L228)). |
| `git rev-parse --short HEAD` | **Não** (bloqueio do launcher) | **Fornecido pelo operador:** `49110fa`. **Reportado pelo implementador:** `49110fac82279043c294b74bd729c46617c1c5a7`. |

### 2.2 Verificações estáticas executadas diretamente pelo auditor

- **Leitura integral dos 12 documentos obrigatórios** em seu estado atual pós-I4b.1: [AGENTS.md](../AGENTS.md), [README.md](../README.md), [ROADMAP.md](../ROADMAP.md), [ARCHITECTURE.md](ARCHITECTURE.md), [REQUIREMENTS.md](REQUIREMENTS.md), [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md), [I4B_PLAN_draft.md](I4B_PLAN_draft.md), [I4B_AUTHORIZATION.md](I4B_AUTHORIZATION.md), [I4B_PLAN.md](I4B_PLAN.md), [I4B_IMPLEMENTATION_REPORT.md](I4B_IMPLEMENTATION_REPORT.md), [I4B_AUDIT.md](I4B_AUDIT.md) e [I4B_REVIEW_FIXES.md](I4B_REVIEW_FIXES.md).
- **Leitura integral linha a linha dos 5 arquivos prioritários:** [report.py](../src/neuropilot_local/report.py) (1.188 linhas), [cli.py](../src/neuropilot_local/cli.py) (178 linhas), [__init__.py](../src/neuropilot_local/__init__.py) (3 linhas), [test_report.py](../tests/test_report.py) (1.223 linhas) e [test_report_hardening.py](../tests/test_report_hardening.py) (463 linhas).
- **Contagem estática exata de novos testes em [test_report_hardening.py](../tests/test_report_hardening.py):** 31 funções de teste, **45 casos parametrizados** (`10` I4B-01 + `8` I4B-03 + `2` I4B-04 + `2` I4B-05 + `4` I4B-06 + `7` I4B-07 + `12` lacunas da Seção 6.1 e ajuste redacional).

### 2.3 Avaliação crítica das evidências históricas reportadas (Seção 8)

As evidências de RED → GREEN → REFACTOR e fuzzing em [I4B_REVIEW_FIXES.md](I4B_REVIEW_FIXES.md#L103-L143) são **evidências históricas reportadas pelo implementador** (não reproduzidas nesta sessão), mas apresentam coerência técnica e transparência metodológica:
- **RED (`26 failed, 19 passed`):** o implementador registrou explicitamente a correção de um erro de fixture no primeiro RED e separou com honestidade os **26 casos que falharam pelos defeitos esperados** dos **19 casos que já passavam** (regressões preventivas para comportamentos já corretos e lacunas 1/3/4, explicitamente marcados como não constituindo evidência RED).
- **GREEN (`727 passed`) e REFACTOR (3 execuções completas aprovadas):** coerentes com a contagem estática (`682 + 45 = 727`) e com a execução independente do operador (`727 passed in 4.48s`).
- **Fuzz testing sintético (5.000 mutações, 0 exceções não tratadas, 1.482 classificadas como inválidas):** útil apenas como evidência exploratória complementar de robustez contra exceções inesperadas em `_valid_document`; em consonância com a Seção 8, a proporção `1.482 / 5.000` **não** é interpretada como métrica de cobertura ou eficácia (pois muitas mutações sintéticas alteram valores permitidos sem violar a estrutura rederivável por `render_markdown`), e o script de fuzz permaneceu fora do repositório.

---

## 3. Matriz dos sete achados originais (`I4B-01` a `I4B-07`) e lacunas da Seção 6.1

### 3.1 Matriz dos sete achados

| ID | Severidade original | Evidência original ([I4B_AUDIT.md](I4B_AUDIT.md)) | Correção efetivamente encontrada | Testes correspondentes ([test_report_hardening.py](../tests/test_report_hardening.py)) | Limitações residuais | Classificação final |
| --- | --- | --- | --- | --- | --- | --- |
| **I4B-01** | MEDIUM | `provenance.resources.schema_version` gravava `1` em arquivos vazios/inválidos e `None` em `unknown_schema` inteiro; `resources.origin` atribuía `jsonl_file`/`jsonl_schema_version = 1` antes de abrir o arquivo. | `_ResourcesParser.observed_schema` ([report.py](../src/neuropilot_local/report.py#L698), [L719-L729](../src/neuropilot_local/report.py#L719-L729)) registra apenas o inteiro efetivamente lido no cabeçalho; `provenance.resources.schema_version` usa `parser.observed_schema` ([L539](../src/neuropilot_local/report.py#L539)); `block["origin"]` inicia com `jsonl_file=None, jsonl_schema_version=None` ([L520](../src/neuropilot_local/report.py#L520)) e só recebe `resources.jsonl` + schema após consolidação em `present_valid`/`incomplete` ([L548](../src/neuropilot_local/report.py#L548)). | 10 casos ([L51-L100](../tests/test_report_hardening.py#L51-L100)): vazio, lixo, linha 1 não-cabeçalho, schema `2`, schema `"1"`, linha 3 inválida pós-cabeçalho, `missing_referenced`, `inconsistent`, `present_valid` e `incomplete`. | Nenhuma. | **RESOLVED** |
| **I4B-02** | MEDIUM | Frases obsoletas e contraditórias em `docs/REQUIREMENTS.md` (L64, L66: I4b não autorizado; I4a aguardando commit), `AGENTS.md` (L7: iniciar I4b ou posteriores) e vírgula ausente em `README.md` (L36). | Todas corrigidas e verificadas diretamente: [REQUIREMENTS.md](REQUIREMENTS.md#L7), [L54](REQUIREMENTS.md#L54), [L64](REQUIREMENTS.md#L64), [L66](REQUIREMENTS.md#L66), [L68](REQUIREMENTS.md#L68); [AGENTS.md](../AGENTS.md#L7); [README.md](../README.md#L36). | Inspeção documental direta pelo auditor (mais `grep` reportado pelo implementador). | Nenhuma. | **RESOLVED** |
| **I4B-03** | LOW | Comparações `!=` sem guarda de tipo permitiam `true`/`false` equivaler a `1`/`0` em `schema_version`, contexto de `quality.json` e verificações cruzadas de `resources.jsonl`. | `_is_schema` ([report.py](../src/neuropilot_local/report.py#L183-L184)) exige `type(value) is int`; `_same` ([L172-L180](../src/neuropilot_local/report.py#L172-L180)) implementa igualdade recursiva sensível a `bool` preservando igualdade numérica `int`/`float`. Aplicados em todos os pontos ([L388](../src/neuropilot_local/report.py#L388), [L418](../src/neuropilot_local/report.py#L418), [L725](../src/neuropilot_local/report.py#L725), [L761](../src/neuropilot_local/report.py#L761), [L801](../src/neuropilot_local/report.py#L801), [L812](../src/neuropilot_local/report.py#L812), [L815](../src/neuropilot_local/report.py#L815), [L852](../src/neuropilot_local/report.py#L852), [L958](../src/neuropilot_local/report.py#L958)). | 8 casos ([L105-L166](../tests/test_report_hardening.py#L105-L166)): `quality.json`, header/sample JSONL, `missed`/`collector_errors`/`final_samples`, contagem aninhada e `report.json` (`render_markdown`, `verify_report_pair`, `previous_report`). | Nenhuma. | **RESOLVED** |
| **I4B-04** | LOW | `unavailable_reasons` e `errors_by_source` acumulavam por chave bruta e sobrescreviam contagens em colisões pós-sanitização. | `_Builder._counts` ([report.py](../src/neuropilot_local/report.py#L320-L327)) sanitiza a chave antes de acumular e ordena o resultado; usado em `errors_by_source` ([L559-L560](../src/neuropilot_local/report.py#L559-L560)) e `unavailable_reasons` ([L601](../src/neuropilot_local/report.py#L601)). | 2 casos ([L171-L192](../tests/test_report_hardening.py#L171-L192)) validando soma `3 == missing_samples` e `1 + 2 == 3` após colapso para `<caminho>`. | Nenhuma. | **RESOLVED** |
| **I4B-05** | LOW | Nomes de métricas fora da allowlist eram copiados para `inconsistencies[].detail` em `resources_valid_count_mismatch`. | `_ResourcesParser._cross_check` ([report.py](../src/neuropilot_local/report.py#L802-L805)) só nomeia `key` quando `_group(key) is not None` ou `key in GROUP_REASON_KEYS`; demais aparecem como `"não reconhecida"` (e `expected_valid.get(key)` formatado via `_cell`). | 2 casos ([L197-L216](../tests/test_report_hardening.py#L197-L216)): nome desconhecido ausente de JSON e MD; nome conhecido mantido. | Nenhuma. | **RESOLVED** |
| **I4B-06** | LOW | `MANIFEST_READ_LIMIT` (64 MiB) só atuava na 3ª leitura de `manifest.json`, após duas leituras ilimitadas via `SessionStorage.read()`; adicionalmente, `_JsonlReader` rejeitava última linha sem `\n` com exatos `max_line_bytes`. | `_bounded_manifest` ([report.py](../src/neuropilot_local/report.py#L1111-L1119), chamado em [L1146](../src/neuropilot_local/report.py#L1146)) aplica `MANIFEST_READ_LIMIT` com `O_NOFOLLOW`/`O_NONBLOCK`/`S_ISREG` antes de `storage.read`, sem alterar módulos protegidos. `_JsonlReader` ([L254-L285](../src/neuropilot_local/report.py#L254-L285)) conta `+ 1` apenas em linhas terminadas por `\n`, aceitando última linha sem terminador de exatos `max_line_bytes`. | 4 casos ([L221-L271](../tests/test_report_hardening.py#L221-L271)): manifesto acima do limite recusado antes de `SessionStorage.read`, manifesto no limite exato aceito, symlink/FIFO recusados, última linha sem `\n` em `last` vs `last - 1`. | `SessionStorage.read` continua sem limite próprio; janela residual de troca entre leituras; uso do método interno `SessionStorage._session_dir`. Avaliadas e **aceitas** na Seção 4. | **RESOLVED WITH ACCEPTED LIMITATION** |
| **I4B-07** | LOW | `verify_report_pair()` não validava `options`, não ancorava caminho relativo antes de `reject_symlinks`, e `_valid_document` aceitava `report: {}` com digest coerente (classificando como `missing_markdown`/`mismatch` em vez de `invalid_json`). | `verify_report_pair` ([report.py](../src/neuropilot_local/report.py#L988-L990)) valida `isinstance(options, ReportOptions)` com `ValidationError` e normaliza com `normalize_root(session_dir)`. `_valid_document` ([L970-L973](../src/neuropilot_local/report.py#L970-L973)) valida rederivação via `render_markdown(document)`, classificando falha estrutural como `invalid_json` (e `previous_report.valid = False`). | 7 casos ([L276-L328](../tests/test_report_hardening.py#L276-L328)): `options` inválidas, `replace`/`options` em `report_session`, caminho relativo e links `link/` + `link/../link/`, `report: {}` com e sem MD (somente leitura) e `previous_report.valid = False`. | Pequena redundância não bloqueadora: `verify_report_pair` chama `render_markdown` uma 2ª vez em [L1023](../src/neuropilot_local/report.py#L1023) após `_valid_document`. | **RESOLVED** |

### 3.2 Verificação das 5 lacunas da Seção 6.1 da auditoria original e ajuste redacional

- **Lacuna 1 (interrupção na fase `"completed"`):** coberta em [L333-L350](../tests/test_report_hardening.py#L333-L350) (API + CLI código `130`, mensagem honesta `"verifique o par"` sem prometer preservação).
- **Lacuna 2 (validação de argumentos em `report_session` e `verify_report_pair`):** coberta em [L276-L288](../tests/test_report_hardening.py#L276-L288).
- **Lacuna 3 (`~/`, campos adicionais de qualidade/recursos e erro da CLI com caminho do host):** coberta em [L353-L382](../tests/test_report_hardening.py#L353-L382).
- **Lacuna 4 (`verify_report_pair` com MD symlink/FIFO e JSON acima do limite; alvo FIFO/diretório com `--replace`):** coberta em [L385-L424](../tests/test_report_hardening.py#L385-L424).
- **Lacuna 5 (`provenance.resources.schema_version` e `resources.origin` em todos os estados):** coberta nos 10 casos de `I4B-01` ([L51-L100](../tests/test_report_hardening.py#L51-L100)).
- **Ajuste redacional na falha da 2ª substituição (`_persist`, `had_json`):** [report.py](../src/neuropilot_local/report.py#L1078), [L1093-L1097](../src/neuropilot_local/report.py#L1093-L1097), [L1187](../src/neuropilot_local/report.py#L1187) distingue corretamente ausência vs existência prévia de `report.json` (incluindo o caso de `--replace` sobre `report.md` órfão), com 2 testes em [L427-L463](../tests/test_report_hardening.py#L427-L463).

---

## 4. Avaliação das limitações residuais e decisão arquitetural sobre `I4B-06`

Em conformidade com a Seção 6, as três limitações residuais documentadas pelo implementador em [I4B_REVIEW_FIXES.md](I4B_REVIEW_FIXES.md#L181-L185) foram avaliadas frente ao modelo de segurança estabelecido do NeuroPilot (operação local em estação do próprio usuário, diretório de sessão `0o700`, sem entradas remotas não confiáveis, escritores serializados por `recording_lock`, e restrição D7 de não modificar módulos protegidos sem necessidade concreta):

1. **`SessionStorage.read` continua sem limite próprio:** a autorização [I4B_AUTHORIZATION.md](I4B_AUTHORIZATION.md#L197-L220) (A04) definiu tetos obrigatórios para `quality.json`, `resources.jsonl`, relatório anterior, linhas e bytes por linha — não exigiu alteração de `storage.py`/`json_io.py` para `manifest.json`. A leitura prévia `_bounded_manifest` bloqueia o cenário normal de manifesto acima de 64 MiB antes da leitura ilimitada, sem violar D7.
2. **Condição de corrida residual (TOCTOU) entre `_bounded_manifest` e `SessionStorage.read`:** explorá-la exigiria um processo local concorrente substituindo `manifest.json` dentro da janela de microssegundos entre as leituras (ou antes da releitura em [L1160](../src/neuropilot_local/report.py#L1160)) em pasta privada já controlada pelo próprio usuário. Mesmo nessa hipótese, a conferência de conteúdo sob `recording_lock` ([L1160-L1171](../src/neuropilot_local/report.py#L1160-L1171)) aborta a geração sem gravar relatório corrompido nem sobrescrever relatórios anteriores. Não há comprometimento de integridade, confidencialidade ou persistência.
3. **Dependência do método privado `SessionStorage._session_dir` ([report.py](../src/neuropilot_local/report.py#L1118)):** trata-se de acoplamento intra-pacote (`neuropilot_local`) a um helper estável de 4 linhas ([storage.py](../src/neuropilot_local/storage.py#L52-L56)) que evita duplicar a validação de UUID/symlinks e respeita a imutabilidade de `storage.py`.

**Decisão arquitetural:** as três limitações são **ACEITAS** dentro do modelo de segurança local do MVP. **Não** se recomenda modificar `storage.py` ou `json_io.py` nesta fase; o conjunto fica registrado como **dívida técnica opcional** (Seção 9).

---

## 5. Preservação da baseline (`49110fa`)

- **Escopo estático verificado pelo auditor:**
  - [__init__.py](../src/neuropilot_local/__init__.py) mantém exatamente `0.5.0`;
  - [cli.py](../src/neuropilot_local/cli.py) permanece idêntico ao auditado no I4b (178 linhas; nenhum comando anterior alterado);
  - [test_report.py](../tests/test_report.py) permanece preservado com os 128 casos originais;
  - [test_report_hardening.py](../tests/test_report_hardening.py) acrescenta 45 casos isolados importando as barreiras `autouse` (`forbid_real_tools_and_sensors`) de `test_report.py`.
- **Evidências de preservação dos 554 testes da baseline e dos 682 testes pré-hardening:**
  - Confirmadas como **evidência fornecida pelo operador** (`727 passed in 4.48s`, `HEAD` em `49110fa`, `git diff --check` limpo) e **reportadas pelo implementador** (`0` IDs ausentes entre os 682 anteriores, `682 passed` com `--ignore=tests/test_report_hardening.py`, SHA-256 dos 37 arquivos pré-I4b intacto exceto `cli.py`/`__init__.py` e dos 43 arquivos pré-I4b.1 intacto exceto `report.py`/`docs/I4B_PLAN.md`, `src/controller/` e `src/dataset/` vazios).
  - **Limitação da auditoria:** a verificação mecânica via `git status --short`, `git diff --check 49110fa` e inspeção de arquivos não rastreados via Git **não foi reproduzida pelo auditor** nesta sessão devido ao bloqueio do launcher (Seção 2.1).

---

## 6. Consistência documental

Todos os 12 documentos obrigatórios estão alinhados entre si após o I4b.1:
- [AGENTS.md](../AGENTS.md#L7), [README.md](../README.md#L36), [ROADMAP.md](../ROADMAP.md#L116-L138), [ARCHITECTURE.md](ARCHITECTURE.md#L136-L154), [REQUIREMENTS.md](REQUIREMENTS.md#L7) ([L54](REQUIREMENTS.md#L54), [L64](REQUIREMENTS.md#L64), [L66](REQUIREMENTS.md#L66), [L68](REQUIREMENTS.md#L68)), [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md#L3-L26), [I4B_PLAN.md](I4B_PLAN.md#L319-L333) e [I4B_REVIEW_FIXES.md](I4B_REVIEW_FIXES.md) refletem consistentemente: I4a/I4a.1 versionado em `49110fa`; I4b/I4b.1 implementado em escopo sintético, versão `0.5.0`, `727` testes, `experimental_evaluation = not_evaluated`, sem commit; I5 e I6 não autorizados.
- Os registros históricos [I4B_PLAN_draft.md](I4B_PLAN_draft.md), [I4B_AUTHORIZATION.md](I4B_AUTHORIZATION.md), [I4B_IMPLEMENTATION_REPORT.md](I4B_IMPLEMENTATION_REPORT.md) e [I4B_AUDIT.md](I4B_AUDIT.md) foram preservados integralmente.

---

## 7. Segurança e privacidade

- Confinamento de caminhos, recusa de links simbólicos (inclusive relativos `link/../link` em `verify_report_pair` via `normalize_root`), recusa sem bloqueio de FIFOs/diretórios (`O_NOFOLLOW | O_NONBLOCK` + `S_ISREG`), travamento via `recording_lock` sem mascarar erros de segurança, persistência dual com `fsync` prévio e ordem `report.md` → `report.json`, e preservação da exceção original na limpeza permanecem íntegros e agora fortalecidos por `I4B-06` e `I4B-07`.
- Privacidade reforçada por `I4B-04` (somas preservadas após sanitização) e `I4B-05` (nenhum nome de métrica fora da allowlist em `inconsistencies`), com cobertura ampliada em [test_report_hardening.py](../tests/test_report_hardening.py#L353-L382) (`~/`, `completeness.notes`, `conformance.items.*.reason`, `unavailable` e erro da CLI com caminho absoluto).
- `experimental_evaluation` permanece fixo em `"not_evaluated"`; nenhuma ferramenta externa, sensor, tela ou dado privado é acessado.

---

## 8. Novos achados

- **CRITICAL:** 0.
- **HIGH:** 0.
- **MEDIUM:** 0.
- **LOW bloqueadores:** 0.
- **Observação menor não bloqueadora (informativa):** em [verify_report_pair](../src/neuropilot_local/report.py#L1004-L1026), `render_markdown(document)` é executado dentro de `_valid_document` ([L971](../src/neuropilot_local/report.py#L971)) para validar a estrutura e novamente em [L1023](../src/neuropilot_local/report.py#L1023) para comparar com `report.md`. Não representa defeito nem risco funcional (a função é pura e rápida); eventual reaproveitamento do texto retornado por `_valid_document` é mera melhoria opcional futura.

---

## 9. Dívidas técnicas opcionais

Ficam registradas como dívidas técnicas opcionais (sem necessidade de ação para o encerramento do I4b/I4b.1):
1. **Resíduo aceito de `I4B-06`:** adicionar suporte opcional a limite de bytes e exposição pública de resolução de diretório de sessão em `storage.py`/`json_io.py` caso esses módulos venham a ser revisados em incremento futuro autorizado, eliminando a janela TOCTOU residual e o acoplamento a `SessionStorage._session_dir`.
2. Recusar estruturalmente múltiplas amostras `trigger="final"` no mesmo `resources.jsonl` (hoje somente a última é exibida).
3. Subcomando CLI dedicado para `verify_report_pair` (hoje disponível apenas como API).
4. Reaproveitar em `verify_report_pair` a string já renderizada em `_valid_document` para evitar a segunda chamada a `render_markdown`.
5. `fsync` do diretório pai após `os.replace` (consistente com os módulos anteriores).
6. Avaliação experimental de critérios CA-* e geração de relatórios sobre sessões reais (somente quando explicitamente autorizadas em fases futuras).

---

## 10. Recomendação de encerramento

**Recomendação:** **aprovar o encerramento técnico e formal do I4b/I4b.1** (`APPROVED`), sem necessidade de nova rodada de hardening.

Antes de realizar eventual commit/push (permanece não autorizado nesta etapa):
1. Persistir integralmente este relatório em `docs/I4B_FINAL_AUDIT.md` (mediante autorização humana).
2. Atualizar o estado documental de encerramento do I4b/I4b.1, se desejado, em etapa documental específica.
3. Confirmar localmente no terminal do operador (já que o launcher desta sessão estava bloqueado): `git status --short`, ausência de espaços finais nos arquivos novos não rastreados (`tests/test_report_hardening.py`, `docs/I4B_*.md`, `src/neuropilot_local/report.py`), e preservação de `49110fa` antes de versionar.

---

*Relatório de auditoria independente final persistido integralmente em `docs/I4B_FINAL_AUDIT.md` mediante autorização humana.*
