# Requisitos do MVP e aceitação

## Referência e classificação

O prompt de reconciliação de 2026-12-09 substitui a pendência de contexto inicial. **Observado pelo agente** descreve inspeção ou comando realmente executado; **evidência do usuário** descreve resultados relatados; **aprovado** descreve escopo e restrições definidos pelo usuário; **proposto** descreve desenho ou limiar ainda em revisão; **validação pendente** indica resultado ainda não medido.

Os requisitos RF, RNF e RES abaixo derivam do escopo aprovado. I0, I1/I1.1, I2/I2.1, I3/I3.1 e I4a/I4a.1 foram concluídos e encerrados tecnicamente (I4a/I4a.1 versionado em `49110fa`); I4b/I4b.1 está tecnicamente concluído e aprovado (`APPROVED` na [auditoria independente final](I4B_FINAL_AUDIT.md)), versão 0.5.0, 727 testes aprovados, versionamento aguardando aprovação humana; I5 e seguintes permanecem não autorizados. As verificações estão registradas no [registro](DEVELOPMENT_LOG.md); os limiares experimentais CA continuam sem medição de captura real pelo agente.

## Requisitos funcionais aprovados

| ID | Requisito | Verificação prevista |
| --- | --- | --- |
| RF-01 | Gravar vídeo local de sessões de pilotagem manual em simuladores esportivos civis | Gravação autorizada e decodificação integral |
| RF-02 | Configurar monitor e região de captura | Testes de coordenadas; verificação visual da região em captura autorizada |
| RF-03 | Gerenciar criação, início, estado, parada e encerramento controlado | Testes de estados, parada e falhas |
| RF-04 | Manter catálogo local de sessões | Listar/detalhar sessões e sinalizar manifesto inválido sem interromper a listagem |
| RF-05 | Persistir manifestos JSON versionados | Validar esquema, versão, configuração efetiva, estado e referências |
| RF-06 | Reproduzir gravações | Abrir sessão finalizada, pausar e buscar posição sem modificar a origem |
| RF-07 | Analisar qualidade técnica dos vídeos com FFmpeg/FFprobe | Relatar codec, dimensões, duração, frames, timestamps e erros de decode |
| RF-08 | Monitorar CPU, GPU, RAM e armazenamento | Amostras temporais com unidades e indisponibilidade explícita |
| RF-09 | Produzir relatórios de desempenho computacional | Consolidar métricas, configuração, critérios e limitações de medição |
| RF-10 | Disponibilizar CLI para operação local | Operações de sessão, catálogo e análise com mensagens e códigos de saída claros |
| RF-11 | Disponibilizar dashboard local de reprodução e análise | Catálogo, player, indicadores de qualidade e gráficos de recursos |
| RF-12 | Documentar experimentos e suas evidências | Registrar protocolo, ambiente, parâmetros, resultados e proveniência |

## Requisitos não funcionais aprovados

| ID | Requisito | Verificação prevista |
| --- | --- | --- |
| RNF-01 | Priorizar integridade e qualidade dos dados | CA-01 a CA-03; não declarar integridade apenas por metadados |
| RNF-02 | Garantir rastreabilidade e reprodutibilidade experimental | Configuração efetiva, versões e protocolo registrados; CA-09 |
| RNF-03 | Medir e limitar custo computacional | CA-04, separando máquina e processos do NeuroPilot |
| RNF-04 | Controlar uso de armazenamento e preservar artefatos em falhas | CA-05 e CA-06 |
| RNF-05 | Operar localmente e preservar privacidade | CA-08; sem transmissão de gravações |
| RNF-06 | Manter arquitetura modular simples sem banco ou serviços distribuídos no MVP | Revisão de componentes e dependências |
| RNF-07 | Tratar falhas e finalizar recursos de forma controlada | CA-06 e CA-07 |
| RNF-08 | Incluir testes automatizados relevantes | Testes de contratos, falhas e integração sintética nos incrementos aprovados |
| RNF-09 | Manter documentação técnica e proveniência das evidências | Documentação reconciliada e registro por experimento |
| RNF-10 | Considerar Ubuntu 24.04/X11/Python 3.12.3 como ambiente inicial | Validar fluxo nesse ambiente, sem prometer portabilidade adicional |

## Restrições aprovadas

| ID | Restrição |
| --- | --- |
| RES-01 | Sem controle autônomo, emissão ou injeção de comandos |
| RES-02 | Sem coleta de eventos de controle no MVP |
| RES-03 | Sem integração com simuladores militares |
| RES-04 | Sem treinamento de modelos de pilotagem autônoma |
| RES-05 | Sem sudo, Conda ou alterações nas configurações do sistema operacional |
| RES-06 | Sem instalação de dependências ou criação de commits sem autorização |
| RES-07 | Sem transmissão de gravações para serviços externos |
| RES-08 | Sem versionamento de dados privados, vídeos, credenciais e ambientes virtuais |
| RES-09 | Sem resultados experimentais inventados ou atribuição ao agente de testes do usuário |
| RES-10 | Implementar apenas o incremento explicitamente autorizado; I2, I2.1, I3, I3.1 e I4a/I4a.1 estão concluídos e encerrados tecnicamente (`APPROVED`); captura real depende de confirmação da região/sessão; I4b/I4b.1 tecnicamente concluído e aprovado (`APPROVED`, versão 0.5.0, 727 testes sintéticos), versionamento aguardando aprovação humana; recuperação explícita, melhorias opcionais, I5 e seguintes permanecem não autorizados |

## Evidências disponíveis

**Observado pelo agente:** Git e comandos de leitura funcionaram; Python do ambiente virtual informou 3.12.3 e pytest 9.2.0. Ambiente virtual e lista de dependências existem; na inspeção anterior `src/` estava vazio, e agora contém a fundação I1. Vídeo local tem 25.328.802 bytes e foi preservado. Isso não comprova captura real ou desempenho do sistema.

**Estado de I1:** configuração geométrica de RF-02, catálogo administrativo de RF-04 e manifesto `created` de RF-05 implementados e testados no escopo de I1; CLI administrativa de RF-10 implementada. RF-02 ainda requer verificação visual futura, RF-05 precisará dos campos e estados de gravação e RF-10 ainda não contempla captura/análise. RNF-02/04/06/08/09 têm base implementada, sem conclusão integral dos critérios de vídeo CA-01 a CA-09.

**Estado de I2:** código e testes sintéticos de RF-01/02/03/05/10 implementados no recorte de gravação em primeiro plano, com manifesto v2, estados, parada e inspeção básica. V1 continua compatível e sem migração automática. FFmpeg/FFprobe reais foram usados pelo agente apenas com vídeo sintético em CPU para verificar inspeção, decode e encerramento. A captura real de 30 s descrita abaixo sustenta RF-01/02 no recorte curto, como evidência do usuário; o tempo isolado de parada em captura real não foi medido. As correções I2.1 da auditoria foram aplicadas com regressões sintéticas; I2/I2.1 receberam parecer independente `APPROVED` e foram encerrados formalmente. A captura de 30 s antecede o I2.1 e não revalida as alterações posteriores. RF-07 permanece parcial (somente inspeção básica, sem Quality Analyzer). RF-09/11 não implementados. Nenhum critério CA completo foi declarado atendido apenas por simulação.

**Estado de I3 / I3.1 (formalmente encerrado):** RF-08 implementado e testado em escopo sintético (CPU/RAM/GPU/disco em `resources.jsonl`, unidades e indisponibilidade explícitas), com preflight de espaço e parada por reserva (base de CA-05), falhas de coleta sem sucesso falso nem efeito na gravação (base de CA-06) e encerramento limitado de monitor, guarda e `nvidia-smi` (base de CA-07). Pendências A, B e C tratadas. Após auditoria (`APPROVED WITH MINOR CHANGES`, [relatório](I3_REVIEW_FIXES.md)), I3.1 aplicou `I3-01` a `I3-08` (incluindo distinção explícita entre cobertura temporal, disponibilidade por métrica e cobertura efetiva por métrica, com denominadores zero em `null`, preservando `experimental_evaluation="not_evaluated"`). Em nova auditoria independente (evidência fornecida pelo usuário), **I3/I3.1 recebeu parecer `APPROVED`** (372 testes sintéticos aprovados). O campo `monitoring.resources.status="complete"` descreve a conclusão da escrita dos registros em `resources.jsonl`, não a disponibilidade integral das métricas. O operador humano executou e aprovou a validação operacional em hardware real — evidências fornecidas pelo operador, não reproduzidas pelo agente (detalhes no [registro](DEVELOPMENT_LOG.md)): gravação de 60 s (`completed`/`duration`, 3.578/3.600 quadros, cobertura temporal de 98,4%, 8 campos `nvidia-smi` válidos, decode `0`, guarda normal, `PGREP=1`) e teste de encerramento manual por `Ctrl+C` (sessão `ebbc209f-b79e-4b28-9221-eab41cfac56a`, `completed`/`user`, `stop_requested=true`, `shutdown_seconds=0.26381001200002174`, `returncode=255`, `forced=false`, `EXIT=0`, `DECODE=0`, `PGREP=1`, `temporal_coverage=0.966667`, 29/30 amostras e resumo JSONL consistente com o manifesto) — e autorizou o **encerramento formal de I3/I3.1**. Permanecem pendentes: **CA-04 integral**, validação de **CA-07** em cenários adicionais além da sessão observada (`0,26381001200002174 s ≤ 10 s`) e o **experimento de 600 s**; `experimental_evaluation` permanece `"not_evaluated"`, e valores ausentes de consumo computacional, causa da amostra indisponível de CPU ou classificação das diferenças de quadros não são inferidos. Recuperação explícita de sessões e melhorias opcionais ficam registradas como dívida técnica, sem implementação. Próximo incremento após I3/I3.1: **I4 (Qualidade e relatórios)**, dividido em **I4a** (Quality Analyzer, autorizado e implementado; ver abaixo) e **I4b** (Report Builder; autorizado e implementado em escopo sintético depois do encerramento do I4a, sem julgamento de critérios CA-*).

**Estado de I4a / I4a.1 (encerrado tecnicamente — parecer `APPROVED`):** RF-07 implementado em escopo sintético: análise offline com codec, dimensões, duração, quadros, timestamps de apresentação e erros de decodificação por CPU, mais SHA-256 de identificação, completude, conformidade e reprodutibilidade separadas, com `passed`/`failed`/`inconclusive` justificado (`quality.json`). RF-10 ganha o comando `analyze`. Fornece a base técnica de CA-01 (FFprobe, decodificação, PTS e checksum), CA-03 (contagem, intervalos e lacunas de timestamps) e CA-09 (digest determinístico e análise sem modificar a origem), **sem julgá-los**: os relatórios consolidados de RF-09 foram entregues depois, no I4b (escopo sintético); a avaliação por critério CA-* não foi implementada e permanece não autorizada. Validado com 67 casos sintéticos no I4a e com FFmpeg real somente sobre vídeos sintéticos gerados em CPU; nenhuma gravação real foi analisada pelo agente. Após auditoria independente (`APPROVED WITH MINOR CHANGES`, [auditoria](I4A_AUDIT.md)), o **I4a.1** ([correções](I4A_REVIEW_FIXES.md)) tornou explícito que ausência de evidência é `inconclusive` (inclusive falhas das ferramentas em metadados, pacotes e decodificação), restringiu a completude à cobertura entre primeiro e último quadro frente à duração declarada no cabeçalho, limitou recursos e timeout absoluto (`decode_timeout_max`) dos subprocessos e validou os parâmetros da API; 115 regressões (85 Claude Code + 30 rodada residual Antigravity; 182 testes específicos de qualidade; 554 testes no total). Na [reauditoria final](I4A_FINAL_AUDIT.md), I4a/I4a.1 recebeu parecer **`APPROVED`** (0 bloqueadores, 8/8 achados resolvidos, baseline `ee4ad5f` preservada). Na validação sintética complementar pós-rodada residual (`scripts/i4a_synthetic_validation.py`, **evidência fornecida pelo operador humano, não reproduzida pelo agente**), **35/35 verificações efetivas** foram aprovadas + 1 registro `INFO` (`2.41 s` para 10 s 1080p60 sintético em CPU, com `SIGXFSZ` `(-25, 0)`). I4a/I4a.1 foi versionado e enviado em `49110fa`.

**Estado de I4b / I4b.1 (tecnicamente concluído e aprovado — parecer `APPROVED` na [auditoria final](I4B_FINAL_AUDIT.md), versão 0.5.0):** RF-09 parcialmente atendido em escopo sintético: o comando `report` (RF-10) consolida configuração (allowlist), gravação, integridade técnica reproduzida de `quality.json`, métricas computacionais descritivas de `resources.jsonl`, armazenamento, informações ausentes, inconsistências e limitações de medição em `report.json`/`report.md`. O julgamento de critérios CA-* **não** foi implementado: `experimental_evaluation` permanece `not_evaluated` e o código 0 indica apenas que o relatório foi gerado. Nenhuma gravação real foi consolidada pelo agente. A auditoria final confirmou **6 achados `RESOLVED`**, **1 `RESOLVED WITH ACCEPTED LIMITATION` (`I4B-06`)**, **5 lacunas de testes tratadas**, **nenhum novo bloqueador** (0 CRITICAL, 0 HIGH, 0 MEDIUM e 0 LOW bloqueadores) e nenhuma necessidade de novo hardening. **727 testes aprovados** = 554 anteriores + 128 I4b + 45 I4b.1. O launcher bloqueou pytest/Git na auditoria independente; a reprodução da suíte pelo operador humano (`727 passed in 4.48s`) é evidência fornecida pelo operador, não reproduzida pelo auditor. Dívidas técnicas opcionais aceitas, sem implementação, incluindo o resíduo de `I4B-06` (leitura sem limite próprio em `SessionStorage.read`, janela entre leituras e método privado `SessionStorage._session_dir`), conforme o [registro de encerramento](DEVELOPMENT_LOG.md#encerramento-i4b). **Versionamento aguarda aprovação humana; I5 e I6 permanecem não autorizados.**

**Evidência fornecida pelo usuário, não reproduzida pelo agente — captura real de 30 s em 10/12/2026:** sessão `049240bd-42d3-4ec2-8378-1224f3e2d6b1`, display `:1`, DP-2, 1920 × 1080, encoder configurado H.264 NVENC (p4/CQ 23, 60 FPS nominais); 1.785 frames contabilizados, taxa média estimada pela contagem de 59,50 FPS e desvio de 0,83% frente aos 1.800 nominais; arquivo de 74.586.272 bytes; decodificação integral externa por CPU com retorno 0; encerramento automático por duração (`completed`, rc 0, `forced=false`); reprodução visual satisfatória e nenhuma perda de desempenho percebida pelo operador. Não é captura do agente, não mede recursos, timestamps ou duplicações e não valida a meta de 600 s com simulador; CA-04, CA-05 dinâmico, Quality Analyzer e dashboard (I3–I6) seguem pendentes.

**Fornecido pelo usuário:** Ubuntu 24.04/X11, Python 3.12.3 nativo, ativação `neuropilot/bin/activate`, RTX 4060/8188 MiB VRAM, driver 580.196.07 com compatibilidade CUDA indicada 13.0, aproximadamente 32 GB RAM, 152 GiB livres no NVMe no diagnóstico inicial, FFmpeg 6.1.1, Codex CLI 0.175.0, Bubblewrap 0.9.0, sandbox operacional para leitura e Git inicializado. `pip check` sem conflitos e importações OpenCV/MSS/Pygame/evdev/NumPy/Pandas/PyArrow validadas pelo usuário. Espaço livre é uma fotografia histórica; compatibilidade CUDA indicada não prova toolkit instalado.

**Fornecido pelo usuário:** DP-2/MSS 1, 1920 × 1080, origem (1920,0); HDMI-0/MSS 2, 1920 × 1080, origem (0,0). ThrustMaster XB1 Classic Controller reconhecido pelo Ubuntu/Pygame sem sudo, sem autorizar aquisição de eventos ou atuação.

**Benchmark fornecido pelo usuário:** H.264 NVENC via FFmpeg, 1080p/60 FPS, 10 s/600 frames, processamento 425 FPS, speed 7.04x, p4/CQ 23, 25.328.802 bytes, H.264 confirmado pelo FFprobe. Não reproduzido pelo agente; não demonstra desempenho durante execução do simulador.

## Protocolo e critérios mensuráveis propostos

Meta experimental inicial aprovada como alvo de validação futura: gravação manual de **600 s, 1920 × 1080, 60 FPS**. Esperados nominalmente 36.000 frames. Os limiares abaixo são propostas iniciais, não resultados obtidos nem garantias. Registrar resultado por critério e considerar inconclusiva qualquer medição insuficiente.

Protocolo proposto: gravar região explicitamente confirmada, sem áudio, perfil inicial NVENC p4/CQ 23; medir 60 s de referência com simulador ativo sem gravador e depois a sessão de 600 s em cenário descrito. Reportar recursos globais e do NeuroPilot separadamente, sem atribuir diferenças entre cenas somente ao gravador. Medir FPS do simulador apenas se fonte existente e autorizada estiver disponível, sem integração ou injeção de comandos. Executar validação pesada depois da gravação. Uma execução demonstra viabilidade inicial; três execuções do mesmo protocolo são propostas para avaliar repetibilidade antes de encerrar o MVP.

| ID | Tema | Limiar inicial proposto e método |
| --- | --- | --- |
| CA-01 | Integridade | FFprobe lê o stream H.264 e 1920 × 1080; decodificação completa por FFmpeg termina sem erros; timestamps de apresentação válidos e crescentes; checksum final verificável; sem truncamento silencioso |
| CA-02 | Duração | Em parada programada aos 600 s, duração de vídeo entre 599 e 601 s; diferença entre duração do vídeo e intervalo monotônico da captura ≤ 1 s; inicialização medida separadamente |
| CA-03 | Taxa de quadros | Média efetiva entre 59,4 e 60,6 FPS; contagem de frames compatível com duração × 60 com desvio ≤ 1%; nenhum intervalo de apresentação > 100 ms; perdas/duplicações reportadas pelo gravador ≤ 1%, quando observáveis. Sem contador confiável, essa parte é inconclusiva; taxa nominal isolada não aprova o critério |
| CA-04 | Recursos | Amostragem 1 s com cobertura ≥ 95% das amostras esperadas; p95 de CPU da árvore NeuroPilot ≤ 20% da capacidade total da máquina, RSS p95 ≤ 1 GiB; RAM global máxima < 90% e VRAM global máxima < 95%. Reportar GPU geral e encoder p50/p95/máximo; não fixar teto isolado de utilização GPU, pois inclui o simulador. Sensor ausente torna o subcritério inconclusivo, não zero |
| CA-05 | Armazenamento | Limite inicial de 4 GiB para vídeo final de 600 s; conferir tamanho real. Antes de iniciar, espaço livre ≥ 2 × orçamento do vídeo + 5 GiB (13 GiB para esse alvo), cobrindo remux e reserva; ao atingir reserva de 5 GiB durante gravação, iniciar parada controlada. Validar volume de destino, não usar 152 GiB históricos como valor atual |
| CA-06 | Falhas | Testar configuração inválida, fonte indisponível, FFmpeg ausente/saída não zero, erro de escrita, sensor indisponível, manifesto inválido e espaço insuficiente; nenhuma falha pode gerar sucesso falso ou sobrescrever sessão; diagnóstico estruturado e catálogo restante utilizável |
| CA-07 | Encerramento | Solicitação de parada idempotente; encerrar subprocesso e liberar recursos em ≤ 10 s em parada normal. Proposta: aguardar 5 s de finalização, escalar encerramento e confirmar até 10 s; se forçado ou vídeo inválido, marcar falha/interrupção, preservar artefatos e não aprovar integridade |
| CA-08 | Privacidade | Nenhuma conexão externa iniciada pela aplicação no fluxo de teste; dashboard apenas loopback se HTTP; exemplos sem segredos; região corresponde à seleção; zero vídeos, dados privados, credenciais ou ambientes virtuais entre arquivos preparados para commit |
| CA-09 | Reprodutibilidade | 100% das sessões finalizadas com esquema, configuração efetiva, versões, tempos, artefatos, hash e protocolo identificados; reprodução e análise sem modificar origem; repetir análise do mesmo vídeo mantém métricas determinísticas de integridade, duração e frames, desconsiderando timestamps do relatório |

Com CQ variável, 4 GiB é orçamento de aceitação a validar, não tamanho garantido pelo encoder. Extrapolação meramente aritmética do benchmark: 25.328.802 × 60 = 1.519.728.120 bytes para 600 s, aproximadamente 1,42 GiB; não é previsão confiável para cenas reais. Contagem constante de frames também não comprova ausência de duplicação de conteúdo na captura.

## Riscos e pendências reais

| Risco ou decisão pendente | Tratamento |
| --- | --- |
| Disputa de GPU/encoder e I/O com o simulador | Validar meta de 10 min em cenário documentado; ajustar limiares somente com decisão registrada |
| Captura X11, região e sensores ainda não testados pelo agente | Verificar somente no incremento autorizado; sem alterar permissões do sistema |
| MP4 incompleto após interrupção e remux com espaço duplicado | Avaliar MKV intermediário, finalização e orçamento de disco |
| Conteúdo sensível na tela e caminhos de relatórios | Seleção explícita, operação local, revisão antes de compartilhar e retenção sem exclusão automática proposta |
| Dependências já importadas não garantem toda a integração | Reaproveitar ambiente; verificar necessidades e pedir autorização somente se instalação se tornar necessária |
| Framework do dashboard e compatibilidade do player | Escolher após validar vídeo final; nenhuma nova dependência aprovada nesta fase |
| Limiar de CPU/RAM/disco e política de contêiner/retenção | Aprovar propostas CA e arquitetura; registrar ajustes experimentais |

Não há mais pendência sobre objetivo do produto, papel do controle, sistema inicial ou disponibilidade de evidências do benchmark. A viabilidade integrada, os limiares propostos e as escolhas técnicas remanescentes continuam sem validação.
