Planejamento Técnico — Incremento I4b: Report Builder 
  Estado: proposta técnica para revisão e aprovação humana (nenhum código, teste ou documento foi
  alterado).
  Baseline oficial: commit 49110fac82279043c294b74bd729c46617c1c5a7 (main, igual a origin/main, versão
  0.4.0, 554 testes aprovados com -W error, auditoria final do I4a/I4a.1 APPROVED).
  ──────
  1. Objetivo e fronteiras de escopo
  Implementar o Report Builder (src/neuropilot_local/report.py + comando report na CLI) como uma camada
  genérica, offline, somente leitura das origens e determinística que consolida em report.json (fonte
  canônica) e report.md (derivado exclusivamente do JSON estruturado) as evidências já persistidas de uma
  sessão:

  • Consolida, não reexecuta: nunca invoca ffmpeg, ffprobe, nvidia-smi, psutil, mss, shutil.disk_usage,
  rede ou leitura de recording.mkv.
  • Sem vereditos experimentais CA-*: experimental_evaluation permanece estritamente "not_evaluated".
  • Reprodução fiel com proveniência: reproduz os vereditos existentes em quality.json (integrity,
  completeness, conformance, reproducibility) identificando explicitamente sua origem (quality.json,
  schema_version, analysis_digest), sem reinterpretá-los como aprovação experimental.
  • Restrições permanentes preservadas: sem controle autônomo, sem eventos de controle, sem treinamento,
  sem banco de dados, sem novas dependências externas, sem acesso a data/sessions/, configs/local/,
  credenciais ou gravações privadas.
  ──────
  2. Arquitetura proposta
  Espelhando a separação adotada no I4a (quality.py), o módulo src/neuropilot_local/report.py terá três
  camadas puras/desacopladas:
  1. Leitores validados e confinados (somente leitura):
      • manifest.json: reutiliza SessionStorage(root).read(session_id) (validação de UUID v4, raiz,
      confinamento de artefatos, rejeição de links simbólicos e esquemas v1/v2/v3).
      • quality.json: leitor dedicado com O_RDONLY | O_NOFOLLOW | O_CLOEXEC, checagem S_ISREG, limite de
      tamanho (64 MiB), parser estrito (json_io.read_json), verificação de esquema (1), kind e integridade
      do próprio analysis_digest.
      • resources.jsonl: leitor em streaming linha a linha com O_RDONLY | O_NOFOLLOW | O_CLOEXEC, checagem
      S_ISREG, limites de tamanho total (128 MiB), número máximo de linhas (200.000) e tamanho máximo por
      linha (1 MiB), parsing JSON estrito por linha (sem chaves duplicadas, sem NaN/Infinity).
  2. Núcleo determinístico puro:
      • build_report(...) -> dict[str, Any]: consolida os dados validados, verifica consistência cruzada
      entre fontes, calcula estatísticas descritivas de recursos em aritmética exata (Fraction,
      reutilizando describe/percentile de quality.py), gera o bloco determinístico report e seu
      report_digest (sha256: canônico).
      • render_markdown(report_doc: dict[str, Any]) -> str: função pura que deriva report.md
      exclusivamente a partir da estrutura de report.json (sem recalcular regras de negócio, métricas ou
      consistências).
      • verify_report_pair(session_dir: Path) -> dict[str, Any]: verifica a integridade e coerência entre
      report.json e report.md em disco.
  3. Envoltório de sessão e persistência:
      • report_session(root, session_id, *, replace=False, options=ReportOptions()) -> dict[str, Any]:
      coordena recording_lock(storage.root), leitura das fontes, política de substituição, preservação de
      relatório anterior válido e persistência atômica individual de ambos os arquivos.
  ──────
  3. Contratos de entrada
  3.1 manifest.json (v1, v2 e v3)
   Versão                                   │ Comportamento no Report Builder
  ──────────────────────────────────────────┼─────────────────────────────────────────────────────────────
   v1 (created, administrativo)             │ Aceito com proveniência explícita; recording, monitoring,
                                            │ quality e resources reportados como ausentes (null +
                                            │ motivo); limites configurados de armazenamento expostos em
                                            │ storage.configured.
   v2 (gravação sem monitoramento)          │ Aceito se encerrado (completed, failed, interrupted);
                                            │ recusa estados ativos/incompletos (created, recording,
                                            │ stopping). monitoring/resources reportados como ausentes
                                            │ por versão de esquema; quality.json consolidado se
                                            │ presente.
   v3 (gravação monitorada)                 │ Aceito se encerrado (completed, failed, interrupted);
                                            │ recusa created, recording, stopping. Consolida recording,
                                            │ monitoring (preflight_free_bytes, resources, storage_guard,
                                            │ budget), quality.json e resources.jsonl.
   Versão desconhecida / inválido / ausente │ Recusado por SessionStorage.read() com ValidationError
                                            │ (código de saída 1), preservando o arquivo intocado.
  3.2 quality.json (schema 1)
  • Localizado em session_dir / "quality.json" (fora de manifest.artifacts, preservando a imutabilidade do
  manifesto final).
  • Estados possíveis em artifacts.quality.status:
      • present_valid: JSON válido, schema_version == 1, kind == "neuropilot.video_quality",
      analysis_digest(analysis) == analysis_digest, e context coerente com o manifesto.
      • absent: arquivo inexistente na pasta da sessão (não é erro; quality fica null com motivo em
      missing_information).
      • unknown_schema: schema_version != 1 ou kind inesperado (registrado sem tentar interpretar campos).
      • invalid: vazio, JSON malformado, estrutura incompleta ou ilegível.
      • digest_mismatch: analysis_digest armazenado diverge do recalculado sobre analysis (sinalizado em
      inconsistencies; dados não promovidos como válidos).
      • inconsistent: válido em si, mas diverge do manifesto (context.session_id, manifest_schema_version,
      state, stop_reason ou video_artifact incompatíveis com manifest.json) → sinalizado explicitamente em
      inconsistencies.
  • Segurança/limites: link simbólico ou arquivo não regular (diretório/FIFO) ou tamanho >
  max_quality_bytes (64 MiB) geram recusa/erro explícito de segurança ou limite.
  3.3 resources.jsonl (schema 1)
  • Caminho obtido de manifest["artifacts"].get("resources") (já confinado à pasta da sessão por
  SessionStorage._check_location). Se manifest for v3 e referenciar resources.jsonl, mas o arquivo não
  existir no disco → artifacts.resources.status = "missing_referenced" + entrada em inconsistencies. Se
  não houver referência no manifesto mas resources.jsonl existir solto na pasta → registrar
  advertência/inconsistência sem ignorar silenciosamente.
  • Validação estrutural linha a linha:
      • Linha 1 esperada: kind == "header", schema_version == 1; confere header.session_id == manifest.
      session_id. Se schema_version != 1 → unknown_schema.
      • Corpo: kind == "sample", schema_version == 1, trigger ∈ {"tick", "final"}, seq inteiro
      estritamente crescente e contínuo (1, 2, ...), metrics objeto, unavailable objeto, errors lista.
      Qualquer lacuna/duplicação de seq, valor não finito ou linha truncada/malformada é registrada com
      número da linha em inconsistencies.
      • Linha final opcional: kind == "summary", schema_version == 1. Se manifest.monitoring.resources.
      status == "complete" e o summary estiver ausente (ou houver registros após summary) →
      inconsistencies. Se status == "incomplete", a ausência de summary é coerente e registrada em
      warnings_and_limitations.
  • Verificações de consistência cruzada (resources.jsonl ↔ manifest.json):
      • Comparar todos os campos comuns entre a linha summary do JSONL e manifest.monitoring.resources
      (status, samples/written_samples, expected_samples, attempted_samples, missed,
      coverage/temporal_coverage, valid_samples_by_metric, availability_by_metric,
      effective_coverage_by_metric, collector_errors, error).
      • Conferir se a contagem efetiva de linhas trigger == "tick" coincide com written_samples, se a
      contagem de trigger == "final" coincide com summary.final_samples e se a contagem efetiva de valores
      numéricos não nulos por métrica nos ticks coincide com valid_samples_by_metric.
      • Conferir header.session_id == manifest.session_id e header.interval_s == manifest.configuration.
      resources.sample_interval_seconds.
  • Estatísticas descritivas (somente trigger == "tick"):
      • Para cada métrica numérica observada: unit (de header.units), valid_samples, missing_samples,
      unavailable_reasons (mapa motivo → contagem), availability (valid / written, null se written == 0),
      effective_coverage (valid / expected, null se expected in (None, 0)), e stats (n, min, p5, p50, p95,
      p99, max, mean, stdev em Fraction via interpolação linear; null quando valid_samples == 0, nunca
      zero).
      • Separação obrigatória de grupos: host_global (cpu.global.*, mem.global.*, gpu<N>.*, disk.*),
      neuropilot_tree (cpu.tree.*, mem.tree.*, cpu.ffmpeg.*, mem.ffmpeg.*) e video_growth (video.
      size_bytes). Amostra trigger == "final" reportada em bloco separado (final_sample), sem distorcer os
      percentis periódicos.
  3.4 Limites de leitura e segurança de caminhos
  • Todos os caminhos passam por path_argument, normalize_root e reject_symlinks (rejeitando links
  simbólicos inclusive pendentes e ancestrais não diretórios).
  • Leituras de quality.json, resources.jsonl e relatórios anteriores usam os.open(..., os.O_RDONLY | os.
  O_NOFOLLOW | os.O_CLOEXEC) + stat.S_ISREG(os.fstat(fd).st_mode).
  • ReportOptions (dataclass imutável com validação em __post_init__, nos moldes de QualityDeps):
      • max_quality_bytes: int = 64 * MiB
      • max_resources_bytes: int = 128 * MiB
      • max_resources_lines: int = 200_000
      • max_line_bytes: int = 1 * MiB
      • max_previous_report_bytes: int = 64 * MiB
  ──────
  4. Contratos de saída (report.json e report.md)
  4.1 Schema versionado de report.json (schema_version = 1)
  Separação estrita entre conteúdo determinístico (report + report_digest) e metadados variáveis de
  execução (execution):
    {
      "schema_version": 1,
      "kind": "neuropilot.session_report",
      "report": {
        "report_id": "<session_id>",
        "session": {
          "session_id": "<uuid-v4>",
          "manifest_schema_version": 3,
          "state": "completed",
          "created_at": "2026-12-10T00:00:00Z",
          "configuration": { "...": "configuração efetiva SEM caminho absoluto sessions_root" },
          "versions": { "application": "...", "python": "...", "ffmpeg": "...", "ffprobe": "...",
          "git_revision": null },
          "recording": { "...": "resumo do bloco recording do manifesto, ou null em v1" }
        },
        "provenance": {
          "manifest": { "file": "manifest.json", "schema_version": 3, "size_bytes": 1234, "sha256": "...",
          "sha256_role": "..." },
          "quality": { "file": "quality.json", "schema_version": 1, "size_bytes": 5678, "sha256": "...",
          "origin_digest": "sha256:..." },
          "resources": { "file": "resources.jsonl", "schema_version": 1, "size_bytes": 9012, "sha256":
          "...", "records_read": 32 }
        },
        "artifacts": {
          "manifest": { "status": "present_valid", "reason": null },
          "quality": { "status": "present_valid | absent | invalid | unknown_schema | digest_mismatch |
          inconsistent", "reason": null },
          "resources": { "status": "present_valid | absent | missing_referenced | invalid | unknown_schema
          | incomplete | inconsistent", "reason": null }
        },
        "quality": {
          "origin": { "file": "quality.json", "schema_version": 1, "analysis_digest": "sha256:...",
          "reproduced_without_reinterpretation": true },
          "checks": { "integrity": {}, "completeness": {}, "conformance": {}, "reproducibility": {} },
          "summary": { "source": {}, "container": {}, "video_stream": {}, "packets": {}, "decode": {},
          "presentation": {}, "temporal": {}, "tools": {} }
        },
        "resources": {
          "origin": { "manifest_monitoring": true, "jsonl_file": "resources.jsonl",
          "jsonl_schema_version": 1 },
          "sampling": { "status": "complete", "interval_seconds": 1.0, "expected_samples": 30,
          "attempted_samples": 29, "written_samples": 29, "final_samples": 1, "missed": 0,
          "temporal_coverage": 0.966667, "collector_errors": 0, "errors_by_source": {}, "error": null },
          "host": { "logical_cpus": 16, "host_unavailable": null },
          "gpu": { "fields": [], "unsupported_fields": [], "unavailable_reason": null, "returncode": 0,
          "start_error": null, "stop_error": null },
          "metrics": { "host_global": {}, "neuropilot_tree": {}, "video_growth": {} },
          "final_sample": { "present": true, "seq": 30, "elapsed_s": 29.4, "unavailable": {}, "errors": []
          }
        },
        "storage": {
          "configured": { "min_free_bytes": 0, "reserve_bytes": 0, "video_budget_bytes": 0 },
          "observed": { "preflight_free_bytes": null, "storage_guard": null, "budget": null }
        },
        "missing_information": [
          { "area": "quality | resources | storage | recording", "field": "...", "reason": "..." }
        ],
        "inconsistencies": [
          { "code": "...", "sources": ["manifest.json", "resources.jsonl"], "detail": "..." }
        ],
        "warnings_and_limitations": [
          "Este relatório consolida evidências previamente persistidas e não executa nova decodificação ou
          medição.",
          "Avaliação experimental de critérios CA-01 a CA-09 não é realizada pelo Report Builder
          (experimental_evaluation = 'not_evaluated')."
        ],
        "experimental_evaluation": "not_evaluated"
      },
      "report_digest": "sha256:...",
      "execution": {
        "generator_version": "0.5.0",
        "python": "3.12.3",
        "started_at": "2026-12-10T00:00:00Z",
        "finished_at": "2026-12-10T00:00:00Z",
        "elapsed_seconds": 0.012,
        "limits": {
          "max_quality_bytes": 67108864,
          "max_resources_bytes": 134217728,
          "max_resources_lines": 200000,
          "max_line_bytes": 1048576,
          "max_previous_report_bytes": 67108864
        },
        "outputs": {
          "json_file": "report.json",
          "markdown_file": "report.md",
          "markdown_sha256": "sha256:..."
        },
        "previous_report": {
          "present": false,
          "valid": null,
          "previous_digest": null,
          "identical_to_previous": null
        }
      }
    }
  Regras invariantes do schema:
  • Privacidade (CA-08): configuration.sessions_root (caminho absoluto do host) é omitido de report.json e
  report.md; nenhum caminho absoluto da máquina pode aparecer em nenhum dos dois arquivos.
  • Sem conversão de ausência em zero: campos ausentes permanecem null e recebem entrada correspondente em
  missing_information.
  • Sem promoção de inconclusive: nenhum status inconclusive vindo de quality.json ou de ausência de
  artefatos é convertido em passed.
  • Determinismo: report_digest depende exclusivamente de report["report"] serializado em JSON canônico
  (sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).

  4.2 report.md derivado do JSON canônico

  • render_markdown(report_doc) lê apenas report_doc["schema_version"], report_doc["kind"],
  report_doc["report"] e report_doc["report_digest"] (nunca execution!), tornando o conteúdo de report.md
  100% determinístico para as mesmas fontes.
  • Estrutura legível em seções fixas:
      1. Cabeçalho com session_id, schema_version, report_digest, experimental_evaluation: not_evaluated e
      marcador técnico verificável (<!-- neuropilot-report-meta: schema=1 session=<uuid> digest=sha256:...
      -->).
      2. Proveniência e disponibilidade dos artefatos (manifest.json, quality.json, resources.jsonl).
      3. Resumo da sessão e gravação.
      4. Resultados de integridade técnica reproduzidos de quality.json (com aviso explícito de origem e
      não equivalência a aprovação CA-*).
      5. Resumo descritivo de recursos computacionais (separando máquina global vs árvore NeuroPilot vs
      GPU, com unidades, n, min, p50, p95, max, disponibilidade e motivos de indisponibilidade).
      6. Armazenamento (configuração, preflight, guarda e orçamento).
      7. Informações ausentes, inconsistências identificadas e advertências/limitações.
  ──────
  5. Persistência, segurança, concorrência e consistência entre report.json e report.md
  5.1 Preservação das origens e concorrência
  • manifest.json, quality.json, resources.jsonl e recording.mkv nunca são alterados (nenhuma referência a
  report.json/report.md é gravada no manifesto).
  • Aquisição da trava recording_lock(storage.root): impede gerar relatório enquanto há gravação, análise
  de qualidade ou outro gerador de relatório na mesma raiz. Apenas BlockingIOError é traduzido para "Raiz
  de sessões ocupada..."; erros de segurança (ValidationError em symlink no lock) propagam intactos
  (padrão I4A-05).
  • Verificação de existência sob o lock (e antes do lock para falha rápida): sem --replace, a existência
  de qualquer um dos dois arquivos (report.json ou report.md) recusa a operação ("Já existe relatório
  (report.json/report.md); use --replace para substituir."), impedindo sobrescrever silenciosamente um par
  anterior ou um estado parcial órfão.
  • Links simbólicos e arquivos não regulares em report.json e report.md são rejeitados antes da leitura
  do relatório anterior e novamente imediatamente antes da substituição atômica.
  5.2 Escrita atômica individual e estratégia para a ausência de transação conjunta
  Como POSIX os.replace garante atomicidade individual por arquivo, mas não transação atômica conjunta
  entre report.json e report.md, o protocolo de escrita e verificação será:
  1. Preparação dupla antes de qualquer os.replace:
      • Serializar report.json, renderizar report.md, calcular markdown_sha256 e inseri-lo em execution.
      outputs.markdown_sha256.
      • Criar ambos os temporários no diretório da sessão (.report-json-*.tmp e .report-md-*.tmp),
      escrever, flush e os.fsync() em ambos (reutilizando o padrão de atomic_write_json com limpeza
      garantida de ambos os temporários em except BaseException).
      • Se qualquer erro ocorrer até aqui (serialização, espaço em disco, permissão, KeyboardInterrupt),
      nenhum os.replace foi executado e os arquivos anteriores (report.json e report.md) permanecem 100%
      intactos.
  2. Ordem de substituição controlada:
      • Substituir primeiro report.md (os.replace(tmp_md, target_md)) e em seguida report.json (os.
      replace(tmp_json, target_json)).
      • Se o segundo os.replace falhar:
          • Quando não existia report.md anterior, tentar limpeza best-effort de target_md e relançar o
          erro original com nota diagnóstica.
          • Quando existia um report.json anterior válido, a fonte canônica (report.json) permanece
          intacta na versão anterior e a exceção informa explicitamente que report.md pode estar
          dessincronizado e requer reexecução com --replace.
  3. Detecção determinística de inconsistência (verify_report_pair(session_dir)):
      • Detecta e classifica explicitamente os 5 estados possíveis do par em disco:
          • consistent: ambos presentes e regulares (não symlink), report.json válido com report_digest
          coerente, marcador report_digest em report.md idêntico a report.json["report_digest"],
          sha256(report.md) == report.json["execution"]["outputs"]["markdown_sha256"] e
          render_markdown(report.json) == report.md.
          • missing_markdown: report.json existe, report.md ausente.
          • missing_json: report.md existe, report.json ausente (órfão).
          • invalid_json: report.json ilegível, schema desconhecido ou inconsistente com o próprio
          report_digest.
          • markdown_mismatch: report.md diverge do report_digest, do markdown_sha256 registrado ou do
          Markdown re-renderizado a partir de report.json (cobre tanto falha entre os dois os.replace
          quanto edição manual/corrupção posterior de report.md).
  4. Preservação de relatório anterior válido em --replace:
      • Se a leitura/validação de entrada falhar por violação de limite (max_quality_bytes,
      max_resources_bytes, max_resources_lines, max_line_bytes), erro de permissão/I/O ou falha na escrita
      dos temporários, nenhum arquivo existente é substituído e o par anterior válido permanece preservado.
  ──────
  6. Interface CLI

  6.1 Comando e argumentos
    PYTHONPATH=src neuropilot/bin/python -m neuropilot_local report \
      --root <caminho_raiz_sessoes> <session_id> [--replace]
  • Argumentos obrigatórios:
      • --root: caminho da raiz de sessões (validado contra vazio, apenas espaços, NUL, links simbólicos e
      ancestrais inválidos).
      • session_id: identificador UUID v4 canônico da sessão.
  • Argumentos opcionais:
      • --replace: autoriza explicitamente substituir report.json e report.md existentes (comparando o
      novo report_digest com o anterior em execution.previous_report).
  • Texto de ajuda (report --help): documenta que o comando consolida offline manifest.json, quality.json
  e resources.jsonl sem modificá-los, grava report.json e report.md, mantém
  experimental_evaluation="not_evaluated" e lista explicitamente os códigos de saída (0, 1, 2, 130).

  6.2 Saída padrão, diagnóstico e códigos de saída

  • stdout: objeto JSON compacto (ensure_ascii=True, indent=2, allow_nan=False):
    {
      "session_id": "<uuid>",
      "report_files": ["report.json", "report.md"],
      "report_digest": "sha256:...",
      "artifacts": {
        "manifest": "present_valid",
        "quality": "present_valid",
        "resources": "present_valid"
      },
      "inconsistencies_count": 0,
      "experimental_evaluation": "not_evaluated"
    }
  • stderr: avisos operacionais (ex.: artefatos ausentes/inconsistentes registrados no relatório) e
  mensagens de erro (Erro: ...), sempre com inicial maiúscula e ponto final.
  • Códigos de saída:
      • 0: report.json e report.md gravados com sucesso (independentemente de artefatos opcionais ausentes
      ou inconsistências documentadas no relatório).
      • 1: erro ou recusa (argumento inválido, manifesto ausente/inválido/v-desconhecido, sessão não
      encerrada, lock ocupado, relatório existente sem --replace, link simbólico/não regular, limite de
      leitura excedido, erro de escrita).
      • 2: erro de sintaxe da CLI (argparse).
      • 130: KeyboardInterrupt, com mensagem própria em stderr ("Geração de relatório cancelada pelo
      operador; nenhum relatório parcial foi gravado.").
  ──────
  7. Estratégia de testes (RED → GREEN → REFACTOR)
  Todos os testes em tests/test_report.py usarão exclusivamente fixtures e arquivos sintéticos em
  tmp_path, com barreiras autouse bloqueando subprocess.run, shutil.which, shutil.disk_usage,
  mss/mss.exception e psutil (falhando com AssertionError), preservando integralmente os 554 testes
  existentes:
  1. Contratos de entrada e compatibilidade:
      • Manifesto v1 (created), v2 (completed, failed, interrupted) e v3 (completed, failed, interrupted,
      parada user/storage/guard_unavailable).
      • Recusa de sessões v2/v3 ativas ou não encerradas (created, recording, stopping) e de manifestos
      com versão desconhecida ou corrompidos.
      • quality.json: válido, ausente, vazio, JSON malformado, schema_version desconhecida,
      digest_mismatch, divergência de session_id/state/video_artifact com o manifesto.
      • resources.jsonl: completo, incomplete sem summary, ausente quando referenciado no manifesto, vazio,
      linha truncada/malformada, schema_version desconhecida, seq não contínuo, session_id divergente,
      contadores/métricas divergentes entre summary e manifest.monitoring.resources.
  2. Semântica analítica e ausência de falsos positivos:
      • experimental_evaluation == "not_evaluated" em 100% dos cenários (sem julgar CA-01 a CA-09).
      • Reprodução fiel dos vereditos de quality.json (passed, failed, inconclusive) com proveniência
      explícita e sem promover inconclusive a passed.
      • Estatísticas descritivas exatas (Fraction, min/p5/p50/p95/p99/max/mean/stdev) sobre trigger ==
      "tick" separadas de trigger == "final", separando host_global de neuropilot_tree, mantendo métricas
      com 0 amostras válidas como null (nunca 0) e preservando motivos em unavailable_reasons.
  3. Determinismo, privacidade e derivação do Markdown:
      • Execuções repetidas nas mesmas origens produzem exatamente o mesmo report_digest e exatamente os
      mesmos bytes de report.md (independente de execution.started_at/elapsed_seconds).
      • Nenhum caminho absoluto (tmp_path / sessions_root) aparece em report.json ou report.md.
      • render_markdown(report.json) é pura e idempotente; alterações nos dados de report.json refletem
      diretamente no Markdown.
  4. Persistência, segurança, concorrência e consistência dual:
      • Origens (manifest.json, quality.json, resources.jsonl, recording.mkv) idênticas byte a byte antes
      e depois.
      • Proteção contra sobrescrita sem --replace (inclusive quando só um dos arquivos existe),
      substituição com --replace registrando previous_report.
      • Falha na escrita do 1º ou 2º temporário preserva ambos os arquivos anteriores sem deixar .tmp.
      • Simulação de falha entre o 1º e o 2º os.replace e detecção completa por verify_report_pair() nos 5
      estados (consistent, missing_markdown, missing_json, invalid_json, markdown_mismatch).
      • Links simbólicos em quality.json, resources.jsonl, report.json, report.md e .recording.lock
      (propagando ValidationError, nunca mascarado como concorrência); arquivos não regulares recusados.
      • Limites de leitura (max_quality_bytes, max_resources_bytes, max_resources_lines, max_line_bytes)
      recusando entradas abusivas antes de alocar memória irrestrita e preservando relatório anterior
      válido.
      • Lock ativo (recording_lock) recusa execução; CLI report cobrindo códigos 0, 1, 2 e 130.
  ──────
  8. Arquivos previstos no escopo do I4b
  • Criar: src/neuropilot_local/report.py, tests/test_report.py.
  • Modificar: src/neuropilot_local/cli.py (subcomando report + ramo KeyboardInterrupt),
  src/neuropilot_local/__init__.py (versão 0.5.0), README.md, ROADMAP.md, AGENTS.md, docs/ARCHITECTURE.md,
  docs/REQUIREMENTS.md, docs/DEVELOPMENT_LOG.md.
  • Não modificar: recorder.py, session.py, resources.py, manifest.py, quality.py, storage.py, paths.py,
  json_io.py, config.py, errors.py, todos os testes anteriores (554 casos),
  scripts/i4a_synthetic_validation.py, requirements.txt, .gitignore, pytest.ini, configs/i1.example.json,
  relatórios de auditoria anteriores, tests/output/test_nvenc.mp4 e diretórios vazios src/controller/ e
  src/dataset/.
  ──────
  9. Limitações conhecidas e dívidas técnicas fora do I4b
  • Sem avaliação de CA-*: a avaliação formal de CA-01 a CA-09 permanece fora do I4b (e fora do escopo
  automático até protocolo experimental aprovado no I6).
  • Sem transação atômica conjunta no filesystem: mitigada por dupla preparação+fsync, substituição
  ordenada (report.md → report.json) e verificação determinística verify_report_pair(), mas sujeita às
  garantias usuais de um filesystem POSIX local (sem fsync de diretório ou proteção absoluta contra perda
  de energia).
  • Sem acesso a dados reais pelo agente: desenvolvimento e testes apenas em tmp_path sintético; eventual
  geração sobre sessões reais dependerá de autorização explícita posterior.
  • Dívidas técnicas preservadas: consolidação global de barreiras em tests/conftest.py, recuperação
  explícita de sessões presas, streaming de framemd5, dashboard/player (I5) e experimento de 600 s (I6).
  ──────
  10. Decisões abertas para aprovação humana (D1–D8)

  Antes de autorizar a implementação do I4b, confirme ou ajuste as propostas abaixo:

  1. D1 — Sessões v1 e created: aceitar manifest.json v1 (created) (consolidando configuração/limites e
  marcando gravação/qualidade/recursos como ausentes) e recusar sessões v2/v3 ainda não encerradas
  (created, recording, stopping)?
  2. D2 — Artefatos opcionais corrompidos (quality.json/resources.jsonl): gerar report.json/report.md
  (código 0) registrando explicitamente o estado invalid/unknown_schema/digest_mismatch e as
  inconsistências, exceto em violação de segurança (symlink/não regular) ou limite de tamanho/linhas
  excedido (código 1, sem sobrescrever)?
  3. D3 — Preservação de relatório anterior válido em --replace: abortar preservando o par anterior válido
  em erro de I/O, limite excedido ou falha de segurança?
  4. D4 — Ordem de substituição dual: preparar e fsyncar ambos os temporários primeiro, substituir report.
  md e por último report.json (preservando a fonte canônica anterior se o segundo os.replace falhar) +
  fornecer verify_report_pair() para detecção de divergência entre os dois arquivos?
  5. D5 — Sanitização de privacidade (CA-08): omitir configuration.sessions_root (caminho absoluto) de
  report.json e report.md, mantendo todos os demais parâmetros efetivos?
  6. D6 — Estatísticas de resources.jsonl: calcular min/p5/p50/p95/p99/max/mean/stdev (interpolação linear
  em Fraction) exclusivamente sobre amostras periódicas (trigger == "tick"), reportando trigger == "final"
  em bloco separado?
  7. D7 — Versão e reaproveitamento: elevar versão local para 0.5.0 e reutilizar
  describe/percentile/analysis_digest de quality.py (sem modificar quality.py, manifest.py, resources.py,
  recorder.py ou session.py)?
  8. D8 — Validação exclusivamente sintética no I4b: desenvolver e testar somente com fixtures/arquivos
  sintéticos em tmp_path, mantendo análise de sessões reais e I5/I6 não autorizados?

  Aguardando sua revisão e decisões para eventual autorização do incremento I4b.