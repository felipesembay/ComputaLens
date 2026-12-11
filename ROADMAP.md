# Roadmap incremental — ComputaLens

## Estado e regras de avanço

Histórico: em 2026-12-09, o usuário aprovou I0 e autorizou exclusivamente I1. A fundação administrativa foi implementada e testada com dados sintéticos; naquele momento não havia gravador implementado.

Na revisão seguinte, I1 recebeu parecer independente `APPROVED WITH MINOR CHANGES`, referência `74fed2f`. O usuário autorizou I1.1 exclusivamente para hardening e regressões do relatório. A autorização de I2 veio depois da correção R-01, commit e envio dessas alterações.

Estado vigente: I1.1/R-01 foi commitado e enviado em `dcb6795`, e I2 foi implementado após autorização. Em 10/12/2026, o operador informou captura real bem-sucedida de 30 s, monitor correto, estado `completed` e decode integral externo sem erros. Os resultados estão consolidados para revisão. A auditoria independente do I2 ([relatório](docs/I2_REVIEW_FIXES.md), parecer `CHANGES REQUIRED`) originou o I2.1, autorizado exclusivamente para os achados I2-01 a I2-06; correções e regressões sintéticas foram aplicadas. A nova auditoria independente emitiu parecer `APPROVED`, sem pendências bloqueadoras, e o usuário autorizou o encerramento formal de I2 e I2.1 em 2026-12-10. O encerramento foi commitado em `fe3f13b`. Em seguida o usuário autorizou o I3 com as decisões D1–D10; após auditoria independente (`APPROVED WITH MINOR CHANGES`, [relatório](docs/I3_REVIEW_FIXES.md)), o usuário autorizou o I3.1 exclusivamente para os achados `I3-01` a `I3-08`. A auditoria independente posterior emitiu parecer **`APPROVED`** para I3/I3.1 (evidência fornecida pelo usuário; 372 testes sintéticos aprovados), commitado em `6d2d41f` (e consolidado em `ee4ad5f`). O operador humano executou e aprovou a **validação operacional em hardware real** (gravação de 60 s e teste de encerramento manual por `Ctrl+C` na sessão `ebbc209f-b79e-4b28-9221-eab41cfac56a`, evidências fornecidas pelo operador humano, não reproduzidas pelo agente) e autorizou o **encerramento formal de I3 e I3.1** em 2026-12-10. **I4a (Quality Analyzer)** foi autorizado em 2026-12-10 (baseline `ee4ad5f`, 372 testes) e implementado em escopo sintético; após a auditoria independente (`APPROVED WITH MINOR CHANGES`, [auditoria original](docs/I4A_AUDIT.md)), o **I4a.1** (hardening inicial do Claude Code + rodada residual, achados `I4A-01` a `I4A-08`, [correções](docs/I4A_REVIEW_FIXES.md)) elevou a suíte para **554 testes** e recebeu parecer **`APPROVED`** na [reauditoria final](docs/I4A_FINAL_AUDIT.md), com validação sintética complementar pós-rodada residual (`35/35` verificações efetivas + 1 `INFO` de `2.41 s`, evidência fornecida pelo operador humano, não reproduzida pelo agente), **concluindo e encerrando tecnicamente I4a e I4a.1**, versionados e enviados em `49110fa` (baseline do I4b). **I4b (Report Builder)** foi autorizado ([autorização](docs/I4B_AUTHORIZATION.md)) e implementado em escopo sintético, versão 0.5.0 ([plano consolidado](docs/I4B_PLAN.md), [relatório de implementação](docs/I4B_IMPLEMENTATION_REPORT.md)); auditoria independente `APPROVED WITH MINOR CHANGES` ([auditoria](docs/I4B_AUDIT.md)); correções I4b.1 dos achados `I4B-01` a `I4B-07` aplicadas ([correções](docs/I4B_REVIEW_FIXES.md), 45 regressões, 727 testes); **I4b/I4b.1 está tecnicamente concluído e aprovado**, versão **0.5.0**, com parecer **`APPROVED`** na [auditoria independente final](docs/I4B_FINAL_AUDIT.md), sem nova rodada de hardening: **6 achados `RESOLVED`**, **1 `RESOLVED WITH ACCEPTED LIMITATION` (`I4B-06`)**, **5 lacunas de testes tratadas** e **nenhum novo bloqueador** (0 CRITICAL, 0 HIGH, 0 MEDIUM e 0 LOW bloqueadores). Os **727 testes aprovados** correspondem a 554 anteriores + 128 I4b + 45 I4b.1. O launcher impediu pytest/Git na auditoria; a reprodução da suíte pelo operador humano (`727 passed in 4.48s`) é evidência fornecida pelo operador, não reproduzida pelo auditor. Dívidas técnicas opcionais aceitas, sem implementação; versionado e enviado em `aac8c10`. **I5a (backend local do dashboard) foi implementado e auditado** (`APPROVED WITH MINOR CHANGES`, [auditoria](docs/I5A_AUDIT.md)); o **I5a/I5a.1 está tecnicamente concluído e aprovado** (`APPROVED` na [auditoria final](docs/I5A_FINAL_AUDIT.md), 4/4 achados `RESOLVED`, zero novos achados, 921 testes reproduzidos independentemente com `-W error`; [autorização do hardening](docs/I5A_HARDENING_AUTHORIZATION.md), [correções](docs/I5A_REVIEW_FIXES.md)); versão 0.5.0 e versionamento do incremento pendente de aprovação humana; **I5b encerrado documentalmente; I6 permanece não autorizado**. Permanecem pendentes: o **CA-04 integral**, a validação do **CA-07** em cenários adicionais além da sessão observada (`shutdown_seconds = 0,26381001200002174 s ≤ 10 s`), a análise de gravações reais pelo Quality Analyzer (dependente de autorização) e o **experimento de 600 s**; `experimental_evaluation` permanece `not_evaluated`, valores ausentes de consumo computacional não são inferidos, e melhorias opcionais e recuperação explícita permanecem registradas como dívida técnica, sem implementação.

A proibição temporária de implementar aplica-se à fase documental I0. Aprovação explícita de um incremento autoriza seu código e testes dentro do escopo descrito, sem autorizar instalações, commits ou incrementos seguintes. As exclusões permanentes do MVP continuam válidas.

| Incremento | Entrega | Critérios de saída | Dependência/estado |
| --- | --- | --- | --- |
| I0 — Reconciliação | Seis documentos, requisitos RF/RNF/RES, evidências e metas CA | Referências e rastreabilidade verificadas; propostas e evidências diferenciadas | Aprovado pelo usuário |
| I1 — Fundação local | Configuração, manifesto v1, Session Storage e catálogo mínimo pela CLI | Casos e limites detalhados abaixo verificados em testes sintéticos | Implementado; base preservada em I2 |
| I1.1 — Hardening | Criação/atualização separadas, raízes consistentes, Unicode, argumentos e regressões | 174 casos aprovados após R-01; documentação atualizada | Commitado e enviado em dcb6795 |
| I2 — Gravação mínima | Video Recorder/Session Manager, FFmpeg X11/NVENC, início e parada pela CLI, inspeção básica por FFprobe | Testes de falhas de subprocesso; captura autorizada de 30 s na região correta; decode sem erros; estado final correto; parada ≤ 10 s | Concluído (parecer `APPROVED`); captura e decode reais informados pelo operador; tempo isolado de parada não fornecido |
| I2.1 — Correções da auditoria | Transição `created → interrupted`, lock do diagnóstico, aviso/diagnóstico de display, SIGKILL não confirmado memorizado, validação antecipada na CLI e referência de vídeo só após spawn | I2-01 a I2-06 cobertos por 31 regressões; 259 casos aprovados; arquivos protegidos intactos | Concluído (parecer `APPROVED`); pendências A, B e C não bloqueadoras registradas |
| I3 — Recursos e resistência | Amostragem CPU/GPU/RAM/disco, reserva e parada por falta de espaço, recuperação explícita | Casos CA-05/06/07; métricas ou indisponibilidade claras; gravação curta acompanhada sem processos órfãos | Concluído e encerrado formalmente (`APPROVED` com I3.1; 113 casos sintéticos; validações operacionais de 60 s e `Ctrl+C` aprovadas pelo operador); recuperação explícita e melhorias opcionais como dívida técnica |
| I3.1 — Correções da auditoria | `join()` seguro de threads, contagem efetiva de escrita JSONL, cobertura temporal vs disponibilidade por métrica, guarda sincronizada, snapshot na finalização, CLI/docs, barreiras e validação estrita | `I3-01` a `I3-08` cobertos por 25 regressões; 372 casos aprovados; arquivos protegidos intactos | Concluído e encerrado formalmente (`APPROVED`, parecer independente fornecido pelo usuário; 372 casos sintéticos; validações operacionais aprovadas pelo operador) |
| I4 — Qualidade e relatórios | Análise completa offline, hash, métricas temporais e relatório JSON | Vídeos sintéticos válidos/corrompidos diferenciados; CA-01/03/09; origem preservada | Dividido em I4a e I4b (aprovado). **I4a/I4a.1 concluído e encerrado tecnicamente** (`APPROVED` na [reauditoria final](docs/I4A_FINAL_AUDIT.md), [auditoria](docs/I4A_AUDIT.md), [correções](docs/I4A_REVIEW_FIXES.md); 182 casos sintéticos de qualidade: 67 I4a + 85 Claude Code + 30 rodada residual; 554 no total; validação sintética complementar `35/35` fornecida pelo operador; versionado em `49110fa`); **I4b/I4b.1 tecnicamente concluído e aprovado** (`APPROVED` na [auditoria final](docs/I4B_FINAL_AUDIT.md), versão 0.5.0; 554 + 128 + 45 = 727 testes aprovados; 6 achados `RESOLVED`, I4B-06 `RESOLVED WITH ACCEPTED LIMITATION`, 5 lacunas tratadas, nenhum novo bloqueador; dívidas opcionais aceitas; versionado em `aac8c10`; sem julgamento de CA-*) |
| I5 — Reprodução e dashboard | Interface local, player, catálogo, gráficos e resultados de critérios | RF-06/11, seek/pausa, arquivos inválidos tratados; acesso restrito local; sem conexão externa | I5a (backend loopback somente leitura) implementado e auditado, `APPROVED WITH MINOR CHANGES` ([autorização](docs/I5_AUTHORIZATION.md), [plano](docs/I5_PLAN.md), [relatório](docs/I5A_IMPLEMENTATION_REPORT.md), [auditoria](docs/I5A_AUDIT.md)); I5a/I5a.1 tecnicamente concluído e aprovado (`APPROVED`, [auditoria final](docs/I5A_FINAL_AUDIT.md), 4/4 achados `RESOLVED`, zero novos achados, 921 testes aprovados; [correções](docs/I5A_REVIEW_FIXES.md)); versão 0.5.0, versionamento do incremento pendente; I5b encerrado documentalmente; metadados vigentes 0.6.0; versionamento Git pendente; I6 não autorizado |
| I6 — Experimento integrado | Protocolo de 10 min em 1080p/60 FPS com simulador civil, relatório e documentação | Resultado por CA-01 a CA-09; falhas/inconclusões registradas; ajustes aprovados antes de nova rodada; três repetições propostas para repetibilidade | Não autorizado; depende de I5 e autorização específica do experimento |

Não há etapa de controle, coleta de eventos, integração militar ou treinamento de modelos. Diretórios históricos não constituem entregas futuras.

## Incremento I1 — implementado no escopo autorizado

**Objetivo:** estabelecer contratos de sessão e catálogo utilizáveis e testáveis sem gravar tela, chamar FFmpeg, consultar sensores, abrir dashboard ou acessar controle.

**Escopo técnico:**

1. Configuração simples em JSON com raiz local de sessões, monitor/região, FPS, duração, perfil de vídeo e parâmetros de recursos/disco; valores de exemplo para o ambiente informado, sem persistir segredos. Sem framework de configuração.
2. Validação numérica, de limites de região e de caminhos. Testes usam geometria de monitores fornecida como fixture; descoberta real de monitores fica para I2.
3. Manifesto `schema_version=1`: identificador único, criação UTC, estado `created`, configuração efetiva e campos opcionais para etapas futuras. Não declarar gravação concluída nem inventar versões de ferramentas não consultadas.
4. Session Storage com criação sem sobrescrita, escrita JSON por temporário e substituição no mesmo diretório, leitura validada e referências relativas confinadas à raiz. Usar diretórios temporários nos testes.
5. CLI implementada: `validate-config`, `create`, `list`, `show`. A criação é apenas registro em estado `created`; não inicia captura. Comandos e códigos de saída documentados no README.
6. Catálogo por varredura de manifestos: saída determinística, sessões inválidas identificadas, versão desconhecida preservada e nenhuma alteração como efeito de leitura.
7. Testes automatizados significativos com biblioteca padrão e pytest existente, se disponível; sem instalação. Atualizar documentação de uso e registro com resultados reais.

**Critérios de saída de I1:**

- Aceitar exemplos válidos de ambos os monitores e converter regiões relativas para globais corretamente; rejeitar dimensões não positivas, região fora dos limites, FPS/duração inválidos e orçamento incoerente.
- Criar e reler manifesto v1 em diretório temporário, com campos obrigatórios, identificador único e sem sobrescrever sessão existente.
- Listar catálogo contendo sessão válida, JSON malformado e versão desconhecida sem perder acesso à válida; fornecer diagnósticos claros e retorno de erro em operação individual inválida.
- Rejeitar referências que escapem da raiz, incluindo travessia e links simbólicos externos. Leitura não altera bytes dos manifestos.
- Simular falha na gravação/substituição do manifesto e preservar a versão anterior íntegra; não prometer recuperação de perda de energia.
- Executar testes sem GPU, display, rede, sensores, FFmpeg ou dados privados; nenhum subprocesso gravador iniciado; nenhuma dependência instalada.
- Revisar alterações e registrar comandos/resultados; entregar para revisão sem commit.

**Rastreabilidade:** I1 atende à base de RF-02/04/05/10, RNF-02/04/06/08/09 e RES-05 a RES-10. Não conclui RF-01 ou CA-01 a CA-09 integralmente. Falhas de captura e processos pertencem a I2/I3.

**Fora de I1:** captura, reprodução, análise de vídeo, sensores, framework de dashboard, remux, migrações de esquema e exclusão automática de sessões. Não há criação de vídeo nem experimentos reais nesse incremento.

**Verificação de saída:** os casos acima foram implementados nos testes de configuração, armazenamento e CLI, incluindo ambos os monitores, colisão de UUID, manifesto malformado/versão desconhecida, travessia/links simbólicos, escrita parcial, falha de sincronização/substituição e leituras sem mudança de bytes/mtime. Resultados e comandos estão no registro de desenvolvimento. A entrega técnica de I1 não equivale à aprovação humana ou à conclusão integral dos requisitos do MVP.

## Validações posteriores

Começar por testes sintéticos e falhas simuladas; depois captura curta autorizada; por fim experimento de 600 s com simulador e relatórios. Evidências do benchmark sintético do usuário permanecem separadas dessas validações. Os limiares numéricos em [requisitos](docs/REQUIREMENTS.md) são propostas pendentes de aprovação e medição.

## Entrega de I2 e limites

`record --config ... --duration 30 --confirm-capture` é operação em primeiro plano: termina pela duração de vídeo configurada ou solicitação Ctrl+C/SIGTERM. Não há daemon nem comando que sinalize PID gravado em disco. Preflight verifica ferramentas/encoder e MSS confere a geometria atual sem capturar pixels. Manifesto v2 é exclusivo das novas gravações; registros administrativos v1 continuam intactos.

O lock é por raiz de sessões; sessões ativas/incompletas ou com encerramento não confirmado bloqueiam nova gravação nessa raiz, sem reparo automático. Saída MKV preservada, diagnóstico limitado, sem áudio/remux. `completed` exige finalização normal e inspeção básica H.264/dimensões/duração por FFprobe; não comprova todos os critérios CA, taxa efetiva ou decodificação completa.

### Validação prática de 10/12/2026 — evidência fornecida pelo usuário, não reproduzida pelo agente

Sessão `049240bd-42d3-4ec2-8378-1224f3e2d6b1`, schema v2, aplicação 0.2.0, Python 3.12.3, MSS 10.2.0, FFmpeg/FFprobe 6.1.1 e RTX 4060 8 GB. Configuração local em `configs/local/record.json`: display `:1`, DP-2, região (1920,0,1920,1080), `sessions_root=../../data/sessions`; NVENC configurado em p4/CQ 23, 60 FPS nominais. O ajuste resolveu a falha de conexão MSS em `:0`, sem alteração de código.

| Item | Evidência fornecida ou derivada | Limite da conclusão |
| --- | --- | --- |
| Captura e duração | Solicitados e obtidos 30 s, 1920 × 1080, H.264; monitor correto segundo o operador | Uma sessão curta, sem novo exame de vídeo pelo agente |
| Finalização | `completed`, `duration`, rc 0, `forced=false`; diagnóstico com 0 bytes | Tempo total 30,382924 s não isola a parada; critério ≤ 10 s não é certificado por esse valor |
| Decode | Decodificação integral externa por CPU retornou 0, sem erros reportados | Manifesto original permanece `decode_checked=false`; não foi atualizado retroativamente |
| Contagem | 1785 frames; 59,50 FPS estimados; diferença de 15 frente a 1800, ou 0,8333% | Déficit não prova perda; ausência de duplicações não foi demonstrada; PTS não analisados aqui |
| Arquivo | 74.586.272 bytes; média calculada de 19,89 Mbps | Média do arquivo inclui contêiner, não mede bitrate instantâneo ou custo computacional |
| Qualidade percebida | Entrada do jogo nos primeiros 5–10 s; restante satisfatório e reprodução percebida como equivalente | Relato qualitativo; não substitui métricas nem prova ausência de impacto |

I2.1 implementou aviso de divergência entre display configurado e `$DISPLAY` e erro MSS que nomeia o display consultado, sem troca automática. Resolução dinâmica do display permanece futura. Não alterar silenciosamente o display ou a região selecionada. A proteção de `configs/local/record.json` foi reconfirmada pelo agente via `.gitignore:66:/configs/local/`, sem leitura da configuração privada.

Pendências reais após o encerramento de I2/I2.1: pendências A, B e C e a melhoria futura da barreira sintética do MSS registradas no [registro](docs/DEVELOPMENT_LOG.md), sem implementação; revalidação experimental com captura curta autorizada após as alterações de I2.1; evidência isolada de parada para avaliar esse limiar e validações posteriores de recursos, timestamps, duplicações e repetibilidade conforme seus incrementos. A sessão de 30 s não valida integralmente CA-01 a CA-09 ou o experimento de 600 s. Os registros anteriores no log sobre captura pendente são históricos e foram superados pelo relato do operador, sem atribuir a execução ao agente.

## Entrega de I3 — recursos, armazenamento e resiliência

Autorizado com as decisões D1–D10 (registradas no [registro](docs/DEVELOPMENT_LOG.md)): psutil já instalado, `nvidia-smi -lms` contínuo, manifesto v3, parada protetiva `completed` com motivo próprio, preflight de espaço sem criar sessão, correção das pendências A e B, `fsync` do JSONL no fechamento, guarda conservadora quando a medição falha persistentemente, orçamento excedido registrado e validação real condicionada.

Entregue e tecnicamente aprovado em escopo sintético (auditoria independente `APPROVED`, evidência fornecida pelo usuário; commit `6d2d41f`): `resources.py` (telemetria e guarda), integração ao ciclo de vida, manifesto v3, código de saída 3, pendências A/B/C tratadas, 88 casos sintéticos de I3 e 25 regressões de I3.1 (113 novos testes; 372 no total; achados `I3-01` a `I3-08` de [I3_REVIEW_FIXES.md](docs/I3_REVIEW_FIXES.md)). `monitoring.resources.status="complete"` descreve a conclusão da escrita dos registros em `resources.jsonl`, não a disponibilidade integral das métricas; `experimental_evaluation` permanece `"not_evaluated"`. Fora do I3/I3.1 e registrados como dívida técnica/etapas futuras sem implementação: recuperação explícita de sessões presas, consolidação global de barreiras sintéticas em `tests/conftest.py`, resolução dinâmica de display, tratamento de montagens travadas, VRAM por processo, Quality Analyzer, relatórios, dashboard e o experimento de 600 s.

### Validação operacional e encerramento formal de I3/I3.1 — evidências fornecidas pelo operador humano, não reproduzidas pelo agente

As validações operacionais em hardware real foram aprovadas pelo operador humano, concluindo formalmente **I3 e I3.1** (detalhamento completo no [registro](docs/DEVELOPMENT_LOG.md)):

- **Gravação operacional de 60 s (preliminar, aprovada):** manifesto v3 `state="completed"`, `stop_reason="duration"`, FFmpeg rc `0`, CLI rc `0`, `forced=false`, `shutdown_seconds=null`, `experimental_evaluation="not_evaluated"`; H.264 1920 × 1080, 60,0 s, 60 FPS nominais, **3.578** de 3.600 quadros esperados (diferença de **22 quadros**, ≈ 99,39%, não classificáveis como descartados ou duplicados sem evidência adicional), ≈ 139 MB, decodificação completa com retorno `0` e `ffmpeg.log` vazio; `resources.jsonl` com 60 amostras periódicas + 1 final, **cobertura temporal observada de 98,4%**, 8 campos reais do `nvidia-smi` (rc `0`), guarda sem degradação e sem processos residuais (`PGREP=1`).
- **Teste de encerramento manual por `Ctrl+C` (aprovado — sessão `ebbc209f-b79e-4b28-9221-eab41cfac56a`):** manifesto v3 `state="completed"`, `stop_reason="user"`, `stop_requested=true`, **`shutdown_seconds=0.26381001200002174`**, `returncode=255` (não usado isoladamente como prova de integridade), `forced=false`, CLI `EXIT=0`, `PGREP=1` sem processos residuais; H.264 1920 × 1080, 29,35 s, 1.746 de 1.761 quadros nominais (diferença de 15 quadros não classificável como descarte ou duplicação sem evidência adicional), 70.217.624 bytes, **decodificação completa por CPU `DECODE=0`** e `ffmpeg.log` vazio; `resources.jsonl` com `status="complete"`, 32 registros (30 esperadas, 29 escritas, `missed=0`, `final_samples=1`, `temporal_coverage=0.966667`, `collector_errors=0`, resumo consistente com o manifesto; CPU da árvore com 28/29 válidas — disponibilidade 96,5517%, cobertura efetiva 93,3333%, sem inferir a causa da amostra indisponível — e demais métricas 29/29 válidas; `gpu_returncode=0`, `gpu_unsupported_fields=[]`); guarda `stopped` (`degraded=false`, `failed_checks=0`, `trigger=null`), `preflight_free_bytes=163431092224`, `min_free_bytes_observed=163359080448`, `exceeded=false`.
- **Limitações obrigatórias mantidas:** todas as evidências operacionais foram fornecidas pelo operador humano e não reproduzidas pelo agente; o **CA-04 integral** permanece pendente; o tempo observado de encerramento (`0,26381001200002174 s`) atende ao limite de 10 s do **CA-07** **nesta sessão**, sem representar validação de todos os cenários; o **experimento de 600 s** permanece pendente; `experimental_evaluation` permanece `"not_evaluated"`; valores ausentes de consumo computacional não são inferidos.
- **Próximo incremento:** **I4 — Qualidade e relatórios**, dividido em I4a (concluído; ver seção seguinte) e I4b (autorizado e implementado; ver seção I4b). Melhorias opcionais e recuperação explícita permanecem registradas como dívida técnica.

## Entrega de I4a — Quality Analyzer (encerrado tecnicamente com I4a.1, parecer `APPROVED`)

Autorizado em 2026-12-10 com as decisões D1–D7 do planejamento do I4 (baseline `ee4ad5f`, 372 testes). Entregue em escopo sintético:

- `src/neuropilot_local/quality.py`: núcleo genérico `analyze_video` (qualquer arquivo de vídeo, expectativas explícitas) e `analyze_session` (expectativas derivadas do manifesto imutável; escreve somente `quality.json` de forma atômica).
- Comando `analyze --root <raiz> <session_id> [--replace]`: código 0 quando a análise é gravada (qualquer veredito), 1 em erro; recusa sessões v1, sessões não encerradas, raiz ocupada por gravação/análise e `quality.json` existente sem `--replace`.
- Quatro conceitos separados: integridade, completude, conformidade e reprodutibilidade (`passed`/`failed`/`inconclusive` com justificativa). SHA-256 só identifica o conteúdo. Pacotes (ordem de decodificação) e quadros (ordem de apresentação) são relatados separadamente. Lacunas de timestamps e quadros idênticos são descritos, nunca classificados como descartados ou duplicados. Nenhum critério CA é julgado.
- 67 casos sintéticos novos (439 no total) e validação fora da suíte com FFmpeg real em vídeos sintéticos gerados em CPU (25/25 verificações).
- Fora do I4a: relatórios consolidados (entregues posteriormente no I4b) e avaliação de CA-01 a CA-05/CA-09 (permanece pendente e não implementada no I4b), gráficos e dashboard (I5), análise das gravações reais pelo operador (depende de autorização).

### I4a.1 — hardening do Quality Analyzer (encerrado tecnicamente, parecer `APPROVED`)

Após a auditoria do I4a (`APPROVED WITH MINOR CHANGES`: 0 CRITICAL, 0 HIGH, 3 MEDIUM, 5 LOW; relatório completo em [I4A_AUDIT.md](docs/I4A_AUDIT.md)), o usuário autorizou correções pontuais dos achados `I4A-01` a `I4A-08` ([correções](docs/I4A_REVIEW_FIXES.md)). Na primeira rodada (Claude Code, 85 regressões, 524 testes, validação sintética real 35/35): ausência de evidência sempre `inconclusive`, completude só com duração de cabeçalho, executor `limited_run` com limites de memória/saída/core e ambiente sanitizado, classificação de falhas das ferramentas, origem aberta sem seguir links e lock sem mascarar erros de segurança, validação dos parâmetros da API, mensagens e documentação consistentes e regressões isoladas. Na rodada residual (Antigravity, +30 regressões, **554 testes**): cobertura de completude considerando `first_pts` em `Fraction` exato, teto absoluto `decode_timeout_max` (3600 s) independente dos metadados e proteção de `stdout` em filho encerrado por sinal, tratamento de erros/falhas na passagem de pacotes (e omissão sem stream de vídeo), revalidação de symlink antes da escrita atômica e `st_ctime_ns`, inclusão de `path.absolute()` na normalização e divergência de `expectations`/`context` como `inconclusive`, mensagem específica de `KeyboardInterrupt` no `analyze`, reconciliação de `docs/REQUIREMENTS.md` e endurecimento das barreiras (`mss.exception`, `shutil.disk_usage`).

Na reauditoria independente final ([I4A_FINAL_AUDIT.md](docs/I4A_FINAL_AUDIT.md)), **I4a/I4a.1 recebeu parecer `APPROVED`** (0 bloqueadores, 8/8 achados originais resolvidos, 554 testes aprovados com `-W error`, baseline `ee4ad5f` preservada). Na validação sintética complementar pós-rodada residual (`scripts/i4a_synthetic_validation.py`, **evidência fornecida pelo operador humano, não reproduzida pelo agente**), todas as **35/35 verificações efetivas** foram aprovadas e foi registrado 1 item informativo (`2.41 s` para 10 s de vídeo 1080p60 sintético em CPU), confirmando `SIGXFSZ` `(-25, 0)` no limite de saída. I4a/I4a.1 foi versionado e enviado em `49110fa`; naquele encerramento, I5 e I6 ainda não estavam autorizados.

## Entrega de I4b — Report Builder (tecnicamente concluído e aprovado com I4b.1)

Autorizado em 2026-12-10 ([autorização](docs/I4B_AUTHORIZATION.md): D1–D8 respondidas, ajustes A01–A06 obrigatórios; baseline `49110fa`, 554 testes). Entregue em escopo sintético ([plano consolidado](docs/I4B_PLAN.md), [relatório de implementação](docs/I4B_IMPLEMENTATION_REPORT.md)):

- `src/neuropilot_local/report.py` e comando `report --root <raiz> <session_id> [--replace]`: consolidação offline e somente leitura de `manifest.json`, `quality.json` e `resources.jsonl` em `report.json` (canônico) e `report.md` (derivado), com estados por artefato, informações ausentes, inconsistências e advertências explícitas.
- Persistência sem transação conjunta: temporários sincronizados, `report.md` e depois `report.json`; interrupções classificadas por fase (código 130); `verify_report_pair()` somente leitura com sete estados.
- Limites de leitura aplicados durante a leitura, recusa de links/FIFOs/arquivos não regulares, allowlist e sanitização de textos.
- 128 casos sintéticos novos (682 no total); versão 0.5.0; módulos protegidos inalterados.
- Fora do I4b: julgamento de critérios CA-* (`experimental_evaluation` permanece `not_evaluated`), gráficos e dashboard (I5), experimento integrado (I6) e geração de relatórios sobre gravações reais pelo agente.

### I4b.1 — correções da auditoria do Report Builder

A auditoria independente ([I4B_AUDIT.md](docs/I4B_AUDIT.md)) emitiu `APPROVED WITH MINOR CHANGES` (0 CRITICAL, 0 HIGH, 2 MEDIUM, 5 LOW). O usuário autorizou o I4b.1 ([correções](docs/I4B_REVIEW_FIXES.md)):

- proveniência de `resources.jsonl` restrita ao schema efetivamente lido, e origem atribuída só quando o arquivo é consolidado (`I4B-01`);
- documentação sem contradições (`I4B-02`);
- booleanos JSON nunca aceitos como `0`/`1` (`I4B-03`);
- contagens somadas após a sanitização (`I4B-04`);
- nomes de métricas fora da allowlist nunca copiados (`I4B-05`);
- leitura limitada do manifesto antes da leitura validada, com resíduo documentado, e limite exato da última linha do JSONL (`I4B-06`);
- `verify_report_pair` com validação de opções, caminho normalizado e `report.json` não rederivável classificado como `invalid_json` (`I4B-07`).

Foram acrescentadas 45 regressões (727 testes), sem alterar os 682 anteriores. A versão permanece 0.5.0. A [auditoria independente final](docs/I4B_FINAL_AUDIT.md) emitiu `APPROVED`, encerrando tecnicamente I4b/I4b.1 sem novo hardening; versionado e enviado em `aac8c10`. As limitações aceitas e dívidas opcionais estão registradas no [encerramento documental](docs/DEVELOPMENT_LOG.md#encerramento-i4b).

## I5a — Backend do dashboard local (tecnicamente concluído e aprovado com I5a.1)

Autorizado em 2026-12-10 ([autorização](docs/I5_AUTHORIZATION.md), decisões Q1–Q8 e ajustes A01–A06 do [plano consolidado](docs/I5_PLAN.md)). Entregue em escopo sintético: comando `dashboard` (loopback, primeiro plano, porta padrão 8765), API `GET`/`HEAD` `/api/v1` (`health`, `about`, `overview`, `sessions`, `sessions/{id}`, `sessions/{id}/media`), projeção allowlisted de `report.json` consistente, dependências opcionais em `requirements-dashboard.txt` e 158 testes novos (885 no total), versão mantida em 0.5.0. Detalhes, desvios e limitações no [relatório de implementação](docs/I5A_IMPLEMENTATION_REPORT.md).

- Fora do I5a: frontend e instalação de Node.js/npm/Playwright/navegadores (I5b), `resources/series`, Markdown bruto, novas análises, julgamento de CA-* e versão 0.6.0.
- [Auditoria independente](docs/I5A_AUDIT.md): `APPROVED WITH MINOR CHANGES` (0 CRITICAL, 0 HIGH, 2 MEDIUM, 2 LOW). O Checkpoint A permanece `INCOMPLETE — Historical evidence unavailable`; o operador aceitou essa limitação histórica.

### I5a.1 — correções da auditoria (tecnicamente concluído e aprovado)

Autorizado em 2026-12-10 ([autorização](docs/I5A_HARDENING_AUTHORIZATION.md), decisões D01–D08), restrito a quatro achados ([correções](docs/I5A_REVIEW_FIXES.md)):

- reconciliação documental (`I5A-01`);
- `Host`/`Origin` coerentes com o endereço loopback efetivamente vinculado, sem distinguir maiúsculas (`I5A-02`);
- falhas do servidor na CLI sem caminhos, credenciais ou stack trace (`I5A-03`);
- nenhuma mensagem ASGI com corpo em respostas a `HEAD`, inclusive nas recusas (`I5A-04`).

Foram acrescentadas 36 regressões (921 testes), sem alterar os 885 anteriores; versão mantida em 0.5.0, sem novas dependências.

**I5a/I5a.1 tecnicamente concluído e aprovado**, versão **0.5.0**, conforme a [auditoria independente final](docs/I5A_FINAL_AUDIT.md), parecer **`APPROVED`**: **4/4 achados `RESOLVED`** (`I5A-01` a `I5A-04`), **zero novos achados** e nenhuma nova rodada de hardening. O auditor reproduziu independentemente **`921 passed in 8.69s`** com `-W error` (727 anteriores ao I5a + 158 I5a + 36 I5a.1), confirmando a preservação das dependências e arquivos protegidos. Felipe Sembay aceitou formalmente essa reprodução e a execução do operador (`921 passed in 9.10s`) como suficientes para esta consolidação documental; a tentativa anterior do Codex permanece `INCOMPLETE`, após 57 aprovações e bloqueio em `test_health`, com causa raiz não confirmada e sem reprodução do bloqueio no terminal nativo. Não houve nova execução de pytest nesta retomada. O Checkpoint A permanece **`INCOMPLETE — Historical evidence unavailable`**, com aceitação humana formal (D01), sem recuperação de evidência histórica. Limitações remanescentes preservadas conforme a auditoria final e o [registro de encerramento](docs/DEVELOPMENT_LOG.md#encerramento-i5a). **Versionamento do I5a/I5a.1 permanece pendente de aprovação humana; I5b encerrado documentalmente; I6 permanece não autorizado; `experimental_evaluation = not_evaluated`.**

## I5b — Interface administrativa local encerrada

**Estado vigente do I5b:** I5b está encerrado documentalmente, com auditoria independente `APPROVED`. A versão vigente dos metadados é 0.6.0. I6 e o versionamento em Git permanecem sujeitos a autorização específica. Catálogo, detalhes, integridade, recursos, reprodução condicionada à disponibilidade e informações da instância são oferecidos pelo dashboard local somente leitura. Reprodução efetiva em navegador permanece sem validação. O [encerramento](docs/I5B_IMPLEMENTATION_REPORT.md#estado-vigente--close-documental-do-i5b) reúne evidências e limitações aceitas. `experimental_evaluation` permanece `not_evaluated`.
