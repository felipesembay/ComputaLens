# NeuroPilot — Relatório de Auditoria e Correções do Incremento I3

- **Parecer da auditoria:** `APPROVED WITH MINOR CHANGES`
- **Data:** 2026-12-10
- **Base comparada:** Commit `fe3f13b` (encerramento de I2/I2.1) → árvore de trabalho do I3.
- **Suíte observada na auditoria:** 347 testes aprovados com `-W error` (259 anteriores preservados intactos + 88 novos em `tests/test_resources.py` e `tests/test_monitoring_lifecycle.py`), zero falhas, zero ignorados.
- **Objetivo deste documento:** Preservar os achados da auditoria independente do I3 (0 CRITICAL, 0 HIGH, 3 MEDIUM, 5 LOW) para orientar as correções pontuais do incremento I3.1.

## Regras e escopo para aplicação das correções (I3.1)

- Tratar exclusivamente os oito achados abaixo (`I3-01` a `I3-08`) no escopo do I3 (`src/neuropilot_local/`, `tests/test_resources.py`, `tests/test_monitoring_lifecycle.py` e documentação correspondente).
- Preservar integralmente os arquivos protegidos desde `fe3f13b`: `requirements.txt`, `.gitignore`, `pytest.ini`, `configs/i1.example.json`, `tests/conftest.py`, `tests/test_cli.py`, `tests/test_config.py`, `tests/test_storage.py`, `tests/test_hardening.py`, `tests/test_r01.py`, `tests/test_recording.py`, `docs/I1_REVIEW_FIXES.md`, `docs/I2_REVIEW_FIXES.md`, `tests/output/test_nvenc.mp4` e os diretórios vazios `src/controller/` e `src/dataset/`.
- Não iniciar I4, não implementar recuperação explícita de sessões, não executar `nvidia-smi`/psutil/X11/capturas reais, não instalar dependências e não criar commits sem autorização explícita.

---

## Achados obrigatórios antes do encerramento (MEDIUM)

### I3-01 (MEDIUM — Defeito comprovado de resiliência): `join()` em thread não iniciada derruba `_stop_monitoring()` dentro do `finally`

- **Arquivos e linhas:**
  - `src/neuropilot_local/resources.py` (`GpuStream.stop`, `ResourceMonitor.stop`, `StorageGuard.stop`)
  - `src/neuropilot_local/session.py` (`SessionManager._start_monitoring`)
- **Problema comprovado:**
  - Ao contrário de `VideoRecorder.diagnostic()`, os três métodos `stop()` chamam `thread.join(...)` verificando apenas `thread is not None`, sem conferir `thread.ident is not None`.
  - Se `Thread.start()` falhar em `GpuStream`, `GpuStream.stop()` levanta `RuntimeError: cannot join thread before it is started`, violando a garantia de que falhas de telemetria nunca derrubam a gravação.
  - Se `Thread.start()` falhar em `StorageGuard`, `SessionManager._start_monitoring()` já atribuiu `self.guard`, e `_capture()` chama `_stop_monitoring()` → `self.guard.stop()` dentro do `finally`, levantando `RuntimeError` não tratada antes de `_finalize()` e deixando o manifesto preso em `state = "created"`.
- **Correção solicitada:** verificar `thread is not None and thread.ident is not None` antes de `join()` nos três pontos, com testes de regressão.

### I3-02 (MEDIUM — Defeito comprovado de contabilidade JSONL): Falha de `JsonlWriter.write()` continua incrementando `seq`/`samples` e reporta `coverage=1.0` e `status="partial"` com zero amostras gravadas

- **Arquivos e linhas:** `src/neuropilot_local/resources.py` (`ResourceMonitor.sample`, `run_schedule`, `stop`).
- **Problema comprovado:**
  - `sample()` incrementa `self.seq` antes de chamar `self.writer.write(record)` e ignora o retorno `False`; `run_schedule()` incrementa `self.tick_samples` incondicionalmente.
  - Quando a escrita falha logo após o cabeçalho (`resources.jsonl` com 1 linha no disco e zero amostras persistidas), `stop()` ainda reporta `status="partial"`, `samples=3`, `expected_samples=3`, `coverage=1.0`.
- **Correção solicitada:** distinguir tentativas de coleta (`attempted_samples`) de amostras efetivamente escritas (`written_samples`), atualizar `samples`/cobertura apenas para amostras efetivamente escritas e marcar `status="failed"` quando nenhuma amostra for escrita diante de erro do writer.

### I3-03 (MEDIUM — Qualidade da telemetria): Cobertura amostral não distingue cobertura temporal de registros da disponibilidade das métricas, e ausência de `psutil`/GPU desaparece do manifesto

- **Arquivos e linhas:**
  - `src/neuropilot_local/resources.py` (`ResourceMonitor._start_collectors`, `sample`, `stop`)
  - `src/neuropilot_local/manifest.py` (`new_manifest`, `validate_monitoring`)
- **Problema comprovado:**
  - Quando `HostCollector` falha na inicialização e a GPU está indisponível, zero métricas de CPU, RAM ou GPU são coletadas, mas `manifest.monitoring.resources` reporta `status="complete"`, `coverage=1.0`, `collector_errors=0`, `error=None`.
- **Correção solicitada:** distinguir explicitamente amostras esperadas, tentativas de coleta, amostras efetivamente escritas, amostras perdidas, amostras válidas por métrica, cobertura temporal (`escritas / esperadas`), disponibilidade por métrica (`válidas / escritas`) e cobertura efetiva por métrica (`válidas / esperadas`), com denominadores iguais a zero resultando em `null` e documentação distinguindo escrita bem-sucedida de garantia de durabilidade.

---

## Melhorias opcionais autorizadas para I3.1 (LOW)

### I3-04 (LOW): Exceção inesperada em `StorageGuard._run()` deixa `degraded=False` e atualiza `last_error` sem lock

- **Arquivo:** `src/neuropilot_local/resources.py` (`StorageGuard._run`, `start`, `stop`).
- **Ajuste:** proteger atualizações de diagnóstico/estado com `self._lock` e incrementar `self.failed_checks` no tratamento de exceção da thread, garantindo `degraded=True`.

### I3-05 (LOW): `_finalize()` re-lê `self.guard.trigger` fora do snapshot congelado

- **Arquivo:** `src/neuropilot_local/session.py` (`SessionManager._finalize`).
- **Ajuste:** ler `trigger` do snapshot congelado em `data["monitoring"]["storage_guard"]["trigger"]` (quando v3), eliminando janela de divergência se uma guarda `unresponsive` acordar tardiamente.

### I3-06 (LOW): Consistência documental no `README.md` e redação da CLI para código 3

- **Arquivos:** `README.md`, `src/neuropilot_local/cli.py`.
- **Ajuste:** eliminar contradições entre a seção histórica de I2 e a seção vigente de I3 no `README.md` (v2 vs v3, códigos de saída 0/1/2/3/130) e alinhar a mensagem do código 3 na CLI e no `README.md` para afirmar explicitamente que `experimental_evaluation` permanece `not_evaluated` (sem julgar critérios experimentais na CLI).

### I3-07 (LOW): Endurecimento das barreiras sintéticas em `tests/test_monitoring_lifecycle.py`

- **Arquivo:** `tests/test_monitoring_lifecycle.py` (`forbid_real_sensors`).
- **Ajuste:** incluir stub de `mss.exception` + `mss.mss = forbidden` (para falhar com `AssertionError` em vez de `NeuroPilotError`) e bloquear `shutil.which` (alinhado a `tests/test_resources.py`).

### I3-08 (LOW): Validação estrita de `bool` em `budget.exceeded` e motivo `access_denied` em `HostCollector`

- **Arquivos:** `src/neuropilot_local/manifest.py`, `src/neuropilot_local/resources.py`.
- **Ajuste:** rejeitar inteiros `0`/`1` em `monitoring.budget.exceeded` (`type(...) is bool`) e classificar `psutil.AccessDenied` como `unavailable[...]="access_denied"` em vez de `"process_gone"`.
