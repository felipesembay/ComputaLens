# I4b — Relatório de implementação (Report Builder)

Destinatários: o auditor independente e o operador humano.

- **Autor:** agente implementador (Claude Code).
- **Data:** 2026-12-10.
- **Estado:** implementado em escopo sintético, **sem commit**. Aguarda auditoria independente e aprovação humana.
- **Referências:** [autorização](I4B_AUTHORIZATION.md), [plano consolidado](I4B_PLAN.md) e [rascunho original](I4B_PLAN_draft.md), preservado.

Categorias de evidência:

- **observado pelo agente:** comandos executados nesta sessão;
- **fornecido pelo usuário:** autorização e baseline declarada.

Não há evidência operacional nova.

## 1. Resumo da implementação

O novo módulo `src/neuropilot_local/report.py` e o comando `report` consolidam offline, somente em leitura, os artefatos de uma sessão:

- `manifest.json`;
- `quality.json`;
- `resources.jsonl`.

O resultado vai para `report.json` (fonte canônica, schema 1, `report_digest`) e `report.md` (derivado puro do JSON, com marcador de digest).

O Report Builder não faz:

- reexecutar ferramentas ou coletores;
- ler o vídeo;
- alterar fontes;
- julgar critérios CA-*.

`experimental_evaluation` é sempre `not_evaluated`.

Pontos principais:

- **Estados por artefato.** Cada artefato recebe um estado, e os problemas vão para `missing_information`, `inconsistencies` (códigos estáveis) e `warnings_and_limitations` (advertências fixas). Dados inválidos ou inconsistentes não são promovidos.
- **Estatísticas descritivas.** São calculadas somente sobre amostras periódicas, com:
  - grupos separados: máquina, árvore NeuroPilot e crescimento do vídeo;
  - amostra final à parte;
  - ausências como `null` com motivo.
- **Limites (A04).** Aplicados durante a leitura, com recusa de links simbólicos, FIFOs e arquivos não regulares.
- **Privacidade (A03).** Allowlist, sanitização de textos e erros da CLI sanitizados.
- **Persistência (D4/A02).**
  - Temporários com `fsync`, substituição de `report.md` e depois de `report.json`.
  - Se a substituição de `report.json` falhar, o JSON anterior é preservado e o erro avisa explicitamente sobre possível dessincronização de `report.md`.
  - Não há reparo automático nem transação conjunta.
- **Interrupções (A01).** São classificadas por fase, com mensagens que só afirmam o que é garantido. O código de saída é 130.
- **Verificação do par (A05).** `verify_report_pair()` é somente leitura e usa sete estados.
- **Versão:** 0.5.0.

## 2. Arquivos criados e modificados

| Arquivo | Situação |
| --- | --- |
| `src/neuropilot_local/report.py` | criado |
| `tests/test_report.py` | criado (128 casos) |
| `docs/I4B_AUTHORIZATION.md` | criado (texto integral fornecido pelo usuário) |
| `docs/I4B_PLAN.md` | criado (plano aprovado consolidado) |
| `docs/I4B_IMPLEMENTATION_REPORT.md` | criado (este relatório) |
| `src/neuropilot_local/cli.py` | modificado: comando `report`; demais comandos inalterados |
| `src/neuropilot_local/__init__.py` | modificado: `0.4.0` → `0.5.0` |
| `README.md`, `ROADMAP.md`, `AGENTS.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`, `docs/DEVELOPMENT_LOG.md` | atualizados: I4b, versão 0.5.0, I4a versionado em `49110fa`, baseline do I4b |
| `docs/I4B_PLAN_draft.md` | preservado sem alteração (SHA-256 conferido) |

## 3. Matriz D1–D8

| ID | Decisão | Atendimento |
| --- | --- | --- |
| D1 | Aceitar v1 `created`; aceitar v2/v3 `completed`/`failed`/`interrupted`; recusar estados ativos e manifestos inválidos | `_check_state`; v1 só consolida dados administrativos e registra gravação, qualidade e recursos como ausentes. Testado |
| D2 | Gerar o relatório com artefatos opcionais problemáticos sem promovê-los; abortar em segurança, limite ou E/S | Estados por artefato, `checks`/estatísticas `null` fora de `present_valid` e motivos registrados. Erros de segurança, limite e E/S abortam com os anteriores preservados |
| D3 | Preservar integralmente antes da primeira substituição | Leitura, validação, serialização, `fsync` e temporários ocorrem antes de `_replace_file`. Testes de falha de `fsync` 1 e 2 e de limites |
| D4 | Temporários sincronizados; md → json; JSON canônico; aviso de dessincronização; `verify` somente leitura; sem reparo | `_persist`; teste de falha na segunda substituição com `verify` → `mismatch` |
| D5 | Sem `sessions_root`; allowlist; sem cópias indiscriminadas | `_Builder.session` e `pick` com chaves fixas. Testado |
| D6 | Estatísticas só sobre periódicas; global e processo separados; final à parte; convenção documentada; ausente ≠ 0 | `_resource_details` + `quality.describe`; convenção em `warnings_and_limitations` |
| D7 | Versão 0.5.0; reutilizar sem alterar módulos protegidos | Reutilização de `quality`, `json_io`, `paths`, `storage`, `resources` e `session`. SHA-256 dos protegidos inalterado |
| D8 | Somente fixtures sintéticas em `tmp_path`; sem I5/I6 | Barreiras autouse; nenhum dado real |

## 4. Matriz A01–A06

| ID | Exigência | Atendimento e testes |
| --- | --- | --- |
| A01 | Interrupção antes e durante a persistência; sem garantias falsas; código 130 | `ReportInterrupted(phase)`, `_checkpoint`, mensagens por fase em `cli.REPORT_INTERRUPT_MESSAGES`. Testes em `before_persistence`, `replacing_markdown`, `markdown_replaced` e `replacing_json`, além de `KeyboardInterrupt` sem fase |
| A02 | JSON canônico; preparar e sincronizar ambos; md → json; preservar o JSON anterior; avisar dessincronização; preservar a exceção original na limpeza | `_persist`. Testes de falha na primeira e na segunda substituição e de falha na limpeza com nota sem caminho do host |
| A03 | Privacidade além de `sessions_root` | `sanitize_text` (raízes, caminhos absolutos, `~/`, Bearer, userinfo, `chave=valor`, AKIA, truncamento); só contagem de mensagens das ferramentas; nomes de métricas desconhecidas não copiados. Testes com segredos fictícios em campos diversos |
| A04 | Limites configuráveis validados, aplicados na leitura, sem bloqueio em FIFO, recusa de links e não regulares; fronteiras testadas | `ReportOptions`, `_read_capped`, `_JsonlReader` e `_open_regular` (`O_NONBLOCK` + `S_ISREG`). Fronteiras exatas dos quatro limites e do relatório anterior |
| A05 | `verify_report_pair` cobrindo todos os estados, somente leitura | `PAIR_STATES` com sete estados. 11 casos verificam que nenhum arquivo nem link foi alterado |
| A06 | Código 0 = só geração; preservar `failed`/`inconclusive`, ausências e inconsistências; `not_evaluated` | Advertência fixa, aviso em stderr, ajuda da CLI. Teste com qualidade `failed` e código 0 |

## 5. Evidências RED → GREEN → REFACTOR (observado pelo agente)

**RED 1.** `tests/test_report.py` foi escrito antes de qualquer implementação:

- coleta: `ImportError: cannot import name 'report' from 'neuropilot_local'`;
- com `--ignore=tests/test_report.py`: `554 passed`.

**RED 2.** Esqueleto com nomes públicos levantando `NotImplementedError`: **`127 failed, 555 passed`**.

- `555` = 554 anteriores + `test_cli_syntax_error_is_exit_2`.
- Esse teste passava pelo motivo errado: o subcomando ainda não existia e o argparse já devolvia 2.

**GREEN.**

1. Primeira execução: `1 failed, 127 passed`. Falhou o teste `md_marker`: o digest adulterado (65 dígitos) não casava com o regex `{64}` e o par era classificado `invalid_markdown`, não `mismatch`.
2. Correção: regex `[0-9a-f]+`.
3. Resultado: **`682 passed`**; `--ignore=tests/test_report.py` → `554 passed`.

**REFACTOR.**

1. O estado do parser de `resources.jsonl` deixou de ser atributo de classe compartilhado (`_ResourcesParser.last`) e passou a atributo de instância (`parser.parsed`).
2. `_no_previous()` remove a duplicação.
3. A nota de falha de limpeza usa tipo + `strerror`, sem `repr`. O teste foi reforçado para recusar caminho do host nas notas. Ele passa antes e depois, porque o `repr` original não incluía o nome do arquivo; por isso não é evidência RED.
4. Imports não usados: nenhum, verificado por script AST. Não há linter nem mypy no ambiente.
5. Execuções após o REFACTOR:
   - suíte completa três vezes: `682 passed` em cada (3,9–4,1 s);
   - `tests/test_report.py`: `128 passed`.

## 6. Resultado da suíte

Comando:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider
```

Resultado: **`682 passed`** (observado pelo agente). `git diff --check` e `git diff --check 49110fa` retornaram código 0. O resultado final está na seção 12.

## 7. Testes novos

São **128 casos** em `tests/test_report.py`. Áreas cobertas:

- D1;
- `quality.json`: ausente, inválido, schema, digest, contexto e vereditos literais;
- `resources.jsonl`: estatísticas exatas, `null` com motivo, denominadores zero, incompleto, inconsistências e nove casos estruturais com número de linha;
- determinismo;
- privacidade com segredos fictícios;
- Markdown: pureza, escape e recusa de documentos estranhos;
- persistência e falhas injetadas;
- interrupções por fase;
- `verify_report_pair` (11 casos);
- links simbólicos, FIFO, diretório e lock ocupado;
- limites e fronteiras;
- CLI: saída, avisos, códigos de saída e ajuda.

Nenhum dos 554 testes anteriores foi alterado.

## 8. Preservação da baseline

O instantâneo SHA-256 de 37 arquivos foi feito antes da implementação. Os arquivos foram reconferidos:

- `src/neuropilot_local/*.py` existentes;
- `tests/*.py` anteriores;
- `scripts/*.py`;
- `requirements.txt`, `.gitignore`, `pytest.ini` e `configs/i1.example.json`;
- relatórios I1–I4a;
- `docs/I4B_PLAN_draft.md`;
- `tests/output/test_nvenc.mp4`.

Só divergem `cli.py` e `__init__.py`, alterações autorizadas. `src/controller/` e `src/dataset/` não foram tocados.

## 9. Limitações e dívida técnica

- A validação é exclusivamente sintética. O relatório nunca foi gerado sobre sessões reais.
- Não há transação conjunta do par. A dessincronização de `report.md` é possível e sinalizada, mas não reparada.
- `verify_report_pair` existe apenas como API, sem subcomando da CLI. O plano não exigia o subcomando.
- `quality.json` válido (até 64 MiB) é carregado inteiro na memória após a leitura limitada. Os limites de arquivo não são limites de memória.
- A sanitização é heurística: reduz, mas não garante a remoção de todo dado sensível em textos livres. Os campos copiados são restritos por allowlist.
- A releitura do manifesto para o hash usa o limite fixo de 64 MiB, não configurável. A leitura validada segue `SessionStorage`.
- Critérios CA-* não são julgados (fora do escopo autorizado).

## 10. Desvios em relação ao plano (a autorização prevalece)

1. `verify_report_pair` usa sete estados (A05), em vez dos cinco do rascunho.
2. A mensagem de `KeyboardInterrupt` depende da fase (A01), em vez da mensagem única do rascunho.
3. Não há limpeza automática de `report.md` após falha na segunda substituição (D4).
4. Dados inválidos ou inconsistentes não produzem `checks` nem estatísticas (D2).
5. Foi acrescentado o limite fixo do manifesto relido (64 MiB).
6. Os nomes de métricas desconhecidas são contados, não copiados (A03).

## 11. Dados utilizados

Somente fixtures sintéticas em diretórios temporários.

Não foram acessados:

- `data/sessions/`;
- `configs/local/`;
- gravações privadas;
- credenciais;
- `.aws/`;
- dados de drones ou simuladores.

Também não houve:

- execução de FFmpeg/FFprobe;
- captura;
- consulta a GPU ou sensores;
- instalação;
- alteração do sistema;
- commit, fetch, pull ou push;
- início de I5 ou I6.

## 12. Verificação final (observado pelo agente)

Executado após toda a documentação:

- **Suíte completa:** `682 passed in 3.84s`.
- **`git diff --check`:** código 0.
- **`git diff --check 49110fa`:** código 0.
- **Espaços finais nos arquivos novos:** nenhum.
- **Links relativos dos `.md`:** todos resolvidos.
- **`HEAD`:** `49110fac82279043c294b74bd729c46617c1c5a7`, inalterado.
- **Conferência SHA-256 (37 arquivos):** só `cli.py` e `__init__.py` divergem.
- **`src/controller/` e `src/dataset/`:** vazios.
- **`git status`:**
  - modificados: `AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/DEVELOPMENT_LOG.md`, `docs/REQUIREMENTS.md`, `src/neuropilot_local/__init__.py` e `src/neuropilot_local/cli.py`;
  - não rastreados: `docs/I4B_AUTHORIZATION.md`, `docs/I4B_IMPLEMENTATION_REPORT.md`, `docs/I4B_PLAN.md`, `docs/I4B_PLAN_draft.md`, `src/neuropilot_local/report.py` e `tests/test_report.py`.
