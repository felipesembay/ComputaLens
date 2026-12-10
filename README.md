# NeuroPilot

Plataforma local de pesquisa, gravação, reprodução e análise de sessões de pilotagem humana em simuladores esportivos civis. Prioriza qualidade dos dados, reprodutibilidade experimental, eficiência computacional, privacidade e documentação técnica.

## Escopo aprovado do MVP

Gravar vídeo de sessões manuais com monitor e região configuráveis; gerenciar início, parada e falhas; manter catálogo local e manifestos JSON versionados; reproduzir gravações; analisar sua qualidade técnica; monitorar CPU, GPU, RAM e armazenamento; produzir relatórios e um dashboard local de reprodução e análise. Testes automatizados e documentação dos experimentos fazem parte das entregas.

O MVP exclui coleta de eventos de controle, emissão ou injeção de comandos, controle autônomo, simuladores militares e treinamento de modelos de pilotagem autônoma. O reconhecimento do controle pelo sistema não amplia esse escopo.

## Estado e proveniência

**Observado pelo agente:** ambiente virtual em `neuropilot/` com Python 3.12.3 e pytest 9.2.0; `requirements.txt` com versões fixadas; vídeo `tests/output/test_nvenc.mp4` preservado. I1.1/R-01 está no commit `dcb6795`. A implementação I2 adiciona gravador e ciclo de vida com testes sintéticos. FFmpeg/FFprobe 6.1.1-3ubuntu5 foram consultados; a inspeção e o encerramento foram exercitados com vídeo sintético em CPU. A captura real X11/NVENC ainda não foi executada pelo agente.

**Fornecido pelo usuário, não reproduzido pelo agente:** Ubuntu 24.04/X11, Python nativo 3.12.3, RTX 4060 com 8188 MiB de VRAM, driver 580.196.07 indicando compatibilidade CUDA 13.0, aproximadamente 32 GB de RAM, 152 GiB livres no SSD NVMe no diagnóstico inicial, FFmpeg 6.1.1, Codex CLI 0.175.0 e Bubblewrap 0.9.0. O usuário validou `pip check` e importações de OpenCV, MSS, Pygame, evdev, NumPy, Pandas e PyArrow. O agente observou Python 3.12.3 e comandos de leitura/Git funcionando em verificações anteriores; isso não valida captura no sandbox.

**Benchmark fornecido pelo usuário:** FFmpeg/H.264 NVENC, 1920 × 1080, 60 FPS, 10 s, 600 frames, 425 FPS de processamento, speed 7.04x, preset p4, CQ 23, 25.328.802 bytes; FFprobe confirmou H.264. É um benchmark sintético e não comprova desempenho com o simulador em execução. Os 425 FPS não são a taxa de quadros do vídeo.

**Evidência fornecida pelo usuário, não reproduzida pelo agente — captura real de 10/12/2026 (I2):** sessão `049240bd-42d3-4ec2-8378-1224f3e2d6b1`, display `:1`, DP-2, região (1920,0,1920,1080), vídeo H.264 de 30 s, 1785 frames e 74.586.272 bytes. Estado `completed`, motivo `duration`, returncode 0, sem encerramento forçado; diagnóstico vazio e decode integral externo por CPU com retorno 0, sem erros reportados. Não foi uma captura realizada ou reinspecionada pelo agente. O manifesto original mantém `decode_checked=false`, referente à inspeção básica interna; a evidência de decode externo é registrada separadamente, sem alterar o experimento.

**Evidências fornecidas pelo operador humano, não reproduzidas pelo agente — validações operacionais do I3/I3.1 (10/12/2026):** (1) gravação de 60 s (`completed`/`duration`, FFmpeg rc `0`, CLI `0`, `forced=false`, `shutdown_seconds=null`, H.264 1080p, 3.578/3.600 quadros — 22 de diferença sem classificação como descarte/duplicação —, ≈ 139 MB, decode `0`, `ffmpeg.log` vazio, 60 amostras periódicas + 1 final, cobertura temporal de 98,4%, 8 campos do `nvidia-smi` válidos, guarda sem degradação, `PGREP=1`); e (2) teste de encerramento manual por `Ctrl+C` (sessão `ebbc209f-b79e-4b28-9221-eab41cfac56a`, manifesto v3, `completed`/`user`, `stop_requested=true`, `shutdown_seconds=0.26381001200002174`, `returncode=255`, `forced=false`, `EXIT=0`, `PGREP=1`, H.264 1080p, 29,35 s, 1.746/1.761 quadros — 15 de diferença sem classificação como descarte/duplicação —, 70.217.624 bytes, decode integral por CPU `DECODE=0`, `ffmpeg.log` vazio, `resources.jsonl` `complete` com 29/30 amostras e `temporal_coverage=0.966667`, CPU da árvore 28/29 válidas sem inferir causa e demais métricas 29/29 válidas, guarda `stopped` sem degradação e `exceeded=false`). Permanecem pendentes: CA-04 integral, validação de CA-07 em cenários adicionais e experimento de 600 s; `experimental_evaluation` permanece `not_evaluated`.

## Configuração de monitores fornecida

| Monitor | Índice MSS | Resolução | Origem global X11 |
| --- | --- | --- | --- |
| DP-2, principal | 1 | 1920 × 1080 | left=1920, top=0 |
| HDMI-0, secundário | 2 | 1920 × 1080 | left=0, top=0 |

A seleção deve ser configurável. Índices MSS são referências de diagnóstico, não identificadores fixos nem índices diretamente reutilizáveis no FFmpeg. A configuração efetiva deve resolver a região para coordenadas globais X11.

## Estrutura e documentação

O pacote `src/neuropilot_local/` contém configuração, manifesto, armazenamento e CLI. `configs/i1.example.json` é um exemplo sanitizado; `tests/` contém testes sintéticos. Os diretórios existentes `src/capture/` e `src/utils/` podem apoiar implementação futura. `src/controller/` e `src/dataset/` são reservas históricas sem função no MVP. `data/`, `logs/`, `models/`, `checkpoints/`, saídas de testes e `neuropilot/` ficam fora do Git; pastas de modelos não autorizam treinamento. O Git não preserva diretórios vazios.

`recorder.py` encapsula FFmpeg/FFprobe, `session.py` coordena a gravação em primeiro plano e `resources.py` contém telemetria de recursos e a guarda de armazenamento (I3). A aplicação usa biblioteca padrão, a instalação MSS já existente para consultar geometria de monitores, psutil já fixado em `requirements.txt` e o `nvidia-smi` do driver; não passa frames por Python. Versão local da aplicação: 0.3.0. Nenhuma dependência foi instalada.

- [Orientações para agentes](AGENTS.md)
- [Roadmap e primeiro incremento](ROADMAP.md)
- [Arquitetura e contratos propostos](docs/ARCHITECTURE.md)
- [Requisitos numerados e critérios mensuráveis](docs/REQUIREMENTS.md)
- [Evidências e histórico](docs/DEVELOPMENT_LOG.md)

## Executar I1 sem instalar dependências

Executar a partir da raiz do repositório, com o ambiente virtual existente:

```bash
PYTHONPATH=src neuropilot/bin/python -m neuropilot_local --help
PYTHONPATH=src neuropilot/bin/python -m neuropilot_local validate-config --config configs/i1.example.json
PYTHONPATH=src neuropilot/bin/python -m neuropilot_local create --config configs/i1.example.json
PYTHONPATH=src neuropilot/bin/python -m neuropilot_local list --root data/sessions
PYTHONPATH=src neuropilot/bin/python -m neuropilot_local show --root data/sessions UUID_DA_SESSAO
```

`UUID_DA_SESSAO` deve ser substituído pelo identificador retornado por `create`. Esse comando grava somente `manifest.json` em um novo diretório UUID v4, com timestamp UTC e estado `created`. Não há vídeo, coleta ou processo externo. Os exemplos de `create` acima são instruções de uso; nesta entrega sua execução foi testada apenas com dados sintéticos em diretórios temporários.

`validate-config` imprime a configuração efetiva sem criar diretórios. A raiz relativa é resolvida a partir do arquivo JSON; `--root` relativo é resolvido a partir do diretório de execução. A configuração exige todos os campos do exemplo, rejeita campos desconhecidos, chaves JSON duplicadas e números não finitos. Largura/altura devem ser positivas e pares para o perfil H.264; FPS é inteiro positivo, duração e intervalo são positivos finitos; CQ vai de 0 a 51, preset de p1 a p7. Só o perfil declarado `h264_nvenc` é aceito; sua disponibilidade não é consultada em I1. Não se mede espaço livre nesta fase: valida-se apenas a coerência do orçamento.

`list` retorna array JSON em ordem de identificador, com status `valid` ou `invalid` e diagnóstico por entrada. Raiz ausente equivale a catálogo vazio, sem criá-la. `show` retorna o manifesto validado. Nenhuma leitura repara ou migra arquivos. Códigos de saída: **0** para sucesso (incluindo catálogo com entradas inválidas), **1** para erro de operação/validação, **2** para erro de sintaxe da CLI; ajuda retorna **0**. Dados saem em stdout; erros de operação em stderr.

Em I1.1, argumentos `--root` e `--config` vazios, somente com espaços ou contendo caractere nulo são rejeitados com código 1 antes da conversão para `Path`. `.` continua válido quando explícito. Espaços nas extremidades de caminhos não vazios são preservados literalmente; não há remoção silenciosa. Arquivos regulares soltos na raiz são intencionalmente ignorados pelo catálogo; diretórios e links simbólicos são inspecionados e sinalizados quando inválidos.

CLI e manifestos usam escapes JSON ASCII (`ensure_ascii=True`). `json.loads` recupera o conteúdo Unicode original, incluindo os nomes representados por `surrogateescape` em sistemas POSIX. Assim, um diretório com nome não UTF-8 é diagnosticado sem impedir a listagem das sessões válidas e sem substituir bytes por caracteres de reposição.

Raízes com links simbólicos ou componentes existentes que sejam arquivos são rejeitadas. Referências de artefatos devem ser relativas e internas à sessão; links simbólicos não são aceitos. A raiz absoluta é registrada no manifesto, portanto mover um catálogo exige estratégia explícita de relocação, ainda não implementada. Use armazenamento local sob controle do usuário, sem alterações concorrentes de caminhos por outros processos.

A configuração e o armazenamento aplicam a mesma normalização lexical, após verificar componentes inseguros do caminho original. Essa normalização não é resolução de links simbólicos; no ambiente Ubuntu/Linux, a raiz normalizada usa uma única barra inicial. Manifestos devem conter exatamente essa forma absoluta, sem aliases com `.`, `..`, barras repetidas ou barra final não raiz; leitura e atualização rejeitam formas divergentes sem repará-las. Referências de artefatos podem apontar para arquivos ainda ausentes, mas seus ancestrais existentes devem ser diretórios.

A API `write_manifest` substitui somente registro existente e válido. Sessões ausentes, órfãs, corrompidas, de versão desconhecida ou com raiz incompatível não são criadas/reparadas por atualização. Só `create` inicializa registros. Falha ao limpar um temporário mantém a exceção original e acrescenta diagnóstico via nota e logging; pode restar temporário para revisão manual.

## Gravação mínima I2

Confirme a região e o display no JSON antes de iniciar. Não presuma `:0`: confira o display da sessão gráfica ativa com `echo $DISPLAY` (no Ubuntu 24.04/GDM ele pode ser `:1`) e ajuste explicitamente a configuração local. O exemplo histórico seleciona DP-2/MSS 1, origem global (1920,0), 1920 × 1080 e display `:0`. A geometria atual consultada com MSS deve coincidir; divergência é recusada, sem seleção silenciosa de outro monitor. Display exige formato local `:N` ou `:N.S`. Só a operação `record` aplica limites de integração: origem não negativa em int32, dimensões até 16384, FPS de 1 a 240 e duração de até 86400 s. Os limites não garantem capacidade do encoder ou desempenho.

```bash
PYTHONPATH=src neuropilot/bin/python -m neuropilot_local record --help
PYTHONPATH=src neuropilot/bin/python -m neuropilot_local record --config configs/local/record.json --duration 30 --confirm-capture
```

O segundo comando captura a tela de verdade e deve ser usado somente quando a região puder ser gravada. `--confirm-capture` é obrigatório. `--duration` substitui a duração apenas na sessão; não altera o JSON. O comando permanece em primeiro plano e encerra pela duração do vídeo ou por Ctrl+C/SIGTERM; originalmente em I2 criava sessão v2 e, desde I3, cria sessão monitorada **v3** (veja a seção I3 abaixo). `create` continua gerando apenas registro administrativo v1; não existe migração nem gravação em registro v1 preexistente.

### Configuração local usada na validação de 10/12/2026

O operador confirmou falha de conexão MSS em `:0` e sucesso em `:1`. A captura funcionou após criar `configs/local/record.json`, mantendo o código-fonte inalterado. Esse arquivo contém uma configuração completa com os demais campos do exemplo; os dois ajustes relatados foram:

```json
{
  "display": ":1",
  "sessions_root": "../../data/sessions"
}
```

O trecho acima mostra apenas os campos ajustados e não substitui a configuração completa. `sessions_root` relativo é ancorado no diretório do arquivo JSON: de `configs/local/`, `../../data/sessions` aponta para `data/sessions/` na raiz do projeto. Já o exemplo em `configs/` usa `../data/sessions`. Copiar o mesmo texto relativo para um nível diferente muda o destino; `--root` da CLI, por sua vez, é relativo ao diretório de execução. O exemplo versionado permanece em `:0`, como referência histórica, e não foi alterado nesta consolidação.

O display é local à sessão X11 e deve ser confirmado antes de reutilizar a configuração; `:1` é o valor validado nesse experimento, não um padrão universal. `git check-ignore -v configs/local/record.json` confirmou a regra `.gitignore:66:/configs/local/`. A configuração local permanece privada e não deve ser adicionada à força ao Git. O agente não leu nem alterou seu conteúdo nesta consolidação.

Desde I2.1, `record` compara o display configurado com `$DISPLAY`, tratando `:N` e `:N.0` como equivalentes. Havendo divergência, emite aviso em stderr antes da mensagem de autorização; se a consulta MSS falhar, o erro informa o display configurado consultado e, quando houver, a divergência com `$DISPLAY`. O display configurado continua sendo o único usado: não há fallback nem troca automática. Resolução dinâmica do display permanece não implementada; qualquer evolução deve preservar a região autorizada e evitar troca silenciosa de display/monitor.

Artefatos privados em `data/sessions/<UUID>/`: `manifest.json`, `recording.mkv` (H.264 NVENC, sem áudio, cursor X11 desativado por `-draw_mouse 0`) e `ffmpeg.log` com os últimos 64 KiB de diagnóstico. O arquivo MKV é mantido como saída desta fase; não há remux ou exclusão automática. FFmpeg recebe argumentos separados, sem shell, `-n` para evitar sobrescrita e sem fallback silencioso para CPU. A presença de `h264_nvenc` na lista de encoders não comprova disponibilidade real da GPU; falha de inicialização gera sessão `failed` e diagnóstico. A referência `video` só entra no manifesto depois que o processo FFmpeg foi criado; falha de spawn registra apenas `ffmpeg.log`.

Estados v2: `created → recording → stopping → completed`, ou `failed`/`interrupted` conforme a falha. `completed` exige encerramento normal e FFprobe confirmando um stream H.264, dimensões e duração positiva. A inspeção registra `decode_checked=false`; não equivale a decodificação completa, medição da taxa efetiva ou aprovação dos critérios experimentais. Parada manual limpa pode resultar em `completed` com duração curta e motivo `user`. Código 255 só é aceito nessa parada explícita, após inspeção válida. Falha entre o spawn e a persistência de `recording` (escrita do manifesto ou thread de diagnóstico) com parada escalonada ou não confirmada gera `created → interrupted`, que bloqueia nova gravação quando o SIGKILL não foi confirmado.

Ctrl+C/SIGTERM solicita SIGINT ao FFmpeg; se necessário, escalona para SIGTERM e SIGKILL. Esperas limitadas a 5 + 3 + 1,5 s; sinais repetidos são ignorados durante esse encerramento limitado no processo principal. SIGKILL não confirmado é memorizado: nova chamada de parada relança o mesmo erro, sem outro ciclo de 9,5 s. Estado forçado ou watchdog não é anunciado como sucesso. `shutdown_seconds` mede o encerramento confirmado; `elapsed_seconds` mede o intervalo observado desde a tentativa de início até o fim da tentativa de encerramento, incluindo inicialização, e não substitui a duração do vídeo. Se não houver confirmação de término, `returncode`/`shutdown_seconds` ficam nulos e não se presume que o processo tenha terminado. A inspeção posterior tem timeout separado de 10 s. Não há comando de parada por PID, daemon ou serviço HTTP.

Um lock de kernel permite apenas um gravador por raiz de sessões, incluindo processos distintos. Raízes diferentes não compartilham esse lock. Sessão ativa/incompleta ou encerramento não confirmado bloqueia outra gravação naquela raiz até revisão explícita; não há recuperação automática em I2. Arquivos parciais são preservados. Se a escrita final falhar, o vídeo pode estar finalizado, mas o catálogo conserva o último estado persistido e o comando falha. Nunca considerar esse estado como sucesso confirmado.

Em I2, `record` retornava 0 em `completed`, 1 em falha (incluindo `interrupted`) e 130 em cancelamento fora da captura; desde I3, os códigos vigentes de `record` incluem também o código **3** para parada protetiva de armazenamento (veja a seção I3 abaixo). Sintaxe inválida retorna 2. Limites de captura, como `--duration` acima de 86400 s, são rejeitados antes da mensagem de autorização. Quando existe resultado final, o manifesto sai em stdout, inclusive em falha; mensagens de operação vão a stderr. Os comandos administrativos mantêm seu comportamento anterior.

## Monitoramento de recursos e proteção de armazenamento (I3)

`record` sempre grava com monitoramento e produz manifesto **v3**. Registros v1/v2 continuam legíveis e intactos, sem migração.

- **Antes de criar a sessão:** espaço livre da raiz de sessões ≥ `storage.min_free_bytes`. Se for menor, ou não puder ser medido, o comando falha (código 1) sem criar sessão.
- **Guarda de armazenamento** (thread própria, verificação a cada 0,5 s): espaço livre abaixo de `storage.reserve_bytes` envia um único SIGINT ao FFmpeg (parada controlada, motivo `storage`). Se o espaço não puder ser medido por 5 s seguidos, a proteção é considerada indisponível e a gravação também é parada (motivo `guard_unavailable`). Falhas transitórias ficam registradas como `degraded`, nunca como funcionamento normal.
- **Telemetria** (thread própria, `resources.sample_interval_seconds`): grava `resources.jsonl` na pasta da sessão com cabeçalho (unidades, fontes, relógios, definições de cobertura e limite de durabilidade), uma amostra por intervalo e resumo. O resumo do JSONL e `monitoring.resources` no manifesto distinguem explicitamente `expected_samples` (esperadas), `attempted_samples` (tentativas de coleta), `written_samples` (`samples`, efetivamente escritas sem erro de E/S), `missed` (perdidas), `valid_samples_by_metric` (válidas por métrica), `temporal_coverage` (`coverage` = escritas / esperadas), `availability_by_metric` (válidas / escritas) e `effective_coverage_by_metric` (válidas / esperadas); denominadores iguais a zero resultam em `null`. Escrita bem-sucedida (`flush` por linha e `fsync` no fechamento, D7) é distinta de garantia absoluta de durabilidade contra perda de energia ou `fsync` do diretório. Métricas: CPU global; CPU e RSS da árvore NeuroPilot (este processo, FFmpeg, nvidia-smi) e do FFmpeg, em % de uma CPU lógica e % da capacidade total; RAM global; GPU por índice via um único `nvidia-smi -lms` contínuo (utilização, memória, temperatura e encoder quando o driver oferece); espaço em disco e tamanho do vídeo. Valor indisponível é `null` com motivo (`not_supported`, `n/a`, `stale`, `warming_up`, `process_gone`, `access_denied`, `error`...), nunca zero. Falha da telemetria nunca muda o resultado da gravação.
- **Orçamento:** `monitoring.budget.exceeded` registra explicitamente vídeo final acima de `video_budget_bytes`, sem interromper a gravação.
- **Conceitos separados:** `state=completed` indica integridade técnica básica (encerramento normal e FFprobe), `stop_reason` indica a causa da parada, `monitoring.resources.status="complete"` descreve a **conclusão da escrita dos registros** (cabeçalho, amostras e resumo em `resources.jsonl` sem timeout da thread ou erro de escrita/loop) — **não** a disponibilidade integral das métricas (avaliada por `valid_samples_by_metric`, `availability_by_metric`, `effective_coverage_by_metric`, `unavailable` e `collector_errors`) — e `experimental_evaluation="not_evaluated"` indica que nenhum critério CA foi julgado.
- `shutdown_seconds` (v3) mede do primeiro pedido de parada até a saída observada; é `null` quando o FFmpeg terminou sozinho pela duração.
- Um Ctrl+C/SIGTERM repetido durante a gravação de estado ou a finalização é adiado: a finalização termina e o manifesto nunca fica preso em `stopping` por esse motivo.

Códigos de `record`: **0** concluída normalmente; **3** vídeo íntegro na inspeção básica, parado pela proteção de armazenamento (critérios experimentais permanecem não avaliados); **1** falha; **130** cancelado antes do início da captura; **2** sintaxe. Avisos de guarda degradada e de sinal adiado vão para stderr.

## Análise offline de integridade técnica do vídeo (I4a)

```bash
PYTHONPATH=src neuropilot/bin/python -m neuropilot_local analyze --root data/sessions <session_id> [--replace]
```

Analisa o vídeo de uma sessão encerrada (manifesto v2 ou v3, inclusive `failed`/`interrupted` com vídeo) sem modificá-lo e grava `quality.json` na pasta da sessão por escrita atômica. O manifesto nunca é alterado. A análise usa o mesmo lock do gravador: é recusada enquanto houver gravação ou outra análise na mesma raiz. Um `quality.json` existente só é substituído com `--replace`, e a nova análise é comparada com a anterior.

O relatório (`schema_version` 1) separa `analysis` (resultado determinístico, com `analysis_digest` SHA-256 canônico), `reproducibility` (comparação com a análise anterior) e `execution` (datas, duração e versão, variáveis). Em `analysis.checks`, cada conceito recebe `passed`, `failed` ou `inconclusive` com justificativa:

- **Integridade:** contêiner legível com stream de vídeo, decodificação completa por CPU (`ffmpeg ... -threads 1 -fps_mode passthrough -enc_time_base:v demux -f framemd5`) sem mensagens de erro e PTS de apresentação estritamente crescentes. O código de saída 0 não basta: arquivos truncados ou corrompidos podem terminar com 0 e mensagens de erro. O SHA-256 identifica o conteúdo e não prova integridade.
- **Completude:** os quadros apresentados cobrem a duração declarada no **cabeçalho** do contêiner (Matroska/WebM e MP4/MOV), medida entre o primeiro e o último quadro apresentado (em aritmética exata `Fraction`), com tolerância de 2 intervalos nominais, ou 0,1 s quando a taxa nominal é desconhecida. Em formatos cuja duração é apenas estimada pelo FFprobe (por exemplo, MPEG-TS), a completude é `inconclusive`: um arquivo truncado estimaria a própria duração truncada. Apresentação que excede a duração declarada também é `inconclusive`. Diferença entre pacotes e quadros é apenas informativa.
- **Conformidade:** codec, resolução e duração frente às expectativas (duração com tolerância de 1 s; não aplicável em parada antecipada ou sessão não concluída, o que torna o item inconclusivo).
- **Reprodutibilidade:** análise repetida da mesma origem com as mesmas ferramentas, expectativas e contexto deve produzir o mesmo digest; sem análise anterior, origem, ferramentas, expectativas ou contexto diferentes, o resultado é inconclusivo.

**Ausência de evidência nunca é veredito sobre o arquivo (I4a.1).** Metadados ausentes (codec, resolução incompleta) e ferramentas que não rodam, não carregam (códigos 126/127), são encerradas por sinal ou limite de recursos, excedem o tempo ou produzem saída não interpretável (em metadados, pacotes ou decodificação) resultam em `inconclusive`. Somente uma recusa do próprio FFprobe/FFmpeg ao ler o arquivo (código de saída positivo) ou mensagens de erro de uma passagem que terminou contam como `failed`. Na reanálise com `--replace`, uma análise sem evidência completa por falha de ferramenta não substitui um `quality.json` anterior válido.

**Limites dos subprocessos** (padrões de `QualityDeps`, validados na criação): 120 s por consulta FFprobe; decodificação com 120 s + 4 × duração declarada, com teto absoluto de 3600 s independente dos metadados do arquivo (`decode_timeout_max`); 4 GiB de espaço de endereçamento por processo (`RLIMIT_AS`); 512 MiB por arquivo escrito, que limita a saída capturada (`RLIMIT_FSIZE`, sem ler `stdout` quando o processo morre por sinal); sem core dump; 4 MiB de stderr lidos de volta (o excedente é marcado como `truncated`); sem stdin, sem shell e sem as variáveis `FFREPORT`/`AV_LOG_*`, que fariam o FFmpeg escrever relatórios próprios. A saída é guardada em arquivos temporários anônimos do sistema, nunca na pasta da sessão. Limites, duração e diagnósticos parciais de cada fase ficam em `execution`, fora do digest. A origem é aberta sem seguir links simbólicos, e trocá-la durante a análise (inclusive por um link para o mesmo arquivo) aborta sem relatório. Parâmetros inválidos da API (`Expectations`, `QualityDeps`, contexto) são recusados antes de qualquer ferramenta.

Indicadores descritivos: intervalos entre quadros (n, mínimo, p5, p50, p95, p99, máximo, média e desvio padrão populacional; percentis por interpolação linear), histograma relativo ao intervalo nominal, intervalos acima de 100 ms, posições da grade nominal sem quadro apresentado, taxa média de apresentação, desvio da contagem frente a duração × taxa nominal e quadros consecutivos idênticos. Esses indicadores não classificam quadros como descartados ou duplicados e não julgam critérios experimentais (CA-*), reservados ao I4b. Métricas ausentes são `null` com motivo. Mensagens das ferramentas são normalizadas (sem caminhos absolutos nem endereços de memória). Em uma única execução com vídeo sintético 1080p60 de 10 s, a análise levou cerca de 2,5 s com uma thread (observação do agente, não é medição de desempenho nem vale para gravações reais).

## Testes e próximo passo

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -p no:cacheprovider
```

Os testes automatizados usam fixtures, diretórios temporários e processos simulados; bloqueiam subprocessos reais e conexões de rede; os testes de gravação também substituem o módulo MSS real. Os testes de I3/I3.1 bloqueiam também psutil, `shutil.disk_usage`, `shutil.which` e `mss`/`mss.exception` reais, usando coletores, relógios e processos falsos. Os 174 casos de I1/I1.1/R-01 foram preservados; I2 acrescentou 54 casos, I2.1 31 regressões, I3 88 casos, I3.1 25 regressões da auditoria, I4a 67 casos e I4a.1 115 regressões da auditoria (85 na rodada inicial do Claude Code + 30 na rodada residual do Antigravity; 554 no total). Os testes do I4a/I4a.1 usam saídas roteirizadas de FFmpeg/FFprobe e bloqueiam `subprocess.run`, `shutil.which`, `shutil.disk_usage`, `mss`/`mss.exception` e as funções de psutil reais (qualquer acesso falha com `AssertionError`). Integrações manuais com FFmpeg/FFprobe reais usaram somente vídeo gerado por CPU, sem tela/GPU/dados privados; evidências no registro de desenvolvimento.

A captura real de 30 s foi realizada e validada pelo operador, que confirmou o monitor correto e qualidade visual satisfatória, incluindo 5 a 10 s iniciais de tela de entrada do jogo. A impressão de reprodução equivalente e de ausência de queda perceptível de qualidade é qualitativa; não comprova ausência de impacto computacional.

A partir dos valores fornecidos, 1785/30 = 59,50 FPS estimados; a diferença de 15 frames frente aos 1800 nominais é 0,8333%, sem comprovar perda ou ausência de duplicação. O tamanho/duração corresponde a aproximadamente 19,89 Mbps médios do arquivo, incluindo contêiner. Os 30,382924 s são tempo total da operação, não tempo isolado de parada. Timestamps, duplicações e consumo de recursos não foram caracterizados nessa evidência. As correções I2.1 dos achados I2-01 a I2-06 da [auditoria](docs/I2_REVIEW_FIXES.md) foram aplicadas e testadas sinteticamente. **I2 e I2.1 estão concluídos**: a auditoria independente emitiu parecer `APPROVED`, sem pendências bloqueadoras, e o usuário autorizou o encerramento formal. O I3 recebeu parecer independente `APPROVED WITH MINOR CHANGES` ([relatório](docs/I3_REVIEW_FIXES.md)) e as oito correções I3.1 (`I3-01` a `I3-08`) foram aplicadas e verificadas com 372 testes sintéticos. Na nova auditoria independente (evidência fornecida pelo usuário), **I3/I3.1 recebeu parecer `APPROVED`**. Após aprovação pelo operador humano das validações operacionais em hardware real (gravação de 60 s e teste de encerramento manual por `Ctrl+C` na sessão `ebbc209f-b79e-4b28-9221-eab41cfac56a`, evidências registradas no [registro](docs/DEVELOPMENT_LOG.md) e não reproduzidas pelo agente), **I3 e I3.1 estão formalmente concluídos e encerrados**. Melhorias opcionais e recuperação explícita permanecem como dívida técnica, sem implementação. Permanecem pendentes: o **CA-04 integral**, a validação do **CA-07** em outros cenários (além do tempo observado de `0,26381001200002174 s ≤ 10 s` nesta sessão) e o **experimento de 600 s**; `experimental_evaluation` permanece `not_evaluated`. **I4a (Quality Analyzer)** e **I4a.1** (hardening inicial + correções residuais, achados `I4A-01` a `I4A-08`) estão **concluídos e encerrados tecnicamente** em 2026-12-10: após a auditoria inicial (`APPROVED WITH MINOR CHANGES`, [auditoria](docs/I4A_AUDIT.md); [correções](docs/I4A_REVIEW_FIXES.md)), a reauditoria independente emitiu parecer **`APPROVED`** ([reauditoria final](docs/I4A_FINAL_AUDIT.md)), com 0 bloqueadores, 8/8 achados originais resolvidos, **554 testes sintéticos aprovados** com `-W error` (372 anteriores ao I4a + 182 específicos de qualidade) e baseline `ee4ad5f` preservada. Na validação sintética complementar pós-rodada residual (`PYTHONPATH=src neuropilot/bin/python scripts/i4a_synthetic_validation.py`, **evidência fornecida pelo operador humano, não reproduzida pelo agente**), **35/35 verificações efetivas** foram aprovadas e 1 registro informativo (`2.41 s` para 10 s de vídeo 1080p60 sintético em CPU, com `SIGXFSZ` `(-25, 0)`) foi reportado; vídeo sintético em CPU não analisa gravações reais. **I4b (relatórios), I5 e I6 permanecem não autorizados**, e o versionamento/commit aguarda aprovação humana.
