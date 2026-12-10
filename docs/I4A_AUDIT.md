# Relatório de Auditoria Independente — I4a (Quality Analyzer)

- **Data:** 2026-12-10
- **Auditor:** Antigravity (auditoria independente exclusivamente de leitura)
- **Baseline comparada:** commit `ee4ad5f` (372 testes) → implementação inicial do I4a (versão `0.4.0`, 439 testes: 372 anteriores + 67 novos)

## 1. Veredito

**`APPROVED WITH MINOR CHANGES`** (0 CRITICAL, 0 HIGH, 3 MEDIUM, 5 LOW).

A arquitetura e os fundamentos conceituais do I4a estão muito bem executados: há separação clara entre **integridade**, **completude**, **conformidade** e **reprodutibilidade**; o SHA-256 é explicitamente tratado como identificação de conteúdo; pacotes (ordem do arquivo) e quadros decodificados (ordem de apresentação) não são confundidos; lacunas e quadros consecutivos idênticos são descritos sem atribuição indevida de descarte ou duplicação; nenhum critério `CA-*` é julgado antecipadamente; o gravador, o monitoramento e os manifestos permanecem intocados; e a escrita de `quality.json` é atômica sob o mesmo lock do gravador.

Os 3 achados **MEDIUM** apontam desvios pontuais verificáveis contra contratos declarados do próprio I4a (metadados parcialmente ausentes virando `failed` em vez de `inconclusive`, checagem de completude cega a `first_pts_seconds`, e timeout sem teto / `stderr` sem limite de memória em subprocessos) e recomendam um sub-incremento enxuto de correções (**I4a.1**) antes do encerramento formal do I4a.

---

## 2. Resultado dos testes (observado pelo auditor)

- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider`: **439 aprovados, 0 reprovados, 0 ignorados (2,86 s)**.
- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest --collect-only -q -p no:cacheprovider tests/test_quality.py`: **67 casos coletados** em [tests/test_quality.py](../tests/test_quality.py) (372 anteriores preservados + 67 novos = 439).
- `git diff --check`: saída `0`.
- `git diff --check ee4ad5f`: saída `0`.

---

## 3. Preservação da baseline (`ee4ad5f`)

- **Arquivos modificados (9):** [AGENTS.md](../AGENTS.md), [README.md](../README.md), [ROADMAP.md](../ROADMAP.md), [docs/ARCHITECTURE.md](ARCHITECTURE.md), [docs/DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md), [docs/REQUIREMENTS.md](REQUIREMENTS.md), [src/neuropilot_local/__init__.py](../src/neuropilot_local/__init__.py) (`0.4.0`), [src/neuropilot_local/cli.py](../src/neuropilot_local/cli.py) (subcomando `analyze`), [src/neuropilot_local/storage.py](../src/neuropilot_local/storage.py) (parâmetro opcional `prefix: str = ".manifest-"` em `atomic_write_json`, preservando o comportamento padrão).
- **Arquivos não rastreados (3):** [src/neuropilot_local/quality.py](../src/neuropilot_local/quality.py), [tests/test_quality.py](../tests/test_quality.py), [scripts/i4a_synthetic_validation.py](../scripts/i4a_synthetic_validation.py).
- **Preservação verificada (`git diff --exit-code ee4ad5f` = 0):** inalterados `requirements.txt`, `.gitignore`, `pytest.ini`, `configs/i1.example.json`, `docs/I1_REVIEW_FIXES.md`, `docs/I2_REVIEW_FIXES.md`, `docs/I3_REVIEW_FIXES.md`, `tests/conftest.py`, todos os 8 arquivos de teste anteriores (`test_cli.py`, `test_config.py`, `test_storage.py`, `test_hardening.py`, `test_r01.py`, `test_recording.py`, `test_resources.py`, `test_monitoring_lifecycle.py`) e os módulos do gravador/monitoramento/manifesto (`config.py`, `errors.py`, `json_io.py`, `manifest.py`, `paths.py`, `recorder.py`, `resources.py`, `session.py`, `__main__.py`). `tests/output/test_nvenc.mp4` (`25.328.802` bytes) e os diretórios vazios `src/controller/` e `src/dataset/` permanecem preservados.

---

## 4. Achados da auditoria

Nenhum achado **CRITICAL** ou **HIGH** foi identificado.

### MEDIUM

#### `I4A-01` (MEDIUM — Valores ausentes em conformidade): `codec_name=None` ou `height=None` (com `width` presente) produzem `failed` em vez de `inconclusive`

- **Arquivo e linhas (na versão auditada do I4a):** `src/neuropilot_local/quality.py:524-540` (`_conformance`).
- **Evidência:**
  - Linhas 524–530: `observed_codec = None if stream is None else stream["codec_name"]`, mas o ramo de ausência testa apenas `elif stream is None:`. Quando o stream de vídeo existe com `codec_name: None` (codec ausente/não identificado no FFprobe), a comparação cai no `else` (`None == expectations.codec` → `False`), classificando `codec` como `"failed"` (`"comparação exata"`).
  - Linhas 533–539: `observed_size = None if stream is None or stream["width"] is None else [stream["width"], stream["height"]]` não testa `stream["height"] is None`. Com `width=1920` e `height=None`, `observed_size` vale `[1920, None]` e cai no `else`, classificando `resolution` como `"failed"`.
- **Impacto:** Viola a premissa obrigatória do I4a de que ausência de metadado/medição resulta em `inconclusive`, nunca em reprovação falsa.
- **Recomendação:** Alterar a guarda de `codec` para `elif observed_codec is None:` e a de `resolution` para `stream is None or stream["width"] is None or stream["height"] is None`, retornando `inconclusive` com motivo explícito, e acrescentar testes de regressão em `tests/test_quality.py`.

#### `I4A-02` (MEDIUM — Completude): `_completeness()` considera apenas `end_seconds` e ignora `first_pts_seconds`

- **Arquivo e linhas (na versão auditada do I4a):** `src/neuropilot_local/quality.py:488-513` (`_completeness`) e `src/neuropilot_local/quality.py:382-387` (`_presentation`).
- **Evidência:** Linhas 504–508 calculam `shortfall = Fraction(str(container["duration_seconds"])) - Fraction(str(presentation["end_seconds"]))` usando floats já arredondados (`_round`), sem considerar `first_pts_seconds`.
  - Se um arquivo declara `duration = 10.0 s`, mas só apresenta quadros de `first_pts = 5.0 s` até `end = 10.0 s` (primeiros 5 s ausentes), `shortfall = 0.0` e `_completeness()` retorna **`passed`** (`"quadros apresentados cobrem a duração declarada do contêiner"`).
  - Inversamente, em um arquivo genérico válido com offset inicial positivo de PTS (ex.: `first_pts = 100.0 s`, duração declarada `10.0 s`, `end = 110.0 s`), `shortfall = -100.0 s`, emitindo nota espúria de excesso de 100 s.
- **Impacto:** Falso positivo em completude para vídeos com ausência/truncamento no trecho inicial e distorção do cálculo para vídeos genéricos com `first_pts != 0`.
- **Recomendação:** Calcular a duração efetivamente coberta em `Fraction` exato (`(last.pts + last.duration - first.pts) * time_base`, sem passar por float arredondado) e verificar separadamente `first_pts` (ex.: registrando nota ou checando frente ao `start_time` do contêiner quando `first_pts > tolerance`), com testes para início tardio (`first_pts > 0`) e offset de PTS.

#### `I4A-03` (MEDIUM — Subprocessos, memória e timeout): `decode_timeout` sem teto superior e `stderr` sem limite de memória

- **Arquivo e linhas (na versão auditada do I4a):** `src/neuropilot_local/quality.py:262-270` (`_execute`) e `src/neuropilot_local/quality.py:584-589` (`analyze_video`).
- **Evidência:**
  - Linhas 584–585: `timeout = deps.decode_timeout_base + deps.decode_timeout_factor * declared` confia diretamente na duração declarada pelo contêiner sem teto máximo. Um contêiner corrompido ou adulterado com duração absurda (ex.: `1e9` s) gera um timeout de ~4 bilhões de segundos, anulando a proteção contra travamento.
  - Linha 264: `_execute()` usa `subprocess.run(..., capture_output=True)`, mantendo a íntegra de `stderr` em RAM antes de `normalize_messages()` reter apenas 20 linhas de 240 caracteres. Em vídeos longos (ex.: 600 s) severamente corrompidos, o decodificador H.264 pode emitir dezenas ou centenas de megabytes de erros em `stderr`. Além disso, em `subprocess.TimeoutExpired` (linha 265), `exc.stderr` já coletado é descartado (`b""`), perdendo diagnósticos do travamento.
- **Impacto:** Possível esgotamento de memória em vídeos longos corrompidos e bypass prático do limite de timeout por cabeçalho de duração corrompido.
- **Recomendação:** Adicionar um teto configurável (`decode_timeout_max`, ex.: `3600.0` s) ao cálculo de `timeout`; preservar/normalizar `exc.stderr` em `TimeoutExpired`; e limitar o acúmulo de `stderr` em memória (por leitura incremental/truncamento limitado de bytes, mantendo a contagem/amostra determinística ou sinalizando truncamento).

---

### LOW

#### `I4A-04` (LOW — Erros externos na passagem de pacotes): falha silenciosa/timeout em `_packets` é ignorada por `_integrity`, e pacotes são consultados mesmo sem stream de vídeo

- **Arquivo e linhas (na versão auditada do I4a):** `src/neuropilot_local/quality.py:336-353`, `463-464` e `579-583`.
- **Evidência:** `_integrity()` verifica apenas `packets["messages"]["count"]`, mas não considera `packets["available"] is False` quando `ffprobe` falha com `returncode != 0`, `oserror`, `timeout` ou JSON inválido com `stderr` vazio. Além disso, a linha 579 executa `ffprobe -select_streams v:0` mesmo quando `video_streams == 0`.
- **Impacto:** Uma falha silenciosa de ferramenta externa na leitura de pacotes pode passar com `integrity="passed"`; e arquivos sem stream de vídeo disparam uma invocação desnecessária do FFprobe.
- **Recomendação:** Condicionar a consulta de pacotes a `if container["readable"] and video_streams:` e refletir falhas de execução/timeout/parsing de pacotes em `_integrity` (ao menos como `inconclusive` ou `failed` em `returncode != 0`/`oserror`, conforme política adotada).

#### `I4A-05` (LOW — Segurança/diagnóstico no lock, remoção concorrente e pós-análise)

- **Arquivo e linhas (na versão auditada do I4a):** `src/neuropilot_local/quality.py:273-275`, `590-591`, `696-700` e `714`.
- **Evidência:**
  - Linhas 696–700: `except NeuroPilotError as exc:` em torno de `recording_lock(storage.root)` captura também `ValidationError` (subclasse em `errors.py:8`). Se `.recording.lock` for link simbólico, o acesso continua bloqueado, mas o erro de segurança é mascarado como `"raiz de sessões ocupada por gravação ou outra análise"`.
  - Linhas 273–275 e 590–591: `_source_identity()` usa `path.stat()` (segue symlink) em vez de `lstat()` + `S_ISREG`, e não captura `OSError` — se o vídeo de origem for removido durante a análise, escapa um `FileNotFoundError` cru em vez de `NeuroPilotError("vídeo de origem alterado durante a análise...")`.
  - Linha 714: `atomic_write_json(target, report, prefix=".quality-")` não repete `reject_symlinks(target)` imediatamente antes da escrita (ao contrário de `_persist_manifest` em `storage.py:74`).
- **Impacto:** Diagnóstico incorreto para violação de link simbólico no lock e exceção inconsistente (`FileNotFoundError` vs `NeuroPilotError`) em remoção concorrente da origem.
- **Recomendação:** Adicionar `except ValidationError: raise` antes de `except NeuroPilotError` na linha 698; usar `lstat()` + checagem `S_ISREG` (incluindo `st_ctime_ns`) com tratamento de `OSError` em `_source_identity()`; e chamar `reject_symlinks(target)` imediatamente antes de `atomic_write_json`.

#### `I4A-06` (LOW — Validação da API genérica `analyze_video` / `compare_previous` e normalização de caminhos)

- **Arquivo e linhas (na versão auditada do I4a):** `src/neuropilot_local/quality.py:80-111`, `203`, `218-223`, `426`, `551`, `572` e `644-654`.
- **Evidência:**
  - Em chamadas diretas ao núcleo genérico, `Expectations` e `QualityDeps` não validam parâmetros inválidos: `chunk_bytes <= 0` faz `stream.read(0)` retornar `b""` imediatamente, fazendo `sha256_file()` devolver silenciosamente o SHA-256 de arquivo vazio para um arquivo não vazio; `fps <= 0` causa `ZeroDivisionError`; `duration_seconds` ou `duration_tolerance_seconds` não finitos causam `ValueError`; `threads < 1` envia argumento inválido ao FFmpeg.
  - Em `normalize_messages()` (linha 203), `names` inclui `str(path)`, `os.path.abspath(path)` e `str(path.resolve())`, mas **não** `str(path.absolute())` (que é exatamente a forma passada em `source` na linha 572). Para um caminho relativo contendo `..` (ex.: `Path("a/../clip.mkv")`), `str(path.absolute())` mantém `..` e pode vazar o caminho completo em `stderr`.
  - Em `compare_previous()` (linhas 644–654), reanalisar o mesmo arquivo com as mesmas ferramentas porém `Expectations` (ou `context`) diferentes gera `status="failed"` (`"mesma origem e ferramentas produziram resultado diferente"`) em vez de `inconclusive` (não afeta `analyze_session` porque o manifesto é imutável, apenas a API genérica).
- **Impacto:** Comportamento frágil ou enganoso no uso direto da API genérica `analyze_video`/`compare_previous`.
- **Recomendação:** Validar invariantes em `__post_init__` de `Expectations` e `QualityDeps` (incluindo `chunk_bytes >= 1`, `threads >= 1`, `fps > 0` se informado, durações/tolerâncias finitas `>= 0`); adicionar `str(path.absolute())` em `normalize_messages()`; e tratar divergência em `expectations`/`context` como `inconclusive` em `compare_previous()`.

#### `I4A-07` (LOW — Mensagem de `Ctrl+C` na CLI e inconsistência documental em `REQUIREMENTS.md`)

- **Arquivos e linhas (na versão auditada do I4a):** `src/neuropilot_local/cli.py:99-102` e `docs/REQUIREMENTS.md:7`, `54`, `64` vs `66`.
- **Evidência:**
  - `cli.py:99-102`: um `KeyboardInterrupt` durante `analyze` imprime `"Operação cancelada antes do início da captura; se houver registro created, confira o catálogo."` — redação específica de `record`.
  - `docs/REQUIREMENTS.md`: as linhas 7, 54 (`RES-10`) e 64 ainda afirmam que `"I4 permanece não autorizado"` / `"I4 (próximo incremento previsto) e seguintes permanecem não autorizados"`, contradizendo a linha 66 do mesmo arquivo (`Estado de I4a (implementado, aguarda auditoria independente e aprovação humana)`), bem como `AGENTS.md`, `README.md` e `ROADMAP.md`.
- **Impacto:** Mensagem confusa ao operador em interrupção manual do `analyze` e inconsistência interna em `docs/REQUIREMENTS.md`.
- **Recomendação:** Adequar a mensagem de `KeyboardInterrupt` na CLI conforme `args.command` e alinhar as linhas 7, 54 (`RES-10`) e 64 de `docs/REQUIREMENTS.md` para distinguir explicitamente **I4a** (autorizado/implementado, aguarda auditoria) de **I4b** e seguintes (não autorizados).

#### `I4A-08` (LOW — Lacunas de cobertura de testes e barreira `mss.exception` em `test_quality.py`)

- **Arquivo e linhas (na versão auditada do I4a):** `tests/test_quality.py:36-50` e `675-806`.
- **Evidência:**
  - A fixture `forbid_real_tools_and_sensors` (linhas 41–49) define um módulo `mss` sem `mss.exception` (diferente do hardening `I3-07` em `test_monitoring_lifecycle.py`) e não bloqueia `shutil.disk_usage`.
  - Embora os 67 testes sejam bem construídos, com mocks representativos e sem casos passando por razões erradas, faltam testes explícitos para:
    - `analyze_session` recusando estados ativos (`created`, `recording`, `stopping`), sessão sem artefato `video`, e `quality.json` existente como diretório/não regular com `--replace`;
    - remoção concorrente do vídeo durante `analyze_video`;
    - falhas em `discover_tools` (`returncode != 0`, timeout, cabeçalho inválido) e `_execute` com `OSError`;
    - `_conformance` com `codec_name=None` / `height=None`;
    - `_completeness` com `first_pts > 0` e com excesso acima da duração declarada;
    - falha silenciosa/timeout na passagem de pacotes;
    - erro de `--root` vazio/inválido e lock ativo via CLI `analyze`.
  - Sobre as **8 mutações temporárias** descritas em `docs/DEVELOPMENT_LOG.md:23`: constituem evidência complementar razoável (fornecida pelo implementador, não reproduzida pelo auditor), porém apenas resumida sem mapeamento explícito de cada mutação aos testes que falharam, e não cobrem os caminhos ausentes acima (como `I4A-01` e `I4A-02`).
- **Impacto:** Menor proteção contra regressões em caminhos de erro secundários e divergência pontual nas barreiras sintéticas entre suítes.
- **Recomendação:** Alinhar `forbid_real_tools_and_sensors` (incluindo `mss.exception` e bloqueio de `shutil.disk_usage`) e cobrir os caminhos de exceção listados junto com as regressões de `I4A-01` a `I4A-07`.

---

## 5. Avaliação do script de validação sintética (inspeção estática)

Inspecionado `scripts/i4a_synthetic_validation.py:1-144` (não executado nesta auditoria):

- **Isolamento confirmado:** gera exclusivamente vídeos genéricos (`lavfi testsrc2=size=1920x1080:rate=60`, `libx264` em CPU, sem áudio) dentro de `tempfile.TemporaryDirectory(prefix="neuropilot-i4a-")`, removido automaticamente ao término. Não acessa tela, GPU/NVENC, `data/sessions/`, `configs/local/`, credenciais, gravações privadas ou rede.
- **Coerência das verificações:** valida preservação do SHA-256 de origem antes/depois em cada caso, ausência de arquivos residuais e os cenários de vídeo íntegro, repetido, vazio, truncado (40%), corrompido (bytes invertidos entre 40% e 60%), ilegível, conformidade divergente, lacuna de 12 quadros e jitter de 5 ms.
- **Observações do auditor:** o resultado **25/25** reportado é **evidência fornecida pelo implementador, não reproduzida pelo auditor**; 1 das 25 entradas (linha 89) tem `condition=True` fixo (apenas informativo de desempenho); e o script exercita apenas `analyze_video`, não `analyze_session` nem a CLI `analyze`.

---

## 6. Limitações da auditoria

- Auditoria exclusivamente estática e de leitura; apenas a suíte sintética (`pytest -W error`), `git diff --check` e verificações somente leitura do Git foram executados.
- `scripts/i4a_synthetic_validation.py` não foi executado pelo auditor (os resultados 25/25 e o desempenho ~4,1× são evidências fornecidas pelo implementador).
- As 8 mutações temporárias não foram reproduzidas pelo auditor.
- Nenhum arquivo real de `data/sessions/`, `configs/local/`, hardware, sensor ou gravação privada foi acessado ou analisado.

---

## 7. Dívidas técnicas opcionais (sem necessidade de correção imediata no I4a)

- **Streaming de `packets` e `framemd5`:** para sessões muito longas (muito acima de 600 s), o parsing integral em memória de JSON de pacotes e `framemd5` cresce linearmente com o número de quadros (aceitável para 600 s / 36.000 quadros, ~10 MB, mas passível de leitura em streaming no futuro).
- **Consolidação global das barreiras sintéticas:** unificar bloqueios de `mss`/`mss.exception`, `psutil`, `shutil.which` e `shutil.disk_usage` em `tests/conftest.py` (dívida técnica já registrada no I3).
- **Comparação de `analyzer_version` em `compare_previous`:** decidir no futuro se diferença de `execution.analyzer_version` sob mesmo `schema_version` deve produzir `inconclusive` (mudança intencional do algoritmo) ou continuar `failed` (detecção de regressão de determinismo).
- **Nota descritiva para vídeo de 1 quadro:** em `_temporal()`, quando `len(frames) == 1`, `intervals_ms` é `None` e `unavailable_reason` permanece `None`; registrar motivo explícito (`"menos de dois quadros"`) seria um refinamento cosmético.
- **Releitura do manifesto sob o lock em `analyze_session`:** `storage.read(session_id)` ocorre antes da aquisição de `recording_lock(storage.root)`; revalidar após adquirir o lock eliminaria janela mínima de TOCTOU caso uma gravação finalize simultaneamente.

---

## 8. Recomendação

**Não encerrar formalmente o I4a antes de uma rodada pontual de correções (`I4a.1`).**

Recomenda-se autorizar **I4a.1** exclusivamente para corrigir os 3 achados **MEDIUM** (`I4A-01`, `I4A-02`, `I4A-03`) — e, opcionalmente no mesmo pacote enxuto, os 5 achados **LOW** (`I4A-04` a `I4A-08`) — acompanhados das respectivas regressões em `tests/test_quality.py`, seguindo para breve reauditoria e encerramento formal antes de iniciar o **I4b**.
