# NeuroPilot — Correções da auditoria do I4a (I4a.1: hardening do Quality Analyzer)

- **Parecer da auditoria independente (fornecido pelo usuário):** `APPROVED WITH MINOR CHANGES` — 0 CRITICAL, 0 HIGH, 3 MEDIUM, 5 LOW.
- **Data:** 2026-12-10.
- **Base:** commit `ee4ad5f` com o I4a não versionado (versão 0.4.0, 439 testes: 372 anteriores + 67 do I4a).
- **Escopo autorizado:** exclusivamente o módulo genérico de verificação de integridade técnica de arquivos de vídeo (`src/neuropilot_local/quality.py`), seus testes, o comando `analyze`, o script de validação sintética e a documentação pertinente. Gravador e monitoramento não foram modificados. I4b, I5 e I6 continuam não autorizados.
- **Proveniência:** o relatório detalhado da auditoria não estava disponível no repositório; o agente recebeu os títulos dos oito achados. As descrições abaixo foram derivadas desses títulos e de evidências reproduzidas pelo agente (testes e execuções com vídeos sintéticos gerados em CPU), não copiadas do relatório.

## Metodologia (observado pelo agente)

Ao contrário do I4a, todos os testes de regressão foram escritos e executados **antes** das correções.

| Etapa | Resultado |
| --- | --- |
| Baseline | 439 aprovados |
| RED (82 casos novos em `tests/test_quality_hardening.py`, sem nenhuma correção) | **78 reprovados, 4 aprovados**; os 439 anteriores intactos (`439 passed, 82 deselected`) |
| RED adicional (defeito encontrado durante a validação real, ver I4A-04) | 3 reprovados |
| GREEN | **524 aprovados** (439 + 85) |
| REFACTOR (validação do relatório anterior sem duplicação, linhas longas) | **524 aprovados** |

Os 4 casos aprovados no RED são guardas de não regressão de comportamentos já corretos (relatório anterior ilegível pode ser substituído; versão com saída numérica é recusada; raiz ocupada mantém mensagem de concorrência; hash independe do tamanho do bloco). Todas as falhas do RED foram causadas pelo defeito ou pelo recurso ausente — classificação incorreta, ausência de exceção esperada, `TypeError`/`SubprocessError`/`ValueError` não tratados ou `limited_run` inexistente —, nunca por erro do próprio teste.

## Achados, evidências e correções

### I4A-01 (classificação incorreta de metadados ausentes)

- **Evidência:** ferramenta de metadados que não executa (`OSError`) ou saída JSON não interpretável marcavam o contêiner como ilegível e a integridade como `failed`; `codec_name` ausente gerava conformidade de codec `failed`; resolução parcial (`height` ausente, texto ou booleano) gerava `[1920, null] ≠ [1920, 1080]` → `failed`; a seção `container` mudava de formato conforme o caminho.
- **Testes:** 10 casos `test_i4a_01_*` — RED: 10 reprovados.
- **Correção:** `readable=None` (inconclusivo) para ferramenta sem resposta ou saída não interpretável; `readable=False` só quando o FFprobe roda e recusa o arquivo (código positivo). Codec ausente e resolução incompleta/inválida → item `inconclusive`. Seção `container` com chaves fixas (`duration_source`, `start_seconds`, `video_stream_count` sempre presentes).
- **GREEN:** 10 aprovados.
- **Limitação residual:** um código de saída positivo do FFprobe continua sendo interpretado como recusa do arquivo; uma incompatibilidade de opções de uma versão futura apareceria como `failed`.

### I4A-02 (completude de arquivos genéricos)

- **Evidência real (vídeo sintético):** um MPEG-TS cortado pela metade tinha duração **estimada** pelo FFprobe a partir dos próprios dados (2,08 s) e recebia completude `passed`, enquanto o mesmo corte em MKV recebia `failed`. Apresentação que excedia a duração declarada recebia `passed` com nota.
- **Testes:** 5 casos `test_i4a_02_*` — RED: 5 reprovados.
- **Correção:** `duration_source` (`header` para Matroska/WebM e MP4/MOV; `estimated` nos demais formatos); completude só compara com duração de cabeçalho; duração estimada → `inconclusive`; excesso acima da tolerância → `inconclusive`; `start_seconds` do contêiner relatado como informação (o FFmpeg desloca os timestamps decodificados para zero, nota `timestamp_note`).
- **GREEN:** 5 aprovados; validação real: TS íntegro e TS truncado → completude `inconclusive` (o truncado continua com integridade `failed` pelas mensagens do decodificador).
- **Limitação residual:** a lista de formatos com duração no cabeçalho é explícita e conservadora (AVI e outros ficam `inconclusive`); um contêiner de cabeçalho que declare duração já truncada não é detectável por comparação de duração.

### I4A-03 (limites, timeouts e diagnósticos dos subprocessos)

- **Evidência real:** com `FFREPORT` no ambiente, FFmpeg e FFprobe criaram `ffreport-ffmpeg.log` e `ffreport-ffprobe.log` no diretório corrente; a saída era capturada inteira em memória (`capture_output`), sem limite de memória, saída ou core dump; em timeout, o stderr parcial e o tempo de cada fase eram descartados; a duração declarada não tinha teto no cálculo do timeout.
- **Testes:** 7 casos `test_i4a_03_*` — RED: 7 reprovados.
- **Correção:** executor padrão `limited_run`: sem shell e sem stdin, `close_fds`, ambiente sem `FFREPORT`/`AV_LOG_*`, saída em arquivos temporários anônimos, e no filho `RLIMIT_AS` (4 GiB), `RLIMIT_FSIZE` (512 MiB) e `RLIMIT_CORE` 0 (limitados ao hard limit existente); até 4 MiB de stderr lidos de volta, com marcação `truncated`; stderr parcial anexado ao timeout. Duração usada no timeout limitada a 86400 s. `execution.limits` e `execution.phases` (status, código, duração, stderr parcial normalizado) ficam fora do digest.
- **GREEN:** 7 aprovados; validação real: sem arquivos de relatório com `FFREPORT`; limite de saída encerra o FFmpeg com `SIGXFSZ` em 1 MiB; timeout real resulta em `inconclusive`.
- **Limitação residual:** o hard limit pré-existente do sistema prevalece se for menor; `preexec_fn` exige plataforma POSIX; a lista de quadros decodificados continua em memória do processo Python (O(quadros)).

### I4A-04 (falhas das ferramentas externas)

- **Evidência:** decodificador que não executa (`OSError`) virava integridade `failed`; processo encerrado por sinal (código negativo) e falta de memória (`Cannot allocate memory`) também; `subprocess.SubprocessError` genérico propagava como traceback; executor que devolvia `stdout=None` ou texto causava `TypeError`; uma reanálise com timeout substituía um `quality.json` anterior válido. Durante a validação real surgiu um caso adicional: com memória insuficiente o FFmpeg nem carrega as bibliotecas e termina com **código 127** (`error while loading shared libraries ... failed to map segment`), o que seria classificado como recusa do arquivo.
- **Testes:** 13 casos `test_i4a_04_*` — RED: 8 reprovados de 10 no RED inicial (2 guardas) e 3 reprovados de 3 no RED adicional.
- **Correção:** estados de decodificação `failed` (código positivo, o arquivo foi recusado), `killed` (sinal), `resource_limit` (marcadores de falta de memória), `tool_error` (exceção do executor, resultado malformado, códigos 126/127, falha do carregador), `timeout` e `unparseable` — todos, exceto `failed`, resultam em `inconclusive`; mensagens do decodificador só contam como evidência quando a decodificação terminou por si (`completed`/`failed`); texto e `None` aceitos de forma segura; reanálise com falha de ferramenta e relatório anterior válido → erro "relatório anterior válido preservado", sem escrita.
- **GREEN:** 13 aprovados; validação real: com `memory_bytes=256 MiB` a análise é recusada com erro (nenhum veredito sobre o arquivo).
- **Limitação residual:** a classificação de falta de memória e de falha de carregamento depende de marcadores textuais do FFmpeg/carregador.

### I4A-05 (arquivos, links simbólicos e exceções)

- **Evidência:** um lock de raiz substituído por link simbólico gerava `ValidationError` de segurança que era **mascarada** como "raiz ocupada"; trocar a origem durante a análise por um link para o mesmo inode passava despercebido (`stat` segue links); `sha256_file` seguia links simbólicos; origem sem permissão de leitura gerava `PermissionError` bruto; um `quality.json` anterior era lido sem limite de tamanho.
- **Testes:** 6 casos `test_i4a_05_*` — RED: 5 reprovados (1 guarda de concorrência).
- **Correção:** só `BlockingIOError` é traduzido para "raiz ocupada"; erros de segurança propagam. Origem aberta uma vez com `O_RDONLY | O_NOFOLLOW | O_CLOEXEC`; SHA-256 lido desse descritor; identidade (dispositivo, inode, tamanho, mtime e tipo) conferida pelo descritor e por `lstat` antes e depois; mensagens claras para ausência, permissão e link. Relatório anterior acima de 64 MiB não é lido (tratado como ilegível).
- **GREEN:** 6 aprovados; validação real: origem por link simbólico recusada.
- **Limitação residual:** FFmpeg/FFprobe recebem o caminho, não o descritor; uma troca seguida de restauração idêntica (mesmo inode, tamanho e mtime) entre as verificações não é detectável.

### I4A-06 (validação dos parâmetros da API genérica)

- **Evidência real:** `sha256_file(..., chunk_bytes=0)` devolvia **silenciosamente o SHA-256 do arquivo vazio**; `Expectations(fps=0)` causava `ZeroDivisionError`; tolerância `NaN` causava `ValueError` ao calcular; dimensões em texto ou booleanas, timeouts não positivos e contexto não serializável eram aceitos.
- **Testes:** 35 casos `test_i4a_06_*` — RED: 35 reprovados.
- **Correção:** `Expectations` e `QualityDeps` validam tipos e faixas em `__post_init__` (inteiros sem booleanos, números finitos, mínimos de memória/saída/stderr); `sha256_file` valida o bloco; contexto deve ser objeto JSON finito; caminho validado por `path_argument` (texto vazio recusado); tudo antes de qualquer ferramenta, com `ValidationError`.
- **GREEN:** 35 aprovados.
- **Limitação residual:** o mínimo aceito de `memory_bytes` (256 MiB) é insuficiente para carregar o FFmpeg deste ambiente; o resultado é recusa com erro, não veredito falso.

### I4A-07 (consistência das mensagens e da documentação)

- **Evidência:** mensagens de erro do módulo misturavam início minúsculo e maiúsculo; a ajuda de `analyze` não documentava os códigos de saída; README/ARCHITECTURE não informavam limites efetivos nem a tolerância de 0,1 s sem taxa nominal; o README apresentava o tempo da análise sintética como "4× o tempo real".
- **Testes:** 6 casos `test_i4a_07_*` — RED: 6 reprovados.
- **Correção:** mensagens com inicial maiúscula e ponto final; ajuda de `analyze` com códigos 0/1/2; README e ARCHITECTURE com limites, regras de classificação e tolerâncias efetivas; tempo sintético apresentado como observação única, não como medição de desempenho.
- **GREEN:** 6 aprovados.
- **Limitação residual:** mensagens de módulos anteriores (por exemplo, `paths.py`) mantêm seu estilo original.

### I4A-08 (cobertura de regressões e isolamento dos testes)

- **Evidência:** o script de validação sintética contabilizava como aprovada uma entrada com `condition=True` fixo (tempo de execução); a barreira original de `tests/test_quality.py` substituía `psutil` por módulo vazio (acesso falharia com `AttributeError`, não com falha explícita); faltavam regressões para os achados acima.
- **Testes:** 3 casos `test_i4a_08_*` — RED: 2 reprovados (1 guarda).
- **Correção:** registros informativos separados (`info`) e não contabilizados; nenhuma chamada `check` com condição constante (verificado por AST); barreira de `tests/test_quality.py` reforçada — as funções de `psutil` falham com `AssertionError` (única alteração nesse arquivo; nenhuma expectativa de teste mudou); 85 regressões novas com barreira própria (PATH, `subprocess.run`, MSS e psutil).
- **GREEN:** 3 aprovados.
- **Limitação residual:** um teste antigo do I4a substitui `os.replace` via `neuropilot_local.storage.os`, o que equivale a substituí-lo globalmente durante aquele teste; mantido para preservar o teste original.

## Validação sintética com ferramentas reais (observado pelo agente; fora da suíte)

`PYTHONPATH=src neuropilot/bin/python scripts/i4a_synthetic_validation.py` — vídeos `testsrc2` gerados em CPU em diretório temporário removido ao final, usando o executor limitado padrão: **35/35 verificações efetivas aprovadas** e 1 registro informativo não contabilizado (tempo de uma análise de 10 s de vídeo 1080p60 sintético: cerca de 2,5 s, observação única). Além dos 25 casos do I4a: TS íntegro e truncado (completude `inconclusive`), `FFREPORT` sem arquivos criados, timeout real `inconclusive`, origem por link recusada, `Expectations(fps=0)` recusada, limite de saída com `SIGXFSZ` e limite de memória que recusa a análise sem veredito. Origem com SHA-256 idêntico antes e depois em todos os casos; nenhum arquivo extra criado.

## Resultado final

- Achados resolvidos: **8/8** (I4A-01 a I4A-08), mais o caso adicional do código 127 dentro do I4A-04.
- Suíte: **524 aprovados** com `-W error` (439 anteriores preservados + 85 novos).
- Arquivos protegidos, gravador, monitoramento, manifestos e testes anteriores ao I4a: inalterados. `tests/test_quality.py`: apenas a barreira de psutil reforçada.

## Dívidas técnicas opcionais

- Passar o descritor já aberto às ferramentas (`/proc/self/fd` ou `pipe:`) para eliminar a janela entre verificação e uso do caminho.
- Processar a saída `framemd5` em fluxo, sem manter todos os quadros em memória, para arquivos muito longos.
- Classificar códigos de saída do FFprobe por categoria de erro em vez de tratar todo código positivo como recusa do arquivo.
- Ampliar a lista de formatos com duração de cabeçalho após verificação individual (por exemplo, AVI).
- Restringir o teste antigo que substitui `os.replace` a um ponto de injeção local.
- Consolidar as barreiras sintéticas (MSS, psutil, PATH, subprocessos) em `tests/conftest.py` (dívida já registrada desde o I3).

---

## Rodada residual do I4a.1 (Antigravity — diagnóstico contra o relatório completo e correções residuais)

- **Referência completa da auditoria:** preservada em [I4A_AUDIT.md](I4A_AUDIT.md).
- **Proveniência e separação:** as correções descritas nas seções anteriores (439 → 524 testes, +85 regressões) foram implementadas pelo **Claude Code** a partir dos títulos dos achados. Esta rodada (524 → **554 testes**, +30 regressões) foi executada pelo **Antigravity** comparando item a item o relatório original completo com o código e os testes existentes, corrigindo exclusivamente as lacunas residuais sem desfazer as melhorias já adequadas do Claude Code.

### Diagnóstico individual dos oito achados originais (após rodada do Claude Code)

| Achado | Classificação pós-Claude Code | Já resolvido pelo Claude Code (preservado) | Lacunas residuais tratadas nesta rodada (Antigravity) |
| --- | --- | --- | --- |
| `I4A-01` | `RESOLVED` | `codec_name=None` e resolução parcial (`height=None`/texto/bool) → `inconclusive`; `container` com chaves fixas; `readable=None` para ferramenta sem resposta/saída inválida (10 testes). | Nenhuma; não refeito. |
| `I4A-02` | `PARTIALLY RESOLVED` | `duration_source` (`header` vs `estimated`), excesso > tolerância como `inconclusive`, `start_seconds` no contêiner. | `_completeness()` ainda comparava apenas `end_seconds` (em float arredondado), ignorando `first_pts_seconds` (início tardio passava como `passed`; offset de PTS virava falso excesso). |
| `I4A-03` | `PARTIALLY RESOLVED` | `limited_run` com `RLIMIT_AS` (4 GiB), `RLIMIT_FSIZE` (512 MiB), `RLIMIT_CORE=0`, ambiente sem `FFREPORT`/`AV_LOG_*`, leitura de `stderr` limitada a 4 MiB e `exc.stderr` preservado em `TimeoutExpired`. | Teto anterior (`MAX_DECODE_SECONDS=86400`) permitia até 345.720 s (4 dias) e não limitava `decode_timeout_factor`; `limited_run` ainda chamava `out.read()` sem limite quando filho morria por sinal (`SIGXFSZ`). |
| `I4A-04` | `PARTIALLY RESOLVED` | Classificação de falhas de `metadata`/`decode` (`failed`, `killed`, `resource_limit`, `tool_error`, `timeout`, `unparseable`, códigos 126/127) e preservação de relatório anterior válido em falha de ferramenta. | Passagem de pacotes ainda executava com `video_streams == 0`; falha/timeout/JSON inválido em pacotes e `stderr` de pacotes com `available=False` eram ignorados por `_integrity` e `tool_failures`. |
| `I4A-05` | `PARTIALLY RESOLVED` | Lock só traduz `BlockingIOError` (symlink propaga `ValidationError`); `O_RDONLY \| O_NOFOLLOW \| O_CLOEXEC`; identidade por `fstat` e `lstat` com `OSError`; limite de 64 MiB para relatório anterior. | Faltava `reject_symlinks(target)` e checagem de arquivo regular imediatamente antes de `atomic_write_json` pós-análise, e `st_ctime_ns` em `_source_identity`. |
| `I4A-06` | `PARTIALLY RESOLVED` | Validação completa em `Expectations`/`QualityDeps`/`sha256_file`/contexto/caminho (35 testes). | `_path_names` não incluía `str(path.absolute())` (vazando caminho relativo com `..`); `compare_previous` marcava `expectations`/`context` diferentes como `failed` em vez de `inconclusive`. |
| `I4A-07` | `PARTIALLY RESOLVED` | Estilo padronizado das mensagens em `quality.py`, códigos de saída no `--help` de `analyze`, limites documentados em `README.md` e `ARCHITECTURE.md`. | `KeyboardInterrupt` na CLI para `analyze` ainda imprimia mensagem de captura/`created`; `docs/REQUIREMENTS.md` (linhas 7, 54 e 64) contradizia o status do I4a. |
| `I4A-08` | `PARTIALLY RESOLVED` | `info` separado de `check` no script sintético (verificado por AST), barreira de `psutil` em `test_quality.py` e 85 testes em `test_quality_hardening.py`. | Barreiras de `test_quality.py` e `test_quality_hardening.py` não stubavam `mss.exception` nem bloqueavam `shutil.disk_usage`; faltavam testes de estados ativos, ausência de artefato `video`, `discover_tools` com erro/timeout e caminhos de erro na CLI. |

### Ciclo RED → GREEN → REFACTOR das correções residuais (observado pelo agente)

Comando: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider`.

| Etapa | Resultado |
| --- | --- |
| Baseline (pós-Claude Code) | **524 aprovados**, 0 reprovados, 0 ignorados (3,24 s) |
| RED (30 casos novos ao final de `tests/test_quality_hardening.py`, antes de qualquer alteração de runtime/docs) | **23 reprovados, 531 aprovados** (os 524 anteriores preservados + 7 guardas de não regressão em caminhos antes sem cobertura) |
| GREEN (correções residuais em `quality.py`, `cli.py`, `docs/REQUIREMENTS.md` e barreiras em `test_quality.py`/`test_quality_hardening.py`) | **554 aprovados**, 0 reprovados, 0 ignorados (3,17 s) |
| REFACTOR (guarda contra `OverflowError` em `_fraction` e reconciliação documental) | **554 aprovados**, 0 reprovados, 0 ignorados |

### Evidências das correções residuais implementadas nesta rodada

- **`I4A-02`:** `_completeness()` agora usa aritmética exata em `Fraction` (`covered = (last.pts + last.duration - first.pts) * time_base` frente à duração exata do cabeçalho), reprovando início tardio (`first_pts > tolerance` com déficit acima da tolerância) e anotando `first_pts` não nulo quando a duração é integralmente coberta.
- **`I4A-03`:** `QualityDeps` ganhou `decode_timeout_max: float = 3600.0` (teto absoluto independente dos metadados do arquivo e de `decode_timeout_factor`, validado como finito `> 0` e `≥ decode_timeout_base`, registrado em `execution.limits.decode_timeout_max_seconds`); em `limited_run()`, `stdout` retorna `b""` se `returncode < 0` (evitando ler centenas de MiB de um filho encerrado por `SIGXFSZ`) e é limitado a `out.read(output_bytes)` nos demais casos.
- **`I4A-04`:** consulta de pacotes condicionada a `container["readable"] and video_streams`; `_packets()` registra `status` e `returncode` (alinhado a `_decode()`); `_integrity()` reprova em `packet_status == "failed"` ou mensagens de erro em `"completed"`/`"failed"`, e marca `inconclusive` em falhas de ferramenta/parsing (`TOOL_FAILURES`); `tool_failures()` inclui falhas de ferramenta de pacotes, preservando `quality.json` anterior válido em `--replace`.
- **`I4A-05`:** `_source_identity()` inclui `st_ctime_ns`; `analyze_session()` reexecuta `reject_symlinks(target)` e verificação de arquivo regular imediatamente antes de `atomic_write_json(target, report, prefix=".quality-")`.
- **`I4A-06`:** `_path_names()` inclui `str(path.absolute())`; `compare_previous()` retorna `inconclusive` quando `expectations` ou `context` diferem da análise anterior (mantendo `failed` quando origem, ferramentas, expectativas e contexto coincidem mas o resultado diverge).
- **`I4A-07`:** `cli.py` diferencia a mensagem de `KeyboardInterrupt` por subcomando (`analyze` não menciona mais captura/`created`, mantendo código `130`); `docs/REQUIREMENTS.md` reconciliado nas linhas 7, 54 (`RES-10`) e 64.
- **`I4A-08`:** barreiras de `tests/test_quality.py` e `tests/test_quality_hardening.py` agora stubam `mss.exception` (`ScreenShotError`) e bloqueiam `shutil.disk_usage`; 30 regressões adicionais cobrem todos os itens residuais e lacunas anteriores.

### Resultado consolidado do I4a.1

- Achados originais resolvidos: **8/8** (`I4A-01` a `I4A-08`), com relatório completo salvo em [I4A_AUDIT.md](I4A_AUDIT.md).
- Suíte sintética completa: **554 aprovados**, 0 reprovados, 0 ignorados com `-W error` (372 anteriores ao I4a + 67 do I4a + 85 do Claude Code + 30 desta rodada residual).
- Arquivos protegidos, gravador, monitoramento, manifestos e testes anteriores ao I4a: inalterados. Nenhuma captura, consulta a hardware, leitura de `data/sessions/` ou `configs/local/`, instalação, commit, push ou início de I4b/I5/I6.
