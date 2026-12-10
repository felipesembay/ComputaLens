# I4b.1 — Correções da auditoria independente do Report Builder

Destinatários: auditor independente (auditoria final) e operador humano.

- **Autor:** agente implementador (Claude Code).
- **Data:** 2026-12-10.
- **Fonte dos achados:** [I4B_AUDIT.md](I4B_AUDIT.md), relatório integral e preservado sem alteração. Parecer: `APPROVED WITH MINOR CHANGES`, com 0 CRITICAL, 0 HIGH, 2 MEDIUM e 5 LOW.
- **Autorização:** "NeuroPilot — Autorização de hardening I4b.1", fornecida pelo usuário em 2026-12-10. Corrigir obrigatoriamente I4B-01 e I4B-02. Corrigir também I4B-03, I4B-04 e I4B-05. Tratar I4B-06 e I4B-07 somente dentro dos contratos existentes.
- **Estado:** correções aplicadas em escopo sintético, **sem commit**. Versão mantida em 0.5.0. Aguarda auditoria independente final e aprovação humana.

Categorias de evidência:

- **observado pelo agente:** comandos executados nesta sessão;
- **fornecido pelo usuário:** autorização e auditoria;
- **evidência do auditor:** leitura estática registrada em I4B_AUDIT.md.

O auditor não conseguiu executar comandos na sessão dele (falha do launcher). As execuções abaixo foram feitas pelo agente implementador e não substituem a reprodução independente pedida na seção 11 da auditoria.

## 1. Matriz dos sete achados

| ID | Severidade | Situação | Correção (resumo) |
| --- | --- | --- | --- |
| I4B-01 | MEDIUM | Corrigido | `provenance.resources.schema_version` registra só o inteiro lido no cabeçalho. `resources.origin.jsonl_*` só é preenchido quando o arquivo é consolidado (`present_valid`/`incomplete`) |
| I4B-02 | MEDIUM | Corrigido | Frases contraditórias removidas de REQUIREMENTS e AGENTS; vírgula do README restaurada |
| I4B-03 | LOW | Corrigido | `_is_schema` (inteiro estrito) e `_same` (igualdade sensível a tipo) em schemas, contexto do `quality.json`, contagens e campos do `summary` |
| I4B-04 | LOW | Corrigido | `_Builder._counts` sanitiza a chave antes de somar (`unavailable_reasons`, `errors_by_source`) |
| I4B-05 | LOW | Corrigido | `resources_valid_count_mismatch` só nomeia métricas da allowlist; as demais aparecem como "não reconhecida" |
| I4B-06 | LOW | Corrigido dentro do contrato, com limitação residual | Leitura limitada de `manifest.json` (64 MiB, sem links, só arquivo regular) antes do `SessionStorage.read` ilimitado. Limite por linha do JSONL deixou de ser conservador em 1 byte para a última linha sem terminador |
| I4B-07 | LOW | Corrigido | `verify_report_pair` valida `options` e normaliza o caminho com `normalize_root`. `_valid_document` exige corpo rederivável por `render_markdown`; caso contrário, `invalid_json` |

Também foi feito um ajuste redacional citado na auditoria, em D4/A02 e na seção 10.2: a mensagem de falha na substituição de `report.json` não afirma mais que um JSON anterior foi preservado quando ele não existia.

## 2. Evidências originais (auditoria, seção 5)

- **I4B-01:**
  - `provenance["resources"]["schema_version"]` gravava `RESOURCES_SCHEMA if status != "unknown_schema" else None`. Com isso, um arquivo vazio ou inválido aparecia como schema 1, e em `unknown_schema` o valor lido era descartado.
  - `block["origin"]` atribuía `resources.jsonl`, schema 1, antes de abrir o arquivo.
- **I4B-02:**
  - REQUIREMENTS: "(relatórios, ainda não autorizado)", "pertencem ao I4b, não autorizado" e "O versionamento/commit aguarda aprovação humana";
  - AGENTS: "iniciar I4b ou posteriores";
  - README: faltava a vírgula antes de `` `resources.py` ``.
- **I4B-03:** comparações `!=` sem guarda de tipo, nas quais `true`/`false` equivaliam a `1`/`0`.
- **I4B-04:** contagens acumuladas por chave bruta e sanitizadas só no final, de modo que chaves colapsadas se sobrescreviam.
- **I4B-05:** `f"métrica {key}: ..."` copiava nomes fora da allowlist.
- **I4B-06:**
  - `MANIFEST_READ_LIMIT` só atuava na terceira leitura, depois de duas leituras ilimitadas via `SessionStorage.read`;
  - `_JsonlReader` recusava uma última linha sem `\n` com exatamente `max_line_bytes`.
- **I4B-07:**
  - `verify_report_pair` não validava `options`, causando `AttributeError`;
  - um `report.json` com `report: {}` e digest coerente era aceito;
  - um caminho relativo não era ancorado.

## 3. Correções implementadas (`src/neuropilot_local/report.py`)

- **I4B-01.**
  - `_ResourcesParser.observed_schema` guarda o `schema_version` do cabeçalho somente quando a linha 1 é um cabeçalho e o valor é inteiro (`type(v) is int`).
  - `provenance.resources.schema_version` usa esse valor. Exemplos:
    - vazio ou cabeçalho ilegível → `null`;
    - cabeçalho com `2` → `2`;
    - cabeçalho com `"1"` → `null`;
    - cabeçalho válido seguido de linha inválida → `1`.
  - `resources.origin` começa como `{"manifest_monitoring": true, "jsonl_file": null, "jsonl_schema_version": null}` e só recebe `resources.jsonl` e o schema lido depois da consolidação.
- **I4B-02.** Documentação alinhada: I4a/I4a.1 versionado em `49110fa`; I4b autorizado e implementado sem julgamento de CA-*; I5 e seguintes não autorizados.
- **I4B-03.**
  - `_is_schema(value, expected)` exige `type(value) is int`.
  - `_same(a, b)` é recursivo em dicionários e listas e nunca iguala booleanos a inteiros. `int` e `float` continuam comparáveis numericamente.
  - Aplicado em `quality.json` (schema e `context`), no cabeçalho e nas linhas do JSONL, em `valid_samples_by_metric`, nos campos de `SUMMARY_FIELDS`, em `final_samples`, em `render_markdown` e em `_valid_document`.
- **I4B-04.** `_Builder._counts` sanitiza cada chave, soma as contagens já sanitizadas e ordena o resultado.
- **I4B-05.** O nome da métrica só entra no `detail` quando `_group(key)` reconhece a métrica ou quando `key` está em `GROUP_REASON_KEYS`.
- **I4B-06.**
  - `_bounded_manifest` lê `manifest.json` antes de `storage.read`, com:
    - `O_NOFOLLOW` e `S_ISREG`;
    - o mesmo confinamento do `SessionStorage`: chama o método privado `SessionStorage._session_dir`, que valida o UUID e recusa links, sem alterar o módulo protegido;
    - limite de 64 MiB.
  - `_JsonlReader._count` recebe o tamanho com o terminador só quando ele existe. Uma linha intermediária ainda em montagem é recusada apenas quando, mesmo sem terminador, já excede o limite.
- **I4B-07.**
  - `verify_report_pair` recusa `options` que não seja `ReportOptions`, com `ValidationError`.
  - Usa `normalize_root(session_dir)`, que ancora caminhos relativos em `cwd`, verifica os componentes originais e normaliza.
  - `_valid_document` chama `render_markdown` e classifica falhas estruturais (`KeyError`, `TypeError`, `ValueError`, `AttributeError`, `IndexError`) como inválidas. Isso vale para `verify_report_pair` (`invalid_json`) e para `previous_report.valid = false`.
- **Mensagem de falha na substituição de `report.json`.** Depende da existência de um JSON anterior:
  - com JSON anterior: "anterior preservado, `report.md` possivelmente dessincronizado";
  - sem JSON anterior: "`report.json` não existia e não foi criado; `report.md` ficou sem fonte canônica".

Não houve mudança em `cli.py`, `__init__.py`, módulos protegidos ou `tests/test_report.py`.

## 4. Testes de regressão (`tests/test_report_hardening.py`, 45 casos novos)

O arquivo reutiliza as fixtures e barreiras autouse de `tests/test_report.py` por importação. Ele não altera nenhum caso existente.

| Achado / lacuna (auditoria 6.1) | Casos |
| --- | --- |
| I4B-01 (lacuna 5) | 6 estados de schema observado (vazio, cabeçalho ilegível, primeira linha não cabeçalho, schema `2`, schema `"1"`, linha inválida após cabeçalho válido); `missing_referenced`; `inconsistent`; `present_valid` e `incomplete` mantêm a origem |
| I4B-03 | `quality.json` com schema `true`; cabeçalho com schema `true`; amostra com schema `true`; `missed`/`collector_errors`=`false` e `final_samples`=`true` no `summary`; contagem aninhada `true`; `report.json` com schema `true` (`render_markdown`, `verify` e relatório anterior) |
| I4B-04 | Motivos de indisponibilidade colapsados somam 3; `errors_by_source` colapsado soma 1+2 |
| I4B-05 | Nome desconhecido ausente do JSON e do MD; nome conhecido mantido |
| I4B-06 | Manifesto acima do limite recusado antes de `SessionStorage.read`; manifesto exatamente no limite aceito; manifesto como link e como FIFO; última linha sem terminador com exatamente `max_line_bytes` aceita e com `max_line_bytes − 1` recusada |
| I4B-07 (lacuna 2) | `verify_report_pair(options="x")`; `report_session(replace=1)` e `report_session(options="x")`; caminho relativo aceito e links relativos (inclusive `link/../link`) recusados; `report: {}` com digest coerente → `invalid_json` (com e sem MD, somente leitura) e `previous_report.valid = false` |
| Lacuna 1 | Interrupção na fase `completed` (API e CLI: "verifique o par", sem prometer preservação) |
| Lacuna 3 | Sanitização de `~/`, `completeness.notes`, `conformance.items.*.reason` e `unavailable`; erro da CLI com código 1 contendo caminho absoluto em `OSError` |
| Lacuna 4 | `verify_report_pair` com `report.md` como link e como FIFO (sem bloqueio) e `report.json` acima do limite; FIFO ou diretório como alvo existente com `--replace` (JSON e MD) |
| Ajuste redacional | Falha na segunda substituição sem JSON anterior (não promete preservação; `verify` → `missing_json`) e com JSON anterior (preservação afirmada e verdadeira) |

## 5. Evidências RED → GREEN → REFACTOR (observado pelo agente)

**Antes de qualquer alteração.**

- `HEAD` = `49110fac82279043c294b74bd729c46617c1c5a7`.
- Suíte: `682 passed in 3.69s`.
- Foram salvos o instantâneo SHA-256 de 43 arquivos (incluindo a auditoria e os documentos do I4b) e os 682 IDs de teste coletados.

**RED.** Testes escritos antes das correções.

1. Primeira execução: `26 failed, 19 passed`. Uma das falhas vinha de erro da própria fixture: o caso "inconsistente" usava `written_samples=7` no manifesto, e a validação do manifesto o recusava.
2. A fixture foi trocada por divergência de `session_id` no cabeçalho, e a evidência foi registrada depois dessa troca: **`26 failed, 19 passed`**. Os 682 anteriores, com `--ignore`, seguiram em `682 passed`.
3. As falhas ocorreram pelos motivos esperados:
   - `schema_version` 1 ou `None` incorretos;
   - `origin` com `resources.jsonl`;
   - `present_valid` com booleanos;
   - inconsistências ausentes;
   - `{'OSError em <caminho>': 1}` em vez de 3;
   - `{'<caminho>': 2}` em vez de 3;
   - `privatename` no relatório;
   - `SessionStorage.read` chamado antes da leitura limitada;
   - "linha 6 excede o limite";
   - `AttributeError` em `options`;
   - `mismatch`/`missing_markdown` em vez de `invalid_json`;
   - mensagem afirmando preservação inexistente.
4. Os 19 casos que já passavam no RED cobrem comportamentos que estavam corretos e foram fixados como regressão, sem constituir evidência RED: a origem mantida em `present_valid`/`incomplete` (2), nome conhecido mantido (1), manifesto no limite (1), link/FIFO de manifesto (1), validação de `report_session` (2), caminho relativo (1), lacunas 1, 3 e 4 (1 + 2 + 7) e falha na segunda substituição com JSON anterior (1).
5. I4B-02, por `grep`: as quatro frases contraditórias estavam presentes, e a vírgula do README faltava (1 ocorrência).

**GREEN.**

- Suíte completa: **`727 passed in 4.41s`** (682 + 45). `tests/test_report_hardening.py` → `45 passed`.
- Nenhum dos 682 IDs anteriores desapareceu (`comm` entre as coletas → 0).
- I4B-02: `grep` das mesmas frases sem ocorrências (código 1); vírgula presente.

**REFACTOR.**

- `_bounded_manifest` deixou de devolver bytes não usados, e `_counts` passou a ter tipo `Iterable`.
- Imports não usados: nenhum, verificado por script AST. Não há linter nem mypy no ambiente.
- Fuzz fora da suíte, com script no scratchpad e fixtures sintéticas: 5.000 mutações aleatórias do corpo de um relatório válido, com digest recalculado. `_valid_document` nunca levantou exceção, e 1.482 mutações foram classificadas como inválidas.
- Suíte completa três vezes: `727 passed` em todas (4,20–4,33 s). Os 682 anteriores, com `--ignore=tests/test_report_hardening.py`, seguiram em `682 passed`.

## 6. Resultado da suíte completa

Comando:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider
```

Resultado: **`727 passed`**. As verificações finais estão na seção 11.

## 7. Arquivos modificados no I4b.1

- **Criados:**
  - `tests/test_report_hardening.py`;
  - `docs/I4B_REVIEW_FIXES.md`.
- **Modificados:**
  - `src/neuropilot_local/report.py`;
  - `README.md`, `ROADMAP.md`, `AGENTS.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md` e `docs/DEVELOPMENT_LOG.md`: I4B-02 e estado do I4b.1;
  - `docs/I4B_PLAN.md`: seção de atualização do I4b.1 acrescentada, histórico preservado.
- **Preservados sem alteração:**
  - `docs/I4B_AUDIT.md`, `docs/I4B_AUTHORIZATION.md`, `docs/I4B_PLAN_draft.md` e `docs/I4B_IMPLEMENTATION_REPORT.md` (este último é o registro histórico da entrega do I4b);
  - `tests/test_report.py`, `cli.py` e `__init__.py` (0.5.0).

## 8. Preservação da baseline

- O instantâneo SHA-256 de 43 arquivos foi feito antes das correções:
  - módulos `src/neuropilot_local/*.py`;
  - `tests/*.py`;
  - `scripts/*.py`;
  - `requirements.txt`, `.gitignore`, `pytest.ini` e o exemplo de configuração;
  - relatórios I1–I4a;
  - documentos do I4b;
  - `tests/output/test_nvenc.mp4`.
- Na reconferência, apenas `report.py` (alteração autorizada) e `docs/I4B_PLAN.md` (atualização documental) divergem.
- Módulos protegidos intactos. `src/controller/` e `src/dataset/` intocados.
- Os 682 casos anteriores foram coletados e aprovados.

## 9. Limitações remanescentes

- **I4B-06 residual.** `SessionStorage.read` (protegido) continua sem limite próprio. A leitura limitada prévia reduz a exposição, mas um arquivo trocado entre essa leitura e `SessionStorage.read` ainda seria lido inteiro antes da comparação de bytes sob o lock, que aborta a geração. Remover esse resíduo exige mudar `storage.py`/`json_io.py`, o que depende de aprovação humana.
- **Dependência de método privado.** O confinamento prévio do manifesto usa o método privado `SessionStorage._session_dir` (reutilização sem modificação). Uma mudança futura nele precisa considerar o `report.py`.
- **Dívidas não tratadas (fora dos sete achados):**
  - várias amostras `final` no mesmo JSONL não são recusadas (só a última é exibida);
  - não há subcomando da CLI para `verify_report_pair`;
  - não há `fsync` do diretório pai.
- **Limitações mantidas do I4b:**
  - sem transação conjunta do par;
  - sanitização heurística, mitigada por allowlist;
  - `quality.json` e as amostras periódicas ficam em memória durante o processamento;
  - validação exclusivamente sintética;
  - `experimental_evaluation = not_evaluated`.

## 10. Desvios em relação à autorização

- A mensagem da falha na segunda substituição foi ajustada. Esse ajuste não é um dos sete achados, mas a auditoria o aponta (D4/A02 e 10.2), e a mudança mantém a garantia honesta exigida por A01/A02. Fica registrado para a auditoria final.
- O limite por linha do JSONL (registrado pela auditoria na linha A04, junto do I4B-06) foi corrigido dentro do I4B-06.
- Nenhuma mudança de contrato de módulo protegido e nenhuma ampliação funcional.
- Não foram acessados:
  - dados reais;
  - `data/sessions/`;
  - `configs/local/`;
  - credenciais.
- Não houve:
  - execução de FFmpeg/FFprobe;
  - captura;
  - consulta a GPU ou sensores;
  - instalação;
  - commit, fetch, pull ou push;
  - início de I5 ou I6.

## 11. Verificação final (observado pelo agente)

Executado após toda a documentação:

- **Suíte completa:** `727 passed in 4.24s`, 727 IDs coletados, 0 dos 682 anteriores ausentes.
- **`git diff --check` e `git diff --check 49110fa`:** código 0.
- **Arquivos novos e alterados:** sem espaços finais.
- **Links relativos dos `.md`:** resolvidos.
- **`HEAD`:** `49110fac82279043c294b74bd729c46617c1c5a7`, inalterado.
- **SHA-256 frente ao instantâneo pré-I4b.1 (43 arquivos):** divergem só `report.py` e `docs/I4B_PLAN.md`.
- **SHA-256 frente ao instantâneo pré-I4b (37 arquivos):** divergem só `cli.py` e `__init__.py`, ambos do I4b autorizado.
- **`src/controller/` e `src/dataset/`:** vazios.
- **`git status`:**
  - modificados: `AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/DEVELOPMENT_LOG.md`, `docs/REQUIREMENTS.md`, `src/neuropilot_local/__init__.py` e `src/neuropilot_local/cli.py`;
  - não rastreados: `docs/I4B_AUDIT.md`, `docs/I4B_AUTHORIZATION.md`, `docs/I4B_IMPLEMENTATION_REPORT.md`, `docs/I4B_PLAN.md`, `docs/I4B_PLAN_draft.md`, `docs/I4B_REVIEW_FIXES.md`, `src/neuropilot_local/report.py`, `tests/test_report.py` e `tests/test_report_hardening.py`.
