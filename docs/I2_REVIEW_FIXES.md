# NeuroPilot — Relatório de Auditoria e Correções do Incremento I2

- **Parecer da auditoria:** `CHANGES REQUIRED`
- **Data:** 2026-12-10
- **Base comparada:** Commit `dcb6795` (I1.1/R-01) → árvore de trabalho atual (I2).
- **Suíte observada na auditoria:** 228 testes aprovados (174 originais de I1/I1.1 preservados intactos + 54 novos em `tests/test_recording.py`).
- **Objetivo deste documento:** Orientar correções pontuais no escopo exclusivo de I2 antes da validação final e do commit.

## Regras e escopo para aplicação das correções

- Manter estritamente o escopo aprovado de I2 (`src/neuropilot_local/`, `tests/test_recording.py` e documentação correspondente).
- **Não** iniciar I3, **não** instalar dependências, **não** iniciar novas capturas, **não** acessar vídeos/dispositivos/sensores/rede, **não** usar sudo/Conda e **não** criar commits sem autorização explícita.
- Preservar integralmente `requirements.txt`, `.gitignore`, `pytest.ini`, `configs/i1.example.json`, `tests/output/test_nvenc.mp4`, os diretórios vazios `src/controller/` e `src/dataset/` e os 174 testes de I1/I1.1.
- Evitar refatorações fora dos pontos listados abaixo.

---

## Correções obrigatórias antes do encerramento de I2

### I2-01 (HIGH — Defeito comprovado): Transição `created → interrupted` rejeitada em `write_manifest()`, anulando a barreira após `SIGKILL` não confirmado

- **Arquivos e linhas:**
  - `src/neuropilot_local/storage.py` (linhas 101–108)
  - `src/neuropilot_local/session.py` (linhas 77–103 e 149–156)
- **Problema comprovado:**
  - `storage.py:102` define `"created": {"created", "recording", "failed"}`, omitindo `"interrupted"`.
  - Em `session.py:78-80`, `self.recorder.start(command)` executa antes de `self.storage.write_manifest(data)` persistir `state = "recording"`.
  - Se ocorrer falha entre o spawn do filho e a persistência de `"recording"` (ex.: `OSError` em `write_manifest`, `RuntimeError` em `Thread.start()` ou `KeyboardInterrupt`/`SIGTERM` imediato) **e** `self.recorder.stop()` escalonar para `SIGTERM`/`SIGKILL` (`forced=True`) ou não confirmar o `SIGKILL` (`returncode=None`), `session.py:150` define `data["state"] = "interrupted"` e `session.py:156` falha com `ValidationError: manifesto: transição de estado inválida.`.
  - Reproduzido em sandbox: com `SIGKILL` não confirmado nesse cenário, o manifesto em disco permanece em `state = "created"` e uma chamada seguinte a `SessionManager.record()` na mesma raiz **não é bloqueada** por `session.py:118-121`, iniciando uma segunda gravação concorrente.
- **Correção solicitada:**
  1. Em `src/neuropilot_local/storage.py` (linha 102), permitir `"interrupted"` a partir de `"created"`:
     `"created": {"created", "recording", "failed", "interrupted"}`.
  2. Adicionar testes de regressão em `tests/test_recording.py` cobrindo falha pós-spawn (ex.: falha em `write_manifest("recording")` e falha em `Thread.start()`) combinada com:
     - `stop()` escalonado (`SIGTERM`/`SIGKILL`) → manifesto persistido como `interrupted`;
     - `SIGKILL` não confirmado (`forced=True`, `returncode=None`) → manifesto persistido como `interrupted` e bloqueando corretamente a próxima chamada a `SessionManager.record()`.

### I2-02 (MEDIUM — Risco potencial / defeito de sincronização): Acesso concorrente sem lock a `VideoRecorder._diagnostic`

- **Arquivo e linhas:** `src/neuropilot_local/recorder.py` (linhas 139–165).
- **Problema:**
  - A thread daemon `ffmpeg-stderr` (`_drain()`) muta `self._diagnostic` (`extend(chunk)` e `del self._diagnostic[:-LOG_LIMIT]`) sem sincronização, enquanto `diagnostic()` na thread principal lê `bytes(self._diagnostic)` após `join(timeout=0.25)`.
  - Se o pipe `stderr` continuar aberto após 0,25 s (ex.: `SIGKILL` não confirmado ou descritor mantido aberto), `_drain()` continua mutando o `bytearray` concorrentemente à leitura, com risco de `BufferError` ou snapshot inconsistente acima de `LOG_LIMIT`.
- **Correção solicitada:**
  1. Adicionar `self._lock = threading.Lock()` em `VideoRecorder.__init__()`.
  2. Proteger o bloco `extend`/`del` em `_drain()` e a cópia `bytes(self._diagnostic)` em `diagnostic()` com `with self._lock:`.

### I2-03 (MEDIUM — Defeito comprovado de diagnóstico / risco operacional): Divergência entre `display` configurado e `DISPLAY` ativo não verificada nem diagnosticada

- **Arquivos e linhas:**
  - `src/neuropilot_local/recorder.py` (linhas 35–46)
  - `src/neuropilot_local/session.py` (linha 113)
  - `README.md` (linha 70)
- **Problema:**
  - `configs/i1.example.json` declara `"display": ":0"`, mas no Ubuntu 24.04/GDM a sessão gráfica ativa frequentemente roda em `:1`.
  - O código corretamente não faz fallback silencioso para `os.environ.get("DISPLAY")`, porém:
    - quando `monitor_geometry(display)` falha (`recorder.py:45-46`), a mensagem de erro omite qual display foi consultado e se `$DISPLAY` no ambiente é diferente;
    - se dois servidores X11 estiverem acessíveis simultaneamente, não há aviso ao operador de que `config["display"]` difere do `$DISPLAY` ativo.
- **Correção solicitada (sem jamais fazer fallback silencioso para `$DISPLAY`):**
  1. Na mensagem de erro de `monitor_geometry(display)`, informar o `display` configurado que foi consultado e, quando `os.environ.get("DISPLAY")` estiver definido e divergir (considerando equivalência `:N` e `:N.0`), informar explicitamente a divergência.
  2. Quando `os.environ.get("DISPLAY")` estiver definido e divergir do `display` configurado (normalizando `:N` vs `:N.0`), emitir aviso explícito em `stderr` antes de iniciar a captura (ou validar conforme contrato explícito documentado), preservando sempre o display configurado sem troca silenciosa.
  3. Atualizar `README.md` orientando conferir `echo $DISPLAY` antes de gravar, sem presumir `:0`.
  4. Cobrir o comportamento com testes sintéticos usando `monkeypatch.setenv("DISPLAY", ...)`.

### I2-04 (MEDIUM — Consistência documental): Registrar evidências da captura real de 30 s fornecidas pelo usuário

- **Arquivos e linhas:**
  - `docs/DEVELOPMENT_LOG.md` (linhas 3–9 e 41–47)
  - `README.md` (linhas 13 e 97)
  - `ROADMAP.md` (linhas 9, 18 e 66)
  - `docs/REQUIREMENTS.md` (linha 62)
- **Problema:**
  - Os documentos atuais corretamente não extrapolam os testes sintéticos em CPU, mas ainda listam a captura real de 30 s como pendente/não executada.
- **Correção solicitada:**
  1. Registrar nos quatro documentos as evidências da captura real de 30 s sob a categoria explícita **"Evidência fornecida pelo usuário, não reproduzida pelo agente"**:
     - Captura real de 30 s em 1920 × 1080 com encoder configurado H.264 NVENC;
     - 1.785 frames contabilizados; FPS efetivo estimado de 59,50; desvio de 0,83% na contagem nominal;
     - Arquivo de 74.586.272 bytes;
     - Decodificação integral externa por CPU com código de retorno 0;
     - Encerramento automático sem intervenção forçada;
     - Reprodução visual satisfatória e nenhuma perda de desempenho percebida pelo operador.
  2. Manter a disciplina de proveniência: não atribuir essa captura ao agente, não extrapolar para a meta de 600 s com simulador em execução e não declarar concluídos integralmente os critérios futuros de I3–I6 (CA-04, CA-05 dinâmico, Quality Analyzer, dashboard).

---

## Melhorias opcionais (LOW)

### I2-05 (LOW — Idempotência em caso extremo): Memorizar falha de `SIGKILL` não confirmado em `VideoRecorder.stop()`

- **Arquivo e linhas:** `src/neuropilot_local/recorder.py` (linhas 167–195).
- **Problema:** Quando `SIGKILL` dá timeout, `self._result` continua `None`; uma segunda chamada direta a `recorder.stop()` repete INT→TERM→KILL (mais 9,5 s).
- **Ajuste sugerido:** Guardar `self._stop_error: NeuroPilotError | None = None` ao lançar erro pós-`SIGKILL` e relançar imediatamente em chamadas subsequentes a `stop()`, com teste unitário em `tests/test_recording.py`.

### I2-06 (LOW — Cobertura adicional de testes e ordem de validação na CLI)

- **Arquivos e linhas:** `tests/test_recording.py`, `src/neuropilot_local/cli.py` (linhas 49–51), `src/neuropilot_local/session.py` (linha 127).
- **Ajustes sugeridos:**
  1. Em `cli.py:49-51`, validar `validate_capture_config(config)` antes de imprimir `"Gravação autorizada da região ..."` em `stderr`, evitando exibir essa mensagem quando `--duration 86401` ou outros limites de captura são rejeitados.
  2. Adicionar testes em `tests/test_recording.py` para:
     - liberação de `recording_lock` após exceção dentro de `SessionManager.record()`;
     - código de saída `130` na CLI `record` em `KeyboardInterrupt` fora de `_capture()`;
     - `--duration` inválido na CLI (`0`, `-5`, `nan`, `86401`) e estado `interrupted` retornando código `1` na CLI.
  3. Opcionalmente, só incluir `"video": "recording.mkv"` em `data["artifacts"]` quando o arquivo existir ou após o spawn bem-sucedido (evitando referência a vídeo inexistente em falha de spawn).

---

## Validação esperada após as correções

Executar no sandbox (sem instalar dependências, sem capturar tela e sem criar commits) e registrar os resultados em `docs/DEVELOPMENT_LOG.md`:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -p no:cacheprovider
git diff --exit-code dcb6795 -- requirements.txt .gitignore pytest.ini configs/i1.example.json tests/conftest.py tests/test_cli.py tests/test_config.py tests/test_storage.py tests/test_hardening.py tests/test_r01.py
git diff --check dcb6795
```
