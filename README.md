# NeuroPilot

Plataforma local de pesquisa, gravação, reprodução e análise de sessões de pilotagem humana em simuladores esportivos civis. Prioriza qualidade dos dados, reprodutibilidade experimental, eficiência computacional, privacidade e documentação técnica.

## Escopo aprovado do MVP

Gravar vídeo de sessões manuais com monitor e região configuráveis; gerenciar início, parada e falhas; manter catálogo local e manifestos JSON versionados; reproduzir gravações; analisar sua qualidade técnica; monitorar CPU, GPU, RAM e armazenamento; produzir relatórios e um dashboard local de reprodução e análise. Testes automatizados e documentação dos experimentos fazem parte das entregas.

O MVP exclui coleta de eventos de controle, emissão ou injeção de comandos, controle autônomo, simuladores militares e treinamento de modelos de pilotagem autônoma. O reconhecimento do controle pelo sistema não amplia esse escopo.

## Estado e proveniência

**Observado pelo agente:** repositório Git acessível, sem commits na inspeção inicial; ambiente virtual em `neuropilot/` com Python 3.12.3 e pytest 9.2.0; `requirements.txt` com versões fixadas; vídeo `tests/output/test_nvenc.mp4` com 25.328.802 bytes preservado. A fundação administrativa I1 está implementada em `src/neuropilot_local/`, com testes sintéticos; não existe gravador implementado.

**Fornecido pelo usuário, não reproduzido pelo agente:** Ubuntu 24.04/X11, Python nativo 3.12.3, RTX 4060 com 8188 MiB de VRAM, driver 580.196.07 indicando compatibilidade CUDA 13.0, aproximadamente 32 GB de RAM, 152 GiB livres no SSD NVMe no diagnóstico inicial, FFmpeg 6.1.1, Codex CLI 0.175.0 e Bubblewrap 0.9.0. O usuário validou `pip check` e importações de OpenCV, MSS, Pygame, evdev, NumPy, Pandas e PyArrow. O agente observou Python 3.12.3 e comandos de leitura/Git funcionando em verificações anteriores; isso não valida captura no sandbox.

**Benchmark fornecido pelo usuário:** FFmpeg/H.264 NVENC, 1920 × 1080, 60 FPS, 10 s, 600 frames, 425 FPS de processamento, speed 7.04x, preset p4, CQ 23, 25.328.802 bytes; FFprobe confirmou H.264. É um benchmark sintético e não comprova desempenho com o simulador em execução. Os 425 FPS não são a taxa de quadros do vídeo.

## Configuração de monitores fornecida

| Monitor | Índice MSS | Resolução | Origem global X11 |
| --- | --- | --- | --- |
| DP-2, principal | 1 | 1920 × 1080 | left=1920, top=0 |
| HDMI-0, secundário | 2 | 1920 × 1080 | left=0, top=0 |

A seleção deve ser configurável. Índices MSS são referências de diagnóstico, não identificadores fixos nem índices diretamente reutilizáveis no FFmpeg. A configuração efetiva deve resolver a região para coordenadas globais X11.

## Estrutura e documentação

O pacote `src/neuropilot_local/` contém configuração, manifesto, armazenamento e CLI. `configs/i1.example.json` é um exemplo sanitizado; `tests/` contém testes sintéticos. Os diretórios existentes `src/capture/` e `src/utils/` podem apoiar implementação futura. `src/controller/` e `src/dataset/` são reservas históricas sem função no MVP. `data/`, `logs/`, `models/`, `checkpoints/`, saídas de testes e `neuropilot/` ficam fora do Git; pastas de modelos não autorizam treinamento. O Git não preserva diretórios vazios.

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

## Testes e próximo passo

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -p no:cacheprovider
```

Os testes usam fixtures e diretórios temporários; bloqueiam lançamento de subprocessos e conexões de rede. I1.1 está entregue para revisão humana, com os 86 testes originais preservados e regressões adicionais. I2 não foi iniciado. A meta posterior de 10 minutos em 1080p/60 FPS, a tecnologia do dashboard e os limiares experimentais continuam pendentes de validação/decisão. Nenhuma dependência foi instalada e nenhum commit foi criado nesta correção.
