# Arquitetura do MVP

## Decisões aprovadas e propostas

**Aprovado pelo usuário:** aplicação local modular para sessões manuais em simuladores esportivos civis; vídeo, catálogo, manifestos JSON versionados, reprodução, análise técnica, recursos, relatórios, CLI e dashboard. Usar FFmpeg e FFprobe; não adotar banco de dados ou serviços distribuídos na primeira versão. Entrada de controle e atuação ficam excluídas.

**Proposto neste documento:** um processo Python de coordenação, subprocessos FFmpeg/FFprobe e armazenamento por sessão no sistema de arquivos. Sem abstração genérica de backend ou barramento de eventos. O dashboard será uma interface local consumindo os mesmos serviços da CLI; framework e eventual dependência ainda não foram escolhidos. Se usar HTTP, escutar somente em loopback, sem CDN, telemetria externa ou exposição automática na rede.

## Componentes e limites propostos

### Fundação I1 efetivamente implementada

O pacote `src/neuropilot_local/` usa somente biblioteca padrão; executa por `PYTHONPATH=src ... -m neuropilot_local`, sem instalação. `config.py` valida JSON e resolve região/raiz; `manifest.py` cria e valida o contrato v1; `storage.py` persiste e cataloga; `cli.py` expõe quatro operações administrativas. `json_io.py`, `paths.py` e `errors.py` compartilham apenas parsing estrito, verificações de caminhos e erros. `__init__.py` define versão local 0.1.0. Python do ambiente existente foi confirmado como 3.12.3, e pytest como 9.2.0.

O JSON de configuração é explícito, sem defaults silenciosos, com `display`, `monitor`, `region`, `video`, `resources`, `storage` e `sessions_root`. Região global é calculada e persistida; uma região global fornecida deve ser consistente. Caminhos relativos são ancorados no arquivo de configuração. Há um exemplo em `configs/i1.example.json`. Display, GPU, sensores, binários e capacidade livre não são consultados.

Manifesto v1 implementado contém exatamente `schema_version`, `session_id` (UUID v4), `created_at` (UTC), `state` (`created`), `configuration` efetiva, `artifacts` (inicialmente vazio) e `versions`. Versões de aplicação e Python são obtidas localmente; FFmpeg, FFprobe e revisão Git ficam nulos porque não foram consultados, sem inferir ausência ou versão instalada. Campos de gravação e transições descritos abaixo continuam propostos para incrementos futuros; a evolução do contrato exigirá decisão explícita de compatibilidade.

Criação reserva diretório UUID por `mkdir` exclusivo e não sobrescreve colisões. Manifesto usa temporário no mesmo diretório, flush/fsync do arquivo e `os.replace`; falhas tentam limpar o temporário e preservam o manifesto anterior. Não há fsync do diretório, garantia de durabilidade em perda de energia, bloqueio entre escritores ou compare-and-swap. Uma falha inicial pode deixar diretório sem manifesto, sinalizado como inválido no catálogo, sem limpeza automática. Em I1.1, `create` inicializa via helper privado; `write_manifest` exige diretório e manifesto existentes, válidos e com raiz compatível. Ausência, corrupção ou versão desconhecida são recusadas, sem reparo implícito. A CLI não expõe atualização.

Schema e localização são validados separadamente, sem validar repetidamente o mesmo manifesto novo. A leitura do registro anterior na atualização é obrigatória e representa uma validação distinta. Temporário já movido com sucesso não recebe `unlink`; se a limpeza após falha também falhar, a exceção original é relançada com nota e warning de logging. Falha de um handler de logging também não pode mascarar a exceção original.

Raiz, diretórios, manifestos e referências rejeitam links simbólicos, inclusive pendentes, e referências de artefatos rejeitam caminhos absolutos/travessia. Referências são confinadas à própria sessão, limite mais restrito que a raiz. O manifesto deve corresponder ao diretório e à raiz autorizada. Essas verificações não eliminam corridas contra um processo hostil que troque caminhos entre validação e acesso; o MVP assume armazenamento local controlado pelo usuário, sem escritores concorrentes. Não há detecção de hard links externos ou suporte automático a relocação de catálogo.

`paths.normalize_root` centraliza a normalização lexical de configuração/armazenamento: valida texto bruto e componentes originais antes de aplicar `abspath`, evitando apagar `link/..` ou `arquivo/..` antes da verificação. Não usa `resolve` para autorizar raiz; Ubuntu/Linux usa uma barra inicial canônica. `Path` por si só não remove `..`. O manifesto deve conter a string absoluta já normalizada; não é reescrito ao ler. Referências de artefatos continuam com verificação de confinamento por `resolve` após rejeitar travessia/links, agora também recusando ancestrais existentes que não sejam diretórios. Artefato final pode ainda não existir.

Argumentos CLI são mantidos como strings até validar vazio, espaços em branco e NUL. Uma `Path` previamente construída com `""` já perdeu essa informação e equivale a `Path(".")`; a API aceita `.` explícito, enquanto rejeita a string vazia original. Espaços nas extremidades de caminhos não vazios são preservados, sem `strip` para modificá-los. Manifestos e stdout usam `ensure_ascii=True`: escapes JSON preservam Unicode e surrogates POSIX sem substituir caracteres. Catálogo não sanitiza nomes com perda de informação. Arquivos regulares diretamente na raiz são ignorados por definição; não são sessões.

Catálogo determinístico por identificador, sem índice: entradas inválidas recebem diagnóstico e não impedem listar as válidas. Leitura não altera bytes/mtime nem migra esquema; o sistema de arquivos pode atualizar atime. CLI administrativa retorna JSON em stdout, erros em stderr; códigos 0 para sucesso, 1 para falha de operação e 2 para sintaxe inválida. Listagem com entradas inválidas retorna 0 com status por entrada. Essa fundação administrativa é ampliada pelo recorte I2 descrito abaixo.

### Implementação I2 — gravação mínima e correções I2.1

Versão local 0.2.0. `recorder.py` contém validação específica da captura, consulta de ferramentas, descoberta de geometria via MSS existente, construção de argv FFmpeg, inspeção básica e classe VideoRecorder. `session.py` coordena lock, persistência, estados e término. A CLI adiciona somente `record`, em primeiro plano, com `--confirm-capture` obrigatório e duração opcional por sessão; os quatro comandos administrativos permanecem disponíveis. Não há daemon, parada por PID, HTTP ou novos pacotes instalados.

**Contrato escolhido:** registros administrativos continuam em v1, com `create` e validações anteriores. Somente novas gravações usam v2, acrescentando o objeto `recording`: `started_at`, `ended_at`, `elapsed_seconds`, `shutdown_seconds`, `stop_reason`, `returncode`, `forced`, `inspection`, `error`. Não se migra ou grava a partir de um v1 implicitamente. Schema desconhecido continua inválido; um v2 precisa de todos os campos e invariantes de estado. Origem UTC e intervalos monotônicos têm papéis distintos. Resultados ausentes são nulos, nunca métricas inventadas.

Session Storage aplica transições `created → recording → stopping → completed` e saídas para `failed`/`interrupted`. Configuração/criação e início já persistido são imutáveis; registros finais v2 também são imutáveis. `completed` exige processo normal (ou SIGINT explícito com rc 0/255), ausência de força/erro e inspeção válida. Esta retorna codec H.264, dimensões, duração e `decode_checked=false`; decode completo e métricas temporais/qualidade permanecem em validação/etapas posteriores. Inspeção do sintético não implica inspeção de captura real.

**Processo e limites:** argv separado, sem shell ou stdin interativo; FFmpeg captura diretamente X11, com origem global explícita, sem áudio/cursor, H.264 NVENC e saída MKV `recording.mkv`. Não se aplica remux em I2; o desenho MKV→MP4 abaixo continua proposta posterior. Preflight verifica versões, executáveis e encoder listado, sem comprovar inicialização de GPU. MSS consulta somente geometria e recusa divergência do índice/configuração antes de capturar; não passa frames pela aplicação.

Restrições locais de integração, aplicadas somente em `record`: display `:N`/`:N.S`, origem não negativa em int32, dimensões de 2 a 16384, FPS inteiro de 1 a 240, duração positiva de até 86400 s. O contrato de configuração de I1 permanece legível; aceitar parâmetro nessa faixa não garante capacidade real de GPU/X11. Não há fallback de encoder automático. Monitorar capacidade/espaço durante gravação pertence a I3; erro de escrita atual provoca falha do subprocesso e preservação do parcial.

Processo filho em sessão própria evita Ctrl+C direto e descontrolado do terminal. O proprietário principal converte Ctrl+C/SIGTERM em solicitação de término, com handlers restaurados. Parada idempotente envia INT, depois TERM/KILL se necessário, aguardando até 5 + 3 + 1,5 s; não repete a tentativa completa se o encerramento não for confirmado. Memória de diagnóstico retém últimos 64 KiB em thread que drena stderr, evitando bloqueio de pipe e logs crescentes. Diagnóstico persistido é UTF-8 limitado. Encerramento normal com arquivo válido não comprova duração/FPS experimental; watchdog/força é interrupção.

`flock` Linux não bloqueante em `.recording.lock` restringe um proprietário por raiz. O arquivo não é removido ao liberar; fica fora do catálogo e sob dados ignorados. Raízes diferentes não compartilham exclusão. Sob lock, sessão ativa/incompleta ou encerramento forçado sem returncode impede novo gravador, sem sinalizar PID antigo ou reparar o catálogo. Captura que perdeu o proprietário por SIGKILL não pode ser recuperada automaticamente em I2. Encerramento impossível no kernel não é anunciado como sucesso.

**Correções I2.1 (achados I2-01 a I2-06 da auditoria):** Session Storage aceita `created → interrupted`, necessário quando o filho já foi criado mas `recording` não chegou a ser persistido e a parada escalonou ou não foi confirmada; sem isso o registro ficava em `created` e não bloqueava o próximo gravador. `VideoRecorder` protege o buffer de diagnóstico com `threading.Lock` entre a thread de drenagem e a leitura, e memoriza o erro de SIGKILL não confirmado para não repetir o ciclo INT→TERM→KILL. A referência `video` é registrada apenas após existir processo filho. A CLI valida limites de captura antes de anunciar a autorização e avisa em stderr quando `$DISPLAY` diverge do display configurado (`:N` ≡ `:N.0`); o erro MSS nomeia o display consultado. Nenhum desses pontos troca display, monitor ou região automaticamente, altera o contrato v2 ou adiciona recuperação de I3.

Em falha de persistência após spawn, o filho ainda recebe tentativa única de término. Se persistência final falhar, o comando falha e conserva o estado anterior (possivelmente `stopping`); exige revisão/recuperação explícita futura. Mantêm-se limites anteriores de TOCTOU/hard links, concorrência adversarial e durabilidade. A saída CLI de `record` pode trazer manifesto final mesmo com código 1; cancelamento fora da captura retorna 130. Não há implementação de Resource Monitor, relatórios completos, Quality Analyzer, player ou dashboard.

### Implementação I3 — recursos, armazenamento e resiliência

Versão local 0.3.0. `resources.py` concentra coletores com dependências injetáveis (`MonitoringDeps`), resolvidas no momento do uso para respeitar barreiras de teste. Componentes:

- **Preflight de espaço** (`check_free_space`): sob o lock e antes de criar a sessão; abaixo de `min_free_bytes` ou não mensurável, recusa sem sessão (D5).
- **StorageGuard**: thread daemon, verificação inicial síncrona e depois a cada 0,5 s. Abaixo de `reserve_bytes` → um único `request_graceful_stop` (SIGINT) ao FFmpeg; medição indisponível por ≥ 5 s → mesma parada com motivo `guard_unavailable` (D8). Exceção na própria thread também dispara a parada. O gatilho é registrado antes do sinal e removido se nada foi parado. Thread que não termina é reportada como `unresponsive`.
- **ResourceMonitor**: thread daemon com agendamento por prazos monotônicos, sem acúmulo de atraso; amostra lenta conta ticks perdidos. Cria `resources.jsonl` com `O_EXCL|O_NOFOLLOW`, `flush` por linha e `fsync` no fechamento (D7). Parada limitada: `join` com timeout; se a thread não terminar, status `incomplete`, sem resumo, e a própria thread fecha o arquivo quando terminar. Início parcial fecha arquivo e nvidia-smi.
- **HostCollector** (psutil, D1): CPU global, árvore do processo NeuroPilot e subárvore do FFmpeg, com denominadores explícitos (% de uma CPU lógica e % da capacidade total); linha de base de `cpu_percent` no início; processo novo → `warming_up`, processo encerrado → `process_gone`.
- **GpuStream** (D2/D2b): `--help-query-gpu` com timeout de 5 s antes da sessão define os campos suportados; um `nvidia-smi --query-gpu=… -lms` em sessão própria alimenta a última linha por GPU; dados com mais de 2 × intervalo + 1 s são `stale`; parada SIGTERM → SIGKILL limitada a ~3 s.

`SessionManager(monitoring=...)` inicia a guarda e o monitor depois do spawn, antes de persistir `recording`; para FFmpeg primeiro, depois guarda e monitor. Sem `monitoring`, o contrato v2 de I2 é mantido apenas para compatibilidade; a CLI sempre usa I3.

**Manifesto v3:** v2 + `recording.stop_requested`, `recording.experimental_evaluation="not_evaluated"`, motivos `storage`/`guard_unavailable` e objeto `monitoring` (`preflight_free_bytes`, `resources`, `storage_guard`, `budget`). Em I3.1, `monitoring.resources` e o resumo de `resources.jsonl` distinguem explicitamente `expected_samples`, `attempted_samples`, `written_samples` (`samples`), `missed`, `valid_samples_by_metric`, `temporal_coverage` (`coverage` = escritas / esperadas), `availability_by_metric` (válidas / escritas) e `effective_coverage_by_metric` (válidas / esperadas), com denominadores iguais a zero resultando em `null`; escrita bem-sucedida (`flush` + `fsync` no fechamento) é explicitamente separada de garantia absoluta de durabilidade contra perda de energia. O campo `monitoring.resources.status="complete"` descreve exclusivamente a **conclusão da escrita dos registros** em `resources.jsonl` (sem timeout da thread nem falha de writer/loop), **não** a disponibilidade integral das métricas coletadas — que deve ser inspecionada por `valid_samples_by_metric`, `availability_by_metric`, `effective_coverage_by_metric`, `unavailable` e `collector_errors`. Validação exige coerência entre motivo e gatilho, `stop_requested` ⇔ `shutdown_seconds` não nulo em `completed`, reserva/orçamento iguais à configuração, `budget.exceeded` booleano estrito coerente com o tamanho final e invariantes das contagens/frações de telemetria. Transições e imutabilidade de v2 valem para v3.

**Correções I3.1 (achados I3-01 a I3-08 da auditoria):** `GpuStream.stop`, `ResourceMonitor.stop` e `StorageGuard.stop` conferem `thread.ident is not None` antes de `join()`; `ResourceMonitor` contabiliza apenas amostras efetivamente escritas (falha desde a primeira amostra resulta em `status="failed"` e `written_samples=0`); exceção em `StorageGuard._run` incrementa `failed_checks` sob lock (`degraded=true`); `_finalize()` lê `trigger` do snapshot congelado em `data["monitoring"]["storage_guard"]`; `HostCollector` classifica `AccessDenied` como `access_denied`; e a CLI alinha a mensagem do código 3 a `experimental_evaluation="not_evaluated"`.

**Pendências A/B/C:** `SignalDeferral` converte SIGINT/SIGTERM em marca durante as escritas de estado (B: sinal na escrita de `recording` vira parada `user`) e desde a primeira tentativa de parada até a escrita final (A). `shutdown_seconds` v3 mede do primeiro pedido de parada à saída observada e é nulo sem pedido (C). A recuperação explícita de sessões presas por SIGKILL do proprietário continua sub-incremento separado.

**Limites e dívida técnica (sem implementação nesta fase):** `disk_usage` bloqueante numa montagem travada deixaria a guarda sem resposta (mitigação apenas por status `unresponsive`); métricas globais incluem o simulador; RSS somado conta memória compartilhada mais de uma vez; memória de GPU por processo não é coletada; campos de encoder dependem do driver. Também ficam registrados como dívida técnica opcional: recuperação explícita de sessões presas (sub-incremento separado), consolidação global das barreiras sintéticas de MSS/`shutil.which` em `tests/conftest.py`, resolução dinâmica explícita de display X11 e eventual refinamento futuro de status derivado de disponibilidade de sensores (mantendo hoje `status="complete"` estritamente para a conclusão da escrita dos registros). I3/I3.1 tem aprovação técnica em escopo sintético; nada disso foi medido em hardware real.

### Mapa do MVP completo e responsabilidades

| Componente | Responsabilidade | Limite e verificação |
| --- | --- | --- |
| Configuração | Validar monitor, região, FPS, duração, encoder e caminhos | Resolver região global; rejeitar valores inválidos antes de gravar |
| Video Recorder | Executar FFmpeg para capturar X11 e codificar vídeo | Gerenciar subprocesso e saída de diagnóstico limitada; sem comandos de controle |
| Session Manager | Coordenar estados, parada, falhas e encerramento | Um responsável por finalizar; impedir duas gravações simultâneas no MVP |
| Session Storage | Diretórios, manifesto e catálogo local reconstruível | JSON versionado; caminhos confinados à raiz; não sobrescrever sessões |
| Resource Monitor | Amostrar CPU, GPU, RAM e armazenamento | Falta de sensor gera estado indisponível; não bloquear gravação |
| Quality Analyzer | Inspecionar com FFprobe e verificar decodificação via FFmpeg | Separar metadados, erros de decode e métricas temporais; análise pesada após parada |
| CLI | Expor configuração, ciclo de vida, catálogo e análise | Orquestrar serviços, sem duplicar regras |
| Dashboard | Catálogo, reprodução, gráficos e relatório | Consulta local; sem streaming externo ou dependência obrigatória da gravação |
| Utilitários | Tempo, serialização e erros realmente compartilhados | Não criar camada genérica antes de precisar |

Estrutura futura proposta: manter `src/capture/` para gravação e adicionar módulos simples para configuração, sessões, armazenamento, recursos, qualidade, CLI e dashboard apenas no incremento correspondente. `neuropilot/` continua sendo o ambiente virtual. Não mover nem remover diretórios agora; `src/controller/` e `src/dataset/` não recebem funcionalidades do MVP.

## Captura e configuração

Proposta inicial: FFmpeg capturando X11 diretamente e codificando H.264 NVENC, 1920 × 1080, 60 FPS, preset p4/CQ 23 como ponto de partida derivado do benchmark do usuário. Confirmar disponibilidade e compatibilidade reais antes de gravar. Não passar frames completos por Python sem necessidade demonstrada; MSS pode auxiliar descoberta de monitores, sem pipeline duplicado de captura.

Configuração proposta: raiz de sessões, display X11, monitor selecionado, região relativa ao monitor, FPS, duração solicitada, encoder/preset/CQ, intervalo de recursos e reserva de disco. Calcular origem global somando origem do monitor e deslocamento da região. Validar largura/altura positivas, região contida no monitor e restrições de dimensão do perfil de codificação. Registrar a configuração resolvida. Não assumir que MSS 1 é uma entrada FFmpeg nem que a disposição dos monitores é imutável.

Dados fornecidos: DP-2/MSS 1 em (1920, 0), HDMI-0/MSS 2 em (0, 0), ambos 1920 × 1080. Proposta de exemplo inicial: monitor principal, região inteira, sem áudio. Áudio não foi solicitado; qualquer inclusão exigirá decisão posterior.

Sem NVENC disponível, falhar com diagnóstico antes da captura. Fallback silencioso para CPU alteraria o experimento; eventual alternativa deve ser explicitamente configurada e registrada.

## Sessão, armazenamento e catálogo

Proposta de diretório: `data/sessions/<session_id>/` contendo `manifest.json`, vídeo, `resources.jsonl`, `quality.json`, `report.json` e diagnóstico local limitado. Os arquivos opcionais surgem somente nas fases correspondentes. Nenhum artefato real é criado nesta etapa.

Manifesto v1 proposto:

- `schema_version` inteiro, `session_id` único e estado persistido.
- Criação/início/fim em UTC, duração solicitada e duração medida; medir intervalos com relógio monotônico. Não comparar valores monotônicos entre reinícios de processos.
- Configuração solicitada e efetiva, região global, perfil de encoder e versão da aplicação.
- Versões Python/FFmpeg/FFprobe e identificadores de configuração; registrar revisão Git quando existir e indicar ausência de commit quando necessário.
- Referências relativas aos artefatos, tamanhos, resultado de validação e falhas estruturadas. SHA-256 do vídeo final proposto após gravação, sem disputar I/O durante captura.
- Origem das evidências e status das métricas; indisponibilidade não pode ser representada como zero.

Leitor de versão desconhecida deve recusar alteração e emitir diagnóstico, preservando o arquivo. Não criar migração automática no I1. Validar referências para impedir saída da raiz ou acesso por links simbólicos a arquivos externos. Escrita de JSON por temporário no mesmo diretório e substituição atômica, sem prometer resistência absoluta à perda de energia. Catálogo obtido pela leitura de manifestos, tolerando sessões inválidas e identificando-as; sem índice duplicado no MVP.

## Ciclo de vida e recuperação

Estados propostos: `created → recording → stopping → completed`; falhas resultam em `failed`, e interrupção sem finalização confirmada em `interrupted`. `completed` significa processo de gravação encerrado normalmente e vídeo finalizado com inspeção básica válida; aprovação técnica completa fica em campo separado (`pending`, `passed`, `failed`, `unavailable`). Parada manual antecipada pode completar uma sessão, mas não satisfaz a meta experimental de duração.

Proposta de robustez: criar manifesto antes de iniciar; monitorar subprocesso; parada idempotente; solicitar finalização normal, aguardar prazo limitado e escalar encerramento se necessário. Preservar artefatos incompletos sem anunciá-los como válidos. Após reinício, sinalizar sessão sem encerramento como interrompida sem matar processos por PID antigo. Recuperação que altere manifesto deve ocorrer explicitamente, não como efeito de listar.

Contêiner proposto para gravação: MKV local, seguido de remux para MP4 após parada validada para facilitar reprodução. Validar suporte do navegador ao H.264 escolhido. Remux cria cópia temporária e exige reserva adicional; preservar original até verificar o MP4 e registrar a política de remoção. Formato e retenção do intermediário ainda dependem de aprovação. Encerramento forçado não garante que vídeo seja recuperável.

## Recursos, qualidade e relatórios

Proposta de amostragem a cada 1 s: CPU agregada e árvore de processos do gravador/monitor, RSS da árvore, RAM total, GPU utilização/VRAM/encoder quando expostos, espaço livre e crescimento dos artefatos. Reutilizar bibliotecas existentes apenas após verificar o ambiente; consultar ferramenta NVIDIA já disponível se compatível, sem instalar nada. Separar métricas de toda a máquina das atribuíveis ao NeuroPilot; os valores globais incluem o simulador.

Relatar fonte, unidade, timestamps, erros de coleta, contagem de amostras e cobertura. Calcular p50/p95/máximo com método documentado. Campos ausentes permanecem nulos com motivo. Não chamar um FPS nominal de FPS medido nem inferir ausência de perdas apenas porque o contêiner declara 60 FPS: analisar frames, PTS e progresso do gravador quando disponíveis. Frames duplicados inseridos para taxa constante podem ocultar perda de observações; registrar essa limitação. Conteúdo visual estático não prova congelamento.

### Implementação I4a (Quality Analyzer — encerrado tecnicamente com I4a.1, parecer `APPROVED`)

Ver [auditoria original](I4A_AUDIT.md), [correções I4a.1](I4A_REVIEW_FIXES.md) e [reauditoria final](I4A_FINAL_AUDIT.md).

`quality.py` tem um núcleo genérico (`analyze_video(path, Expectations, deps)`) e um envoltório de sessão (`analyze_session`). Três passagens somente leitura: SHA-256 em blocos; FFprobe para metadados e lista de pacotes (somente quando há stream de vídeo, sem decodificar); FFmpeg `framemd5` com decodificação completa por CPU (`-threads 1` para mensagens determinísticas, `-fps_mode passthrough` e `-enc_time_base:v demux` para preservar os timestamps originais, por exemplo base 1/1000 do MKV). Timestamps são inteiros na base de tempo e as estatísticas usam aritmética exata (`Fraction`), arredondada só na saída. A origem é aberta uma vez com `O_NOFOLLOW` (o SHA-256 é lido desse descritor); a identidade (dispositivo, inode, tamanho, mtime, ctime e tipo) é conferida antes e depois, pelo descritor e por `lstat`, e qualquer alteração aborta sem relatório. Timeouts: 120 s por consulta FFprobe e 120 s + 4 × duração declarada na decodificação, com teto absoluto de 3600 s independente dos metadados do arquivo (`decode_timeout_max`).

**Hardening I4a.1.** O executor padrão `limited_run` roda cada ferramenta sem shell e sem stdin, com ambiente sem `FFREPORT`/`AV_LOG_*`, `close_fds` e, no processo filho, `RLIMIT_AS` de 4 GiB, `RLIMIT_FSIZE` de 512 MiB (a saída é guardada em arquivos temporários anônimos, o excesso encerra o processo com `SIGXFSZ` e `stdout` não é lido quando o processo morre por sinal) e `RLIMIT_CORE` 0; lê de volta até 4 MiB de stderr. Resultado das ferramentas (metadados, pacotes e decodificação): código 0 → saída interpretada; código positivo → recusa do arquivo (`failed`), exceto 126/127, falha de carregamento de bibliotecas ou falta de memória → falha da ferramenta; sinal, timeout, exceção do executor ou saída não interpretável → `inconclusive`. A completude só compara a cobertura entre o primeiro e o último quadro apresentado (em `Fraction` exato) com a duração declarada no cabeçalho (Matroska/WebM, MP4/MOV); duração estimada (por exemplo, MPEG-TS) ou excedida é `inconclusive`; sem taxa nominal, a tolerância é 0,1 s. O lock só é traduzido para "raiz ocupada" quando a causa é `BlockingIOError`; erros de segurança (como lock por link simbólico) são propagados, e `reject_symlinks` é revalidado imediatamente antes da escrita atômica de `quality.json`. Uma reanálise sem evidência completa por falha de ferramenta não substitui relatório anterior válido.

O relatório separa resultado determinístico (`analysis` e seu digest) de metadados variáveis de execução. A sessão é travada com o lock do gravador; `quality.json` é escrito por `atomic_write_json` (prefixo `.quality-`), e o manifesto final permanece imutável e sem referência ao relatório. Matroska não armazena DTS: a ordem de decodificação (pacotes) é informativa, e a ordem de apresentação vem da saída do decodificador.

### Implementação I4b (Report Builder — tecnicamente concluído e aprovado com I4b.1)

Ver [autorização](I4B_AUTHORIZATION.md), [plano consolidado](I4B_PLAN.md) e [relatório de implementação](I4B_IMPLEMENTATION_REPORT.md). Versão local 0.5.0.

`report.py` consolida offline e somente em leitura `manifest.json` (via `SessionStorage.read`), `quality.json` e `resources.jsonl`, sem reexecutar FFmpeg/FFprobe, análise ou coletores e sem ler o vídeo. Camadas: leitores validados (abertura `O_NOFOLLOW|O_NONBLOCK` + `S_ISREG`, limites aplicados durante a leitura por `ReportOptions`, JSON estrito, `resources.jsonl` em fluxo com limites de bytes, linhas e tamanho por linha); núcleo determinístico (`_Builder` por allowlist, `report_digest` canônico, `render_markdown` puro que ignora `execution`); envoltório de sessão (lock do gravador, releitura e comparação do manifesto sob o lock, persistência dual). Estados por artefato (`present_valid`, `absent`, `invalid`, `unknown_schema`, `digest_mismatch`, `incomplete`, `missing_referenced`, `inconsistent`), `missing_information`, `inconsistencies` com códigos e `warnings_and_limitations` fixas (convenção estatística e semântica do código 0). Estatísticas de recursos somente sobre `tick`, com `quality.describe` (interpolação linear, desvio populacional, `Fraction`), grupos máquina/árvore/vídeo separados e amostra final à parte.

Persistência sem transação conjunta: temporários `.report-md-*`/`.report-json-*` com `fsync`, substituição de `report.md` e depois de `report.json` (canônico); falha na segunda substituição preserva o JSON anterior e avisa possível dessincronização, sem reparo automático; falha na limpeza preserva a exceção original. `ReportInterrupted(phase)` (subclasse de `KeyboardInterrupt`) distingue `before_persistence`, `replacing_markdown`, `markdown_replaced`, `replacing_json` e `completed`. `verify_report_pair` é somente leitura, com estados `absent`, `missing_json`, `missing_markdown`, `invalid_json`, `invalid_markdown`, `mismatch` e `consistent`. O relatório não julga critérios CA-* e mantém `experimental_evaluation = not_evaluated`.

**Hardening I4b.1** ([auditoria](I4B_AUDIT.md), [correções](I4B_REVIEW_FIXES.md)):

- `provenance.resources.schema_version` é o inteiro lido no cabeçalho, ou `null`. `resources.origin.jsonl_file`/`jsonl_schema_version` só são preenchidos quando o arquivo é consolidado (`present_valid`/`incomplete`).
- `_is_schema` e `_same` impedem que booleanos JSON valham como `0`/`1` em schemas, contexto do `quality.json`, contagens e `summary`.
- `_Builder._counts` sanitiza chaves antes de somar.
- Nomes de métricas fora da allowlist não entram em `inconsistencies`.
- `_bounded_manifest` lê `manifest.json` com 64 MiB, sem links e somente arquivo regular, antes do `SessionStorage.read` sem limite. Fica um resíduo de troca entre leituras, coberto pela comparação de bytes sob o lock.
- O limite por linha do JSONL conta o terminador só quando existe.
- `verify_report_pair` valida `options`, normaliza o caminho com `normalize_root` e classifica como `invalid_json` um `report.json` cujo corpo não é rederivável por `render_markdown`.
- A mensagem de falha na substituição de `report.json` distingue a existência ou não de JSON anterior.

**Encerramento técnico em 2026-12-10:** parecer `APPROVED` na [auditoria independente final](I4B_FINAL_AUDIT.md), versão **0.5.0**, **727 testes aprovados** (554 anteriores + 128 I4b + 45 I4b.1), **6 achados `RESOLVED`**, **1 `RESOLVED WITH ACCEPTED LIMITATION` (`I4B-06`)**, **5 lacunas de testes tratadas** e **nenhum novo bloqueador** (0 CRITICAL, 0 HIGH, 0 MEDIUM e 0 LOW bloqueadores), sem nova rodada de hardening. O launcher bloqueou pytest/Git na auditoria independente; a reprodução pelo operador (`727 passed in 4.48s`) é evidência fornecida pelo operador, não reproduzida pelo auditor. **Versionamento aguarda aprovação humana; I5 e I6 permanecem não autorizados.**

**Dívidas técnicas opcionais aceitas, sem implementação:** leitura limitada e resolução pública de diretório em `storage.py`/`json_io.py` para eliminar o resíduo do `I4B-06` (`SessionStorage.read` sem limite próprio, janela TOCTOU entre leituras e uso de `SessionStorage._session_dir`); recusa estrutural de múltiplas amostras `final`; CLI para `verify_report_pair`; reaproveitamento do Markdown já renderizado; `fsync` do diretório pai. Avaliação CA-* e relatórios de sessões reais continuam pendentes, sujeitos a autorização futura. Nenhum módulo protegido precisa ser alterado para este encerramento.

A análise completa de decodificação e checksum ocorre após a gravação no I4a; o I4b consolida configuração, métricas, integridade e limites de medição, mantendo `experimental_evaluation = not_evaluated`. Resultados por critério CA-* continuam propostos para fase futura autorizada. Reprodução e dashboard permanecem propostos para I5, sem modificar o vídeo de origem.

## Privacidade e limites

Sem transmissão, upload, análise externa ou instalação automática. Seleção explícita da região e início manual. Proposta de retenção inicial: nenhuma exclusão automática; usuário remove sessões explicitamente após revisão. Evitar títulos de janela, nomes de usuário e caminhos pessoais nos relatórios compartilháveis; artefatos completos permanecem privados. Não coletar entradas do controle, teclado ou mouse como dados de sessão; tratar Ctrl+C apenas como sinal de encerramento da CLI.

O benchmark sintético e o reconhecimento do controle são evidências do usuário, não validações do agente. Restam validar captura real no sandbox/X11, concorrência com o simulador, capacidade de leitura de sensores e reprodução local. Não alterar permissões ou configurações do sistema para contornar falhas.
