# Reauditoria Final Independente — I4a / I4a.1 (Quality Analyzer)

- **Data:** 2026-12-10
- **Auditor:** Auditoria independente (exclusivamente de leitura)
- **Baseline comparada:** commit `ee4ad5f` (`372` testes) → I4a (`0.4.0`, `439` testes) → I4a.1 Claude Code (`524` testes) → I4a.1 rodada residual (`554` testes)

## 1. Veredito

**`APPROVED`** (0 CRITICAL, 0 HIGH, 0 MEDIUM, 0 LOW bloqueadores).

Os oito achados originais registrados em [I4A_AUDIT.md](I4A_AUDIT.md) (`I4A-01` a `I4A-08`) foram verificados diretamente no código e nos testes e encontram-se **integralmente resolvidos**, sem regressões nos 524 testes anteriores (nem nos 372 anteriores ao I4a) e com preservação completa da baseline `ee4ad5f`. O incremento **I4a/I4a.1** está tecnicamente apto ao encerramento formal, sujeito à aprovação humana.

---

## 2. Resultado da suíte completa (observado pelo auditor)

- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider`: **554 aprovados, 0 reprovados, 0 ignorados (3,11 s)**.
  - Composição confirmada: **372** testes pré-I4a + **67** em [tests/test_quality.py](../tests/test_quality.py) + **115** em [tests/test_quality_hardening.py](../tests/test_quality_hardening.py) (**85** da rodada Claude Code + **30** da rodada residual) = **554** (`182` coletados nos dois módulos de qualidade).
- `git diff --check`: saída `0`.
- `git diff --check ee4ad5f`: saída `0`.
- Verificação de links locais e ausência de espaços finais nos oito documentos obrigatórios ([AGENTS.md](../AGENTS.md), [README.md](../README.md), [ROADMAP.md](../ROADMAP.md), [ARCHITECTURE.md](ARCHITECTURE.md), [REQUIREMENTS.md](REQUIREMENTS.md), [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md), [I4A_AUDIT.md](I4A_AUDIT.md), [I4A_REVIEW_FIXES.md](I4A_REVIEW_FIXES.md)): `ALL_8_DOCS_LINKS_OK`.

---

## 3. Matriz dos oito achados originais

| ID | Severidade original | Evidência verificada no código atual | Correção verificada (proveniência) | Regressões verificadas | Status |
| --- | --- | --- | --- | --- | --- |
| `I4A-01` | MEDIUM | [`quality.py#L497-L548`](../src/neuropilot_local/quality.py#L497-L548) (`_container`), [`quality.py#L766-L791`](../src/neuropilot_local/quality.py#L766-L791) (`_conformance`) | `observed_codec is None` e `width is None or height is None` → `inconclusive`; `container` com chaves fixas; `readable=None` quando ferramenta não responde ou produz JSON inválido (Claude Code). | `test_i4a_01_*` (10 casos em [`test_quality_hardening.py#L80-L114`](../tests/test_quality_hardening.py#L80-L114)) | **RESOLVED** |
| `I4A-02` | MEDIUM | [`quality.py#L719-L764`](../src/neuropilot_local/quality.py#L719-L764) (`_completeness`), [`quality.py#L897-L898`](../src/neuropilot_local/quality.py#L897-L898) | `duration_source` (`header` vs `estimated`) e excesso > tolerância como `inconclusive` (Claude Code); cobertura em `Fraction` exato `(last.pts + last.duration - first.pts) * time_base` detectando início tardio (`first_pts > tolerance`) e anotando offset não nulo sem falso excesso (rodada residual). | `test_i4a_02_*` (5 casos) + `test_i4a_02_residual_*` (2 casos em [`test_quality_hardening.py#L510-L527`](../tests/test_quality_hardening.py#L510-L527)) | **RESOLVED** |
| `I4A-03` | MEDIUM | [`quality.py#L144-L185`](../src/neuropilot_local/quality.py#L144-L185), [`quality.py#L352-L391`](../src/neuropilot_local/quality.py#L352-L391) (`limited_run`), [`quality.py#L862-L868`](../src/neuropilot_local/quality.py#L862-L868), [`quality.py#L907-L911`](../src/neuropilot_local/quality.py#L907-L911) | `limited_run` sem shell/stdin, `close_fds=True`, ambiente sem `FFREPORT`/`AV_LOG_*`, `RLIMIT_AS` (4 GiB), `RLIMIT_FSIZE` (512 MiB), `RLIMIT_CORE=0`, leitura de `stderr` limitada a 4 MiB com `truncated`, `exc.stderr` preservado em `TimeoutExpired` (Claude Code); `decode_timeout_max = 3600.0` s absoluto independente dos metadados e de `decode_timeout_factor`, registrado em `execution.limits.decode_timeout_max_seconds`, e `limited_run` retornando `stdout=b""` em `returncode < 0` e `out.read(output_bytes)` nos demais casos (rodada residual). | `test_i4a_03_*` (7 casos) + `test_i4a_03_residual_*` (8 casos em [`test_quality_hardening.py#L530-L580`](../tests/test_quality_hardening.py#L530-L580)) | **RESOLVED** |
| `I4A-04` | LOW | [`quality.py#L419-L453`](../src/neuropilot_local/quality.py#L419-L453), [`quality.py#L551-L570`](../src/neuropilot_local/quality.py#L551-L570), [`quality.py#L689-L706`](../src/neuropilot_local/quality.py#L689-L706), [`quality.py#L817-L827`](../src/neuropilot_local/quality.py#L817-L827), [`quality.py#L858-L868`](../src/neuropilot_local/quality.py#L858-L868), [`quality.py#L1028-L1033`](../src/neuropilot_local/quality.py#L1028-L1033) | Classificação `failed`/`killed`/`resource_limit`/`tool_error`/`timeout`/`unparseable` (incluindo códigos 126/127 e OOM) e preservação de `quality.json` anterior válido em `--replace` (Claude Code); passagem de pacotes condicionada a `video_streams > 0`, com `status`/`returncode` refletidos em `_integrity()` e `tool_failures()` (rodada residual). | `test_i4a_04_*` (13 casos) + `test_i4a_04_residual_*` (7 casos em [`test_quality_hardening.py#L583-L632`](../tests/test_quality_hardening.py#L583-L632)) | **RESOLVED** |
| `I4A-05` | LOW | [`quality.py#L304-L336`](../src/neuropilot_local/quality.py#L304-L336), [`quality.py#L470-L483`](../src/neuropilot_local/quality.py#L470-L483), [`quality.py#L842-L877`](../src/neuropilot_local/quality.py#L842-L877), [`quality.py#L982-L1038`](../src/neuropilot_local/quality.py#L982-L1038) | `O_RDONLY \| O_NOFOLLOW \| O_CLOEXEC`, `lstat`+`fstat` com `OSError`, lock propagando `ValidationError` (só `BlockingIOError` → "raiz ocupada"), limite de 64 MiB em `_previous_report` (Claude Code); `st_ctime_ns` em `_source_identity` e `reject_symlinks(target)` + checagem de arquivo regular imediatamente antes de `atomic_write_json` pós-análise (rodada residual). | `test_i4a_05_*` (6 casos) + `test_i4a_05_residual_*` (3 casos em [`test_quality_hardening.py#L635-L664`](../tests/test_quality_hardening.py#L635-L664)) | **RESOLVED** |
| `I4A-06` | LOW | [`quality.py#L115-L176`](../src/neuropilot_local/quality.py#L115-L176), [`quality.py#L214-L227`](../src/neuropilot_local/quality.py#L214-L227), [`quality.py#L276-L296`](../src/neuropilot_local/quality.py#L276-L296), [`quality.py#L326-L336`](../src/neuropilot_local/quality.py#L326-L336), [`quality.py#L955-L961`](../src/neuropilot_local/quality.py#L955-L961) | Validação estrita em `Expectations`, `QualityDeps`, `sha256_file`, `_check_context` e `path_argument` (Claude Code); `str(path.absolute())` incluído em `_path_names()`, divergência de `expectations`/`context` tratada como `inconclusive` em `compare_previous()` e guarda contra `OverflowError` em `_fraction()` (rodada residual). | `test_i4a_06_*` (35 casos) + `test_i4a_06_residual_*` (2 casos em [`test_quality_hardening.py#L667-L693`](../tests/test_quality_hardening.py#L667-L693)) | **RESOLVED** |
| `I4A-07` | LOW | [`cli.py#L41-L48`](../src/neuropilot_local/cli.py#L41-L48), [`cli.py#L114-L122`](../src/neuropilot_local/cli.py#L114-L122), [`REQUIREMENTS.md#L7`](REQUIREMENTS.md#L7), [`L54`](REQUIREMENTS.md#L54), [`L64-L66`](REQUIREMENTS.md#L64-L66) | Mensagens padronizadas em `quality.py`, códigos no `--help` de `analyze`, defaults/limites documentados em `README.md` e `ARCHITECTURE.md` (Claude Code); mensagem de `KeyboardInterrupt` na CLI diferenciada por subcomando (`analyze` sem menção a captura/`created`) e reconciliação de `docs/REQUIREMENTS.md` (rodada residual). | `test_i4a_07_*` (6 casos) + `test_i4a_07_residual_*` (2 casos em [`test_quality_hardening.py#L696-L714`](../tests/test_quality_hardening.py#L696-L714)) | **RESOLVED** |
| `I4A-08` | LOW | [`test_quality.py#L36-L62`](../tests/test_quality.py#L36-L62), [`test_quality_hardening.py#L34-L57`](../tests/test_quality_hardening.py#L34-L57), [`i4a_synthetic_validation.py#L40-L80`](../scripts/i4a_synthetic_validation.py#L40-L80) | Separação `info` vs `check` no script sintético (verificada por AST), `psutil` com `AssertionError` em `test_quality.py` e 85 testes em `test_quality_hardening.py` (Claude Code); `mss.exception` (`ScreenShotError`) e bloqueio de `shutil.disk_usage` nas barreiras de ambos os arquivos + cobertura de estados ativos, ausência de artefato `video`, `discover_tools` com erro/timeout e caminhos de erro na CLI (rodada residual). | `test_i4a_08_*` (3 casos) + `test_i4a_08_residual_*` (6 casos em [`test_quality_hardening.py#L717-L760`](../tests/test_quality_hardening.py#L717-L760)) | **RESOLVED** |

---

## 4. Novos achados (regressões ou defeitos)

- **Defeitos bloqueadores (CRITICAL / HIGH / MEDIUM / LOW): nenhum (0).**
- **Observação documental não bloqueadora (cosmética):** em [ROADMAP.md](../ROADMAP.md#L9), o parágrafo resumido de "Estado vigente" citava apenas `docs/I4A_REVIEW_FIXES.md` sem o link para `docs/I4A_AUDIT.md` (ao passo que as linhas 22 e 112 do mesmo arquivo e os demais documentos já referenciavam ambos e os 554 testes). Item encaminhado para ajuste na consolidação documental de encerramento do I4a/I4a.1, sem constituir defeito nem impedir aprovação.

---

## 5. Preservação da baseline (`ee4ad5f`)

- **Arquivos modificados (9):** [AGENTS.md](../AGENTS.md), [README.md](../README.md), [ROADMAP.md](../ROADMAP.md), [ARCHITECTURE.md](ARCHITECTURE.md), [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md), [REQUIREMENTS.md](REQUIREMENTS.md), [`__init__.py`](../src/neuropilot_local/__init__.py) (`0.4.0`), [`cli.py`](../src/neuropilot_local/cli.py) (`analyze` + mensagem de `KeyboardInterrupt` preservando o texto exato de `record`), [`storage.py`](../src/neuropilot_local/storage.py) (apenas parâmetro opcional `prefix: str = ".manifest-"` em `atomic_write_json`).
- **Arquivos não rastreados (6):** [I4A_AUDIT.md](I4A_AUDIT.md), [I4A_REVIEW_FIXES.md](I4A_REVIEW_FIXES.md), [`i4a_synthetic_validation.py`](../scripts/i4a_synthetic_validation.py), [`quality.py`](../src/neuropilot_local/quality.py), [`test_quality.py`](../tests/test_quality.py), [`test_quality_hardening.py`](../tests/test_quality_hardening.py).
- **Integridade confirmada (`git diff --exit-code ee4ad5f` = 0):** inalterados `requirements.txt`, `.gitignore`, `pytest.ini`, `configs/i1.example.json`, [I1_REVIEW_FIXES.md](I1_REVIEW_FIXES.md), [I2_REVIEW_FIXES.md](I2_REVIEW_FIXES.md), [I3_REVIEW_FIXES.md](I3_REVIEW_FIXES.md), `tests/conftest.py`, todos os 8 arquivos de testes anteriores (`372` casos), todos os módulos do gravador/monitoramento/manifesto (`config.py`, `errors.py`, `json_io.py`, `manifest.py`, `paths.py`, `recorder.py`, `resources.py`, `session.py`, `__main__.py`), `tests/output/test_nvenc.mp4` (`25.328.802` bytes) e os diretórios vazios `src/controller/` e `src/dataset/`.
- **Inspeção estática de [`i4a_synthetic_validation.py`](../scripts/i4a_synthetic_validation.py#L1-L215):** usa exclusivamente vídeos `lavfi testsrc2` gerados em CPU em `tempfile.TemporaryDirectory`, sem acesso a tela, GPU/NVENC, `data/sessions/`, `configs/local/`, credenciais, gravações privadas ou rede, e permanece compatível com as alterações residuais (`QualityDeps(decode_timeout_base=0.05, decode_timeout_factor=0.0)` respeita `decode_timeout_max=3600.0`, e `flood.returncode == -signal.SIGXFSZ and len(flood.stdout) <= MIB` permanece satisfeito com `stdout=b""`).

---

## 6. Limitações da auditoria e limitações conhecidas documentadas

- **Limitações desta reauditoria:** auditoria estática e exclusivamente de leitura, sem execução de ferramentas externas reais (`scripts/i4a_synthetic_validation.py` não foi reexecutado pelo auditor — os resultados 25/25 e 35/35 registrados nos documentos são evidências dos implementadores anteriores à rodada residual, não reproduzidas nesta reauditoria). Nenhum arquivo em `data/sessions/`, `configs/local/`, credencial, gravação privada, hardware ou sensor foi acessado.
- **Limitações conhecidas e corretamente documentadas do I4a/I4a.1:**
  - Ocultação de erros do H.264 que o decodificador não reporte não é detectável; `integrity="passed"` indica ausência de evidência de erro, não prova de conteúdo visual correto.
  - Duração truncada já gravada no cabeçalho do contêiner não é detectável pela checagem de completude; formatos sem duração no cabeçalho (como MPEG-TS) ficam `inconclusive` em completude.
  - Classificação de falta de memória e falha de carregamento (`126`/`127`, `OUT_OF_MEMORY_MARKERS`, `LOADER_MARKERS`) depende de convenções de código/texto do FFmpeg e do carregador; códigos positivos comuns do FFprobe continuam tratados como recusa do arquivo.
  - `RLIMIT_*` via `preexec_fn` exige plataforma POSIX (Ubuntu 24.04 alvo do MVP) e respeita hard limits menores já existentes no processo.
  - FFmpeg/FFprobe ainda recebem o caminho absoluto (não o descritor); uma troca seguida de restauração idêntica entre as checagens de identidade permanece fora do modelo de ameaça local.
  - Nenhuma gravação real do operador foi analisada pelo agente; `CA-01`, `CA-02`, `CA-03` e `CA-09` não são julgados no I4a (reservados ao I4b).

---

## 7. Dívidas técnicas opcionais (não bloqueadoras)

- Passar o descritor já aberto às ferramentas (`/proc/self/fd` ou `pipe:`) para eliminar a janela restante entre validação e invocação do caminho.
- Processar `packets` e `framemd5` em fluxo (streaming) sem reter todos os quadros em memória Python em arquivos muito longos.
- Ampliar a lista `HEADER_DURATION_FORMATS` após validação individual de formatos adicionais (ex.: AVI).
- Consolidar globalmente as barreiras sintéticas (`mss`/`mss.exception`, `psutil`, `shutil.which`, `shutil.disk_usage`) em `tests/conftest.py` (dívida registrada desde o I3) e isolar o `monkeypatch` de `os.replace` em um ponto de injeção local no teste antigo de `test_quality.py`.
- Releitura do manifesto sob o lock em `analyze_session` e nota descritiva específica quando `len(frames) == 1` em `_temporal()`.

---

## 8. Recomendação

**Recomenda-se aprovar o encerramento formal do incremento I4a/I4a.1** após revisão humana, mantendo **I4b (relatórios e avaliação de critérios), I5 e I6** não iniciados até autorização explícita. Como verificação complementar opcional no ambiente do operador (antes ou no encerramento formal), pode-se reexecutar uma vez `PYTHONPATH=src neuropilot/bin/python scripts/i4a_synthetic_validation.py` para registrar a confirmação pós-rodada residual com FFmpeg real sobre vídeos sintéticos em CPU.
