# I4b — Report Builder: plano aprovado e consolidado

Este documento consolida o planejamento técnico do I4b ([rascunho original](I4B_PLAN_draft.md), preservado sem alterações) com a [autorização formal](I4B_AUTHORIZATION.md) do usuário (decisões D1–D8 e ajustes obrigatórios A01–A06). **Em caso de conflito, a autorização prevalece sobre o rascunho**; os desvios estão listados na seção 9.

- **Baseline:** commit `49110fac82279043c294b74bd729c46617c1c5a7` (`main`), versão 0.4.0, 554 testes aprovados com `-W error`, I4a/I4a.1 `APPROVED` e já versionado e enviado em `49110fa`.
- **Versão resultante:** 0.5.0.
- **Estado:** implementado em escopo sintético; aguardando auditoria independente e aprovação humana. Sem commit.

## 1. Objetivo e fronteiras

O Report Builder consolida offline, de forma genérica e somente leitura, as evidências técnicas já registradas de uma sessão:

- `manifest.json` (v1, v2 ou v3);
- `quality.json` (schema 1, gerado pelo I4a);
- `resources.jsonl` (schema 1, gerado pelo I3).

Ele grava `report.json` (fonte canônica) e `report.md` (derivado exclusivamente do JSON) na pasta da sessão.

O Report Builder não faz:

- reexecutar FFmpeg/FFprobe, o Quality Analyzer ou coletores;
- ler `recording.mkv` ou `ffmpeg.log`;
- consultar tela, GPU, sensores ou rede;
- julgar critérios experimentais CA-* (`experimental_evaluation` permanece `not_evaluated`);
- produzir métricas de pilotagem, navegação, drones ou dados de treinamento.

## 2. Arquitetura (`src/neuropilot_local/report.py`)

O módulo tem três camadas:

1. **Leitores validados.**
   - O manifesto é lido por `SessionStorage.read`.
   - Os demais artefatos são abertos com `O_RDONLY|O_NOFOLLOW|O_CLOEXEC|O_NONBLOCK`, seguidos de `S_ISREG` sobre o descritor. `O_NONBLOCK` impede que uma FIFO bloqueie a abertura.
   - A leitura é limitada durante a própria leitura (`_read_capped`, `_JsonlReader` em fluxo), não só pelo `stat` inicial.
   - O JSON é estrito: sem chaves duplicadas e sem `NaN`/`Infinity`.
2. **Núcleo determinístico.**
   - `_Builder` monta o corpo `report` por allowlist explícita.
   - `report_digest` é o `analysis_digest` canônico (`sha256:`) do corpo.
   - `render_markdown` é uma função pura sobre o documento: ignora `execution` e insere o marcador `<!-- neuropilot-report-meta: schema=1 session=<id> digest=sha256:… -->`.
3. **Envoltório e persistência.**
   - `report_session` usa o lock do gravador (`recording_lock`) e relê o manifesto sob o lock.
   - Os bytes lidos do manifesto são comparados com o manifesto validado.
   - A substituição segue a ordem do D4/A02 (seção 5).
   - `verify_report_pair` verifica o par somente em leitura.

Reutilização (D7), sem alterar contratos:

- `quality.describe`, `quality.analysis_digest`, `QUALITY_FILE`, `QUALITY_SCHEMA` e `REPORT_KIND`;
- `json_io._object` e `json_io._constant`;
- `paths.path_argument` e `paths.reject_symlinks`;
- `storage.SessionStorage`;
- `resources.RESOURCES_FILE` e `resources.RESOURCES_SCHEMA`;
- `session.recording_lock`.

Nenhum módulo protegido foi modificado.

## 3. Contratos de entrada

### 3.1 Manifesto (D1)

| Versão | Estados aceitos | Consolidado |
| --- | --- | --- |
| v1 | `created` | Dados administrativos, configuração (allowlist) e limites; gravação, qualidade e recursos como ausentes (`missing_information`) |
| v2 | `completed`, `failed`, `interrupted` | Acrescenta o resumo de `recording` e `quality.json`; recursos ausentes (v2 sem monitoramento) |
| v3 | `completed`, `failed`, `interrupted` | Acrescenta monitoramento, guarda, orçamento e `resources.jsonl` |

São recusados:

- os estados `created` (v2/v3), `recording` e `stopping`;
- manifesto ausente, inválido ou de versão desconhecida.

### 3.2 `quality.json` (D2)

Os estados em `artifacts.quality.status` são:

- `present_valid`: schema e kind corretos, `analysis_digest` recalculado igual ao armazenado e `context` coerente com o manifesto;
- `absent`;
- `invalid`;
- `unknown_schema`;
- `digest_mismatch`;
- `inconsistent`.

Regras de consolidação:

- Os vereditos `passed`/`failed`/`inconclusive` são reproduzidos literalmente, nunca promovidos.
- Fora de `present_valid`, `checks` e `summary` ficam `null` e o motivo vai para `missing_information`. Divergências também vão para `inconsistencies`.
- `execution` do `quality.json` nunca é copiado.
- Das mensagens das ferramentas, só a contagem é copiada (A03).

### 3.3 `resources.jsonl` (D2/D6)

Os estados possíveis são:

- `present_valid`;
- `incomplete` (sem `summary`, coerente com o status do monitor);
- `absent`;
- `missing_referenced`;
- `invalid` (com número da linha);
- `unknown_schema`;
- `inconsistent`.

A validação estrutural cobre:

- o cabeçalho;
- o `schema_version` de cada linha;
- `kind`;
- `seq` contínuo;
- `trigger`;
- `metrics`, `unavailable` e `errors`;
- a amostra final;
- os registros após o `summary`.

Verificações cruzadas (códigos registrados em `inconsistencies`):

- `resources_session_mismatch`;
- `resources_interval_mismatch`;
- `resources_tick_count_mismatch`;
- `resources_valid_count_mismatch`;
- `resources_summary_missing`;
- `resources_summary_mismatch`;
- `resources_final_count_mismatch`;
- `resources_records_after_summary`;
- `resources_missing_referenced`;
- `resources_unreferenced`.

Um arquivo presente na pasta sem referência no manifesto não é lido. Dados inválidos ou inconsistentes não geram estatísticas.

### 3.4 Limites (A04)

`ReportOptions` é imutável; cada campo é um inteiro ≥ 1, validado na criação.

| Limite | Padrão |
| --- | --- |
| `max_quality_bytes` | 64 MiB |
| `max_resources_bytes` | 128 MiB |
| `max_resources_lines` | 200.000 |
| `max_line_bytes` | 1 MiB (inclui o terminador) |
| `max_previous_report_bytes` | 64 MiB |

O manifesto relido para o hash usa um limite fixo de 64 MiB.

Ao exceder um limite, a geração é abortada e os relatórios anteriores são preservados. Os limites de arquivo não são limites de memória do processo.

## 4. Contrato de saída

`report.json` contém:

- `schema_version` = 1;
- `kind` = `neuropilot.session_report`;
- `report`, o corpo determinístico, com:
  - `report_id`;
  - `session`;
  - `provenance`, com SHA-256 apenas como identificação;
  - `artifacts`;
  - `quality`;
  - `resources`;
  - `storage`;
  - `missing_information`;
  - `inconsistencies`;
  - `warnings_and_limitations`;
  - `experimental_evaluation`;
- `report_digest`;
- `execution`, variável e fora do digest, com:
  - versão do gerador;
  - Python;
  - horários;
  - limites;
  - `outputs.markdown_sha256`;
  - `previous_report`.

`report.md` tem oito seções derivadas do JSON:

1. proveniência;
2. sessão;
3. integridade;
4. recursos;
5. armazenamento;
6. ausências;
7. inconsistências;
8. advertências.

Os textos são escapados para tabelas (`|` e quebras de linha).

**Estatísticas (D6):**

- Calculadas somente sobre amostras periódicas (`trigger` `tick`). A amostra final é apresentada separadamente.
- Métricas globais da máquina (`host_global`), da árvore NeuroPilot (`neuropilot_tree`) e do crescimento do vídeo (`video_growth`) são mantidas separadas.
- Percentis por interpolação linear entre postos (posição (n − 1)·q) e desvio padrão populacional, em aritmética exata `Fraction` arredondada a 6 casas. É a convenção do `quality.describe`, documentada em `warnings_and_limitations`.
- Para cada métrica são registrados unidade, válidas, ausentes, motivos de indisponibilidade, disponibilidade e cobertura efetiva.
- Valores ausentes permanecem `null`, nunca zero.
- Métricas não reconhecidas são apenas contadas; seus nomes não são copiados.

**Privacidade (D5/A03):**

- A configuração é copiada por allowlist, sem `sessions_root`.
- Todo texto passa por `sanitize_text`, que remove:
  - as raízes privadas;
  - caminhos absolutos e `~/`;
  - `Bearer`;
  - credenciais `chave=valor`;
  - userinfo de URLs;
  - chaves `AKIA…`.
- O texto é truncado em 240 caracteres.
- As mensagens de erro da CLI `report` também são sanitizadas.

## 5. Persistência e interrupções (D3/D4/A01/A02)

Sequência de gravação:

1. Ler e validar tudo e montar os dois conteúdos.
2. Criar os temporários `.report-md-*.tmp` e `.report-json-*.tmp` na pasta da sessão, com `fsync` de ambos.
3. Substituir `report.md`.
4. Substituir `report.json` (fonte canônica).

Sem `--replace`, um relatório existente causa recusa. Antes da primeira substituição, qualquer falha preserva integralmente os relatórios anteriores (D3). Isso inclui:

- leitura;
- validação;
- segurança;
- limites;
- serialização;
- `fsync`;
- preparação dos temporários.

Se a segunda substituição falhar:

- o `report.json` anterior é preservado;
- o erro avisa explicitamente que `report.md` pode estar dessincronizado;
- não há reparo automático.

Não existe transação atômica conjunta. Se a limpeza secundária falhar, a exceção original é preservada e recebe uma nota sem caminho do host.

Interrupções (A01) levantam `ReportInterrupted(phase)`, subclasse de `KeyboardInterrupt`; a CLI sai com código 130.

| Fase | Mensagem |
| --- | --- |
| `before_persistence` | Relatórios anteriores permanecem preservados |
| `replacing_markdown` / `replacing_json` | O estado final não pode ser determinado; `report.md` pode estar dessincronizado |
| `markdown_replaced` | `report.json` anterior preservado, `report.md` possivelmente dessincronizado |
| `completed` | Verificar o par antes do uso |
| desconhecida | O estado não pode ser determinado |

`verify_report_pair(session_dir)` (A05) é somente leitura e não faz reparo. Seus estados (`PAIR_STATES`) são:

- `absent`;
- `missing_json`;
- `missing_markdown`;
- `invalid_json`;
- `invalid_markdown`;
- `mismatch` (marcador, SHA-256 registrado ou Markdown rederivado divergentes);
- `consistent`.

## 6. CLI

```bash
PYTHONPATH=src neuropilot/bin/python -m neuropilot_local report --root <raiz> <session_id> [--replace]
```

A saída padrão é JSON compacto com:

- `session_id`;
- `report_files`;
- `report_digest`;
- o estado de cada artefato;
- `inconsistencies_count`;
- `experimental_evaluation`.

Quando algum artefato não é `present_valid` ou há inconsistências, um aviso vai para stderr.

Códigos de saída (A06):

| Código | Significado |
| --- | --- |
| 0 | O relatório foi gerado. Não aprova integridade das fontes, disponibilidade, critérios experimentais nem desempenho |
| 1 | Erro ou recusa |
| 2 | Sintaxe |
| 130 | Interrupção |

## 7. Rastreabilidade D1–D8 e A01–A06

| ID | Implementação | Testes (`tests/test_report.py`) |
| --- | --- | --- |
| D1 | `_check_state`, `_Builder.session` (v1/v2/v3) | Aceitação v1/v2/v3, estados finais, recusa de estados ativos, manifestos inválidos e ausentes |
| D2 | Estados por artefato, `missing_information`, `inconsistencies`, sem promoção | Casos de `quality` e `resources` (ausente, inválido, schema, digest, contexto, contagens) e código 0 com qualidade `failed` |
| D3 | Validação completa antes de `_persist` | Fonte inalterada; relatório existente sem `--replace`; anterior inválido; falha de `fsync` 1 e 2 |
| D4 | `_persist` (md → json, temporários sincronizados) | Falha na primeira e na segunda substituição; `verify` → `mismatch` |
| D5 | Allowlist em `_Builder.session` e `pick` | Ausência de `sessions_root` e de caminhos absolutos |
| D6 | `_resource_details`, `describe`, grupos separados, amostra final à parte | Estatísticas exatas, `null` com motivos, denominadores zero |
| D7 | Versão 0.5.0; reutilização sem alterar contratos | SHA-256 dos módulos protegidos inalterado |
| D8 | Somente fixtures em `tmp_path`; barreiras autouse | Barreira contra ferramentas reais, sensores, `psutil` e `mss` |
| A01 | `ReportInterrupted`, `_checkpoint`, mensagens por fase | Interrupção em cada fase e mensagens da CLI |
| A02 | Ordem md → json, nota de limpeza, aviso de dessincronização | Falha na segunda substituição; falha na limpeza preserva a exceção original |
| A03 | `sanitize_text` em textos, inconsistências, erros da CLI e notas | Segredos fictícios em campos diversos; caminhos ausentes |
| A04 | `ReportOptions`, `_read_capped`, `_JsonlReader`, `O_NONBLOCK`/`S_ISREG` | Fronteiras exatas dos quatro limites; anterior acima do limite; links; FIFO; diretório |
| A05 | `verify_report_pair`, `PAIR_STATES` | 11 casos verificados como somente leitura |
| A06 | `FIXED_WARNINGS`, aviso em stderr, `not_evaluated` | Saída compacta, avisos e ajuda da CLI |

## 8. Verificação

Comando da suíte:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider
```

Também foram executados `git diff --check` e `git diff --check 49110fa`.

As evidências de RED/GREEN/REFACTOR estão no [relatório de implementação](I4B_IMPLEMENTATION_REPORT.md).

## 9. Desvios em relação ao rascunho (a autorização prevalece)

1. `verify_report_pair` usa sete estados documentados (A05), em vez dos cinco do rascunho (que tinha `markdown_mismatch`).
2. A mensagem de interrupção depende da fase (A01). A mensagem única do rascunho prometia ausência de relatório parcial.
3. Não há limpeza automática de `report.md` após falha na substituição de `report.json` (D4: sem reparo automático).
4. Dados de `quality`/`resources` inválidos ou inconsistentes não produzem `checks` nem estatísticas (D2: nunca promover).
5. Foi acrescentado o limite fixo de 64 MiB para a releitura do manifesto (não configurável, pois a leitura validada é feita por `SessionStorage`).
6. Os nomes de métricas não reconhecidas não são copiados, apenas contados (A03).

## 10. Atualização I4b.1 (após a auditoria independente)

A [auditoria](I4B_AUDIT.md) emitiu `APPROVED WITH MINOR CHANGES` (achados `I4B-01` a `I4B-07`). As correções autorizadas estão em [I4B_REVIEW_FIXES.md](I4B_REVIEW_FIXES.md). Ajustes de contrato em relação às seções anteriores, que ficam preservadas como histórico:

- **Seção 3.3.** `provenance.resources.schema_version` é o inteiro efetivamente lido no cabeçalho (`null` se não houver). `resources.origin.jsonl_file`/`jsonl_schema_version` são `null` fora de `present_valid`/`incomplete`.
- **Seções 3.2 e 3.3.** `schema_version` exige inteiro (booleano é recusado). Comparações cruzadas são sensíveis a tipo.
- **Seção 3.4.**
  - `manifest.json` é lido com limite de 64 MiB antes da leitura validada (`SessionStorage.read`, sem limite próprio; resíduo documentado).
  - A última linha do JSONL sem terminador pode ter exatamente `max_line_bytes`.
- **Seção 4.**
  - Contagens de motivos e de erros são somadas após a sanitização.
  - Nomes de métricas desconhecidas não aparecem nem em `inconsistencies`.
- **Seção 5.**
  - `verify_report_pair` recusa `options` inválidas, aceita caminho relativo normalizado e classifica como `invalid_json` um corpo não rederivável. O mesmo critério vale para `previous_report.valid`.
  - A mensagem de falha na substituição de `report.json` só afirma preservação quando havia JSON anterior.
