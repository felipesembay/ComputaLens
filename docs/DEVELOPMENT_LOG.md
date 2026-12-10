# Registro de desenvolvimento

## 2026-12-09 — I1.1 R-01: validação após normalização (estado vigente)

O usuário informou nova revisão independente do Antigravity com parecer `APPROVED WITH MINOR CHANGES`, reprodução dos 168 testes e resolução dos achados anteriores, restando R-01 em `paths.py:45–48`. Esses resultados são evidências fornecidas pelo usuário. A autorização atual cobre exclusivamente R-01, teste de regressão e registro; nenhum avanço para I2 ou commit está autorizado.

Foi consultado integralmente o relatório local `docs/I1_REVIEW_FIXES.md`, que ainda contém a revisão anterior M-01 a M-05/LOW e não inclui R-01. Solicitada a localização do relatório da segunda revisão. Para esta correção pontual, a descrição e recomendação explícitas de R-01 fornecidas pelo usuário foram usadas como complemento, após reprodução independente; não se alega leitura de relatório novo indisponível.

### Causa raiz e evidência RED

`normalize_root` verificava apenas o caminho original antes de `os.path.abspath`. Em `<tmp>/missing/../blocked`, com `missing` ausente, consultas ao sistema de arquivos não alcançam `blocked`. A normalização lexical elimina `missing/..` e pode revelar arquivo regular ou link simbólico existente, sem nova verificação. O mesmo ocorre se o destino normalizado contiver esse componente como ancestral.

Adicionado `tests/test_r01.py` com um teste parametrizado em seis casos: arquivo regular, link para diretório e link pendente, cada um como raiz final ou ancestral de `sessions`. Todos os dados ficam em `tmp_path`. Antes de alterar runtime, os seis casos falharam com `DID NOT RAISE ValidationError`: **0 aprovados, 6 reprovados, 0 ignorados, 0,05 s**.

### Correção mínima e GREEN

Em `paths.py`, atribuir a forma lexical normalizada a `result`, chamar `validate_root(result)` e retornar `result`. A verificação original permanece, preservando proteção contra componentes inseguros que a normalização apagaria. Sem refatoração, mudança de contrato ou alteração de validações de integração.

Baseline imediatamente anterior: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -p no:cacheprovider` → **168 aprovados, 0 reprovados, 0 ignorados, 0,34 s**. Execução dos seis casos RED: o mesmo comando com `tests/test_r01.py --tb=short`. Após a correção, suíte completa pelo comando original → **174 aprovados, 0 reprovados, 0 ignorados, 0,38 s**.

Os arquivos que contêm os 168 casos anteriores foram preservados integralmente, com comparação SHA-256 ao início desta correção. Alterações desta etapa limitadas a `src/neuropilot_local/paths.py`, novo `tests/test_r01.py` e esta entrada. As alterações anteriores de I1.1 na árvore de trabalho foram preservadas. `git diff --check` terminou com saída 0 e sem apontamentos; o teste novo também foi conferido diretamente quanto a espaços finais, pois ainda é não rastreado.

### Limites e revisão pendente

A validação posterior fecha a lacuna reproduzida, mas não elimina TOCTOU, hard links ou as limitações de concorrência e durabilidade já registradas. Nenhuma instalação, acesso à rede/dispositivos/GPU, captura, alteração de sistema ou commit foi realizado. Aguardar aprovação humana para encerramento definitivo de I1.1; I2 não iniciado.

## 2026-12-09 — I1.1 Hardening e regressões (histórico)

### Referência, auditoria e autorização

Commit de referência confirmado localmente: `74fed2f` (`74fed2f4e235038a9f38f891876d7bfce4a71758`). O usuário informou revisão independente pelo Antigravity com parecer `APPROVED WITH MINOR CHANGES`, 86 testes aprovados, zero CRITICAL/HIGH, cinco MEDIUM e três grupos LOW. Esses números e o parecer são evidências fornecidas pelo usuário; não são uma auditoria independente realizada pelo agente.

Consultados os seis documentos de referência, o estado Git, os módulos e linhas citados. Inicialmente faltava o relatório completo; foram executadas apenas reproduções temporárias e a suíte original, sem alterar código. Após o usuário indicar `docs/I1_REVIEW_FIXES.md`, o relatório foi lido integralmente antes de adicionar regressões e corrigir runtime. O relatório chegou como arquivo não rastreado do usuário e foi preservado.

Autorização exclusiva de I1.1: correções de persistência, caminhos, Unicode, argumentos, casos de borda e LOW pertinentes, com testes sintéticos e documentação. Sem rede, capturas, GPU, sensores, dispositivos de entrada, dependências novas, sudo, Conda, alterações de sistema, acesso externo ao sandbox ou commits. I2 não iniciado.

### Achados reproduzidos e correções

| ID | Evidência antes da correção | Correção e regressão | Resultado |
| --- | --- | --- | --- |
| M-01 | Atualização criava manifesto em órfão; sessão inexistente expunha FileNotFoundError do temporário | Criação inicial usa `_persist_manifest`; atualização exige diretório e leitura válida anterior, sem reparar ausência/corrupção/versão desconhecida/raiz divergente | Corrigido; testes de atualização e preservação |
| M-02 | Validação aceitava aliases de raiz; `Path` igualava `/.`, barras repetidas/finais; `..` passava na validação isolada | Normalização lexical compartilhada; igualdade exata da raiz no manifesto e armazenamento; componentes originais verificados antes de eliminar `..` | Corrigido; testes de validate/read/update, aliases, link/arquivo seguido de `..` |
| M-03 | Diretório com byte 0xff causava UnicodeEncodeError ao imprimir catálogo junto de sessão válida | `ensure_ascii=True` em stdout e manifesto, sem substituir caracteres; roundtrip preserva Unicode/surrogates/bytes POSIX | Corrigido; testes com saída UTF-8 estrita, nome e raiz não UTF-8 |
| M-04 | `list --root ""` varria CWD; espaços ou NUL podiam produzir catálogo vazio com sucesso | Validar strings antes de Path; rejeitar vazio/brancos/NUL na CLI, storage e verificações de caminho | Corrigido; testes dos quatro comandos e APIs |
| M-05 | Ausência de testes para exemplo, CLI relativa e casos de borda enumerados | Copiar exemplo sanitizado para diretório temporário e validar; testar caminhos relativos, limites CQ/preset/altura/duração, global_region, UUID, versões e referências | Atendido; regressões adicionais aprovadas |
| L-01 | Erro de unlink mascarava erro primário de replace; sucesso fazia unlink redundante | Limpeza somente após falha; preservar exceção primária com nota e warning; falha do logger também não mascara o erro | Corrigido; testes de falha dupla/tripla e sucesso sem unlink |
| L-02 | Referência com ancestral arquivo regular era aceita | Exigir ancestrais existentes como diretórios; preservar espaços literais de caminhos não vazios, rejeitando somente brancos/NUL | Corrigido; testes de read/update e caminho com espaços |
| L-03 | `__init__` sem retorno anotado, import Sequence antigo, ajuda identificava __main__.py e validações repetidas | `-> None`, imports padronizados, prog explícito, validação de schema separada da localização; arquivos regulares soltos na raiz documentados como ignorados | Atendido no escopo I1.1; integração permanece em I2 |

### Avaliação crítica das recomendações

Nenhum achado MEDIUM foi integralmente refutado. O comportamento já correto não foi alterado para produzir correções artificiais: `positive_number(10**400)` já capturava OverflowError e gerava ValidationError, e `1e400` no JSON já era rejeitado como não finito. Foram adicionados testes explícitos para esses casos e para os demais limites solicitados, sem novos limites arbitrários de integração.

No M-02, `Path` não elimina `..`: leitura/atualização já rejeitavam o caso `/unused/..` por diferença de raiz, embora `validate_manifest` o aceitasse. Aliases com `/.`, barra final e barras repetidas realmente eram aceitos. A correção uniformiza a rejeição no contrato de manifesto, sem normalizar silenciosamente um documento persistido.

Divergências deliberadas: M-03 usa escapes JSON, em vez de substituir bytes inválidos por caracteres de reposição no catálogo; testes confirmam recuperação exata via json.loads/os.fsencode. L-01 não usa `except OSError: pass`: registra warning e nota na exceção original. A estrutura `except` evita limpeza redundante no sucesso, sem precisar de sentinela após replace. L-02 preserva espaços literais, opção documentada e compatível com nomes válidos, sem strip silencioso. A sugestão preventiva de restringir display/coordenadas para FFmpeg não foi aplicada: falta a validação de integração correspondente e o escopo atual a exclui.

Normalização lexical não equivale a `resolve`: configuração e SessionStorage validam componentes antes de `abspath`, evitando apagar um link/arquivo seguido de `..`. A representação de raiz usa uma barra inicial no ambiente Linux alvo. Resolução de artefatos permanece uma verificação posterior de confinamento, após validar sintaxe e links.

### Testes, comandos e resultados observados

Comando da suíte: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -p no:cacheprovider`.

- Baseline antes de alterações: **86 aprovados, 0 reprovados, 0 ignorados, 0,20 s**.
- RED, após adicionar os primeiros casos sem alterar runtime: **133 aprovados, 27 reprovados, 0 ignorados, 0,53 s** (160 casos). As falhas ficaram nos casos novos, demonstrando os defeitos e a higiene pendente.
- GREEN inicial: **160 aprovados, 0 reprovados, 0 ignorados, 0,31 s**.
- Refinamento de regressões: aliases adicionais e Unicode em raiz/metadata: **167 aprovados, 0 reprovados, 0 ignorados, 0,35 s**.
- Suíte final, incluindo preservação da exceção quando o logger também falha: **168 aprovados, 0 reprovados, 0 ignorados, 0,36 s**. São os 86 originais intactos mais 82 casos novos em `tests/test_hardening.py`.
- `PYTHONPATH=src neuropilot/bin/python -m neuropilot_local --help`: saída 0, programa identificado como `python -m neuropilot_local`.
- `PYTHONPATH=src neuropilot/bin/python -m neuropilot_local validate-config --config configs/i1.example.json`: saída 0, região global (1920,0,1920,1080), orçamento de 13 GiB, sem sessão criada.
- `git diff --exit-code HEAD -- requirements.txt .gitignore configs/i1.example.json tests/conftest.py tests/test_config.py tests/test_storage.py tests/test_cli.py`: saída 0, comprovando preservação dos arquivos protegidos e de todos os testes anteriores.

Os novos testes usam dados sintéticos e diretórios temporários. O exemplo versionado é lido sem alterações e copiado para a área temporária antes de criar registros. Nomes de arquivo em bytes usam somente o sistema de arquivos temporário POSIX; os testes seriam ignorados em sistemas sem suporte POSIX, mas ambos rodaram no ambiente atual. Nenhum dispositivo ou FFmpeg foi usado.

### Limitações e estado de entrega

Permanecem as limitações já documentadas de TOCTOU, hard links, ausência de bloqueio entre escritores e de fsync do diretório/durabilidade contra perda de energia. Falha de limpeza pode deixar temporário, agora com diagnóstico; uma criação inicial interrompida pode deixar órfão, que atualização recusa reparar. Não há migração de esquemas ou relocação de catálogos.

Uma `Path("")` construída pelo chamador já equivale a `Path(".")` e perdeu a string original; não é possível inferir retrospectivamente intenção vazia. Por isso a CLI preserva strings até validá-las e a API também rejeita strings vazias; `.` explícito permanece válido. A saída JSON ASCII contém escapes recuperáveis; consumidores que exigem exclusivamente valores Unicode escalares precisam tratar entradas POSIX inválidas diagnosticadas, não substituí-las silenciosamente.

Alterações limitadas a cinco módulos runtime, cinco documentos e novo arquivo de regressões. `docs/I1_REVIEW_FIXES.md` permanece não rastreado e intacto como evidência fornecida. Nenhuma alteração de requirements, ignore, exemplo, testes anteriores ou artefatos de vídeo. Sem alterações no índice ou commits. I1.1 entregue para revisão humana; aguardar aprovação e não iniciar I2.

## 2026-12-09 — I1 Fundação Local (histórico)

### Autorização e entregas

O usuário aprovou I0 e autorizou exclusivamente I1. Implementados pacote `src/neuropilot_local/`, exemplo JSON sanitizado em `configs/i1.example.json`, configuração de pytest e testes de configuração, manifesto/persistência, catálogo e CLI. README, roadmap, arquitetura, orientações de agentes e requisitos foram alinhados ao estado efetivo. As entradas anteriores permanecem históricas; suas restrições de fase documental não revogam a autorização atual de I1.

### Decisões implementadas

- Biblioteca padrão em runtime, sem instalação ou alteração de `requirements.txt`. Pacote separado do ambiente virtual, executado via `PYTHONPATH=src`.
- Configuração explícita, região relativa convertida em global, raiz relativa ao arquivo JSON, perfil H.264 declarado e orçamento validado sem consultar hardware ou espaço livre.
- UUID v4, UTC, versão de esquema 1, estado exclusivamente `created`, artefatos inicialmente vazios. Versões Python/aplicação locais e campos FFmpeg/FFprobe/Git nulos, sem consultas ou valores inventados.
- Reserva exclusiva do diretório da sessão, manifesto por temporário no mesmo diretório, flush/fsync e substituição atômica. Sem promessa de durabilidade por perda de energia ou múltiplos escritores.
- Catálogo determinístico reconstruído dos manifestos, preservando bytes/mtime nas leituras e continuando diante de entradas inválidas. Nenhuma migração ou reparo automático.
- Rejeição de travessia, referências absolutas e links simbólicos. Manifesto deve corresponder ao identificador do diretório e à raiz autorizada.
- CLI `validate-config`, `create`, `list`, `show`; JSON em stdout, falha em stderr, saída 0/1/2 conforme README. Listagem com entradas inválidas retorna 0 com diagnóstico por entrada.

### Comandos e resultados observados pelo agente

1. Leitura dos seis documentos de referência e `git status --short --untracked-files=all` antes da implementação.
2. `neuropilot/bin/python --version`: Python 3.12.3; `neuropilot/bin/python -m pytest --version`: pytest 9.2.0.
3. `neuropilot/bin/python -m pytest -q`: 80 aprovados em 0,20 s na primeira rodada, zero reprovados ou ignorados.
4. Após revisão, adicionadas rejeição de raízes inválidas na configuração, tratamento de JSON com inteiro excessivo e simulação de escrita parcial. `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -p no:cacheprovider`: **86 aprovados em 0,21 s, zero reprovados e zero ignorados**. Plugins externos e cache do pytest desativados nessa execução.
5. `PYTHONPATH=src neuropilot/bin/python -m neuropilot_local --help`: saída 0, quatro comandos disponíveis.
6. `PYTHONPATH=src neuropilot/bin/python -m neuropilot_local validate-config --config configs/i1.example.json`: saída 0, configuração efetiva com região global (1920,0,1920,1080), sem criar sessão.

Os testes usaram exclusivamente dados sintéticos e diretórios temporários. O fluxo CLI completo foi exercitado em processo nesses diretórios, com códigos/mensagens verificados. Fixtures bloqueiam lançamentos via subprocesso/os.system e conexões de rede; o código runtime não importa bibliotecas de captura, sensores ou controle e não inicia processos externos.

### Critérios de saída e limites

Atendidos os critérios de I1: configurações dos dois monitores e limites inválidos; manifesto v1, UUID/UTC e roundtrip; colisão sem sobrescrita; catálogo com JSON inválido e versão desconhecida; referências externas/travessia/links; falhas de escrita parcial, fsync e substituição com preservação do anterior e limpeza do temporário; leituras sem mudança de bytes/mtime; CLI com sucesso, erro operacional, sintaxe e ajuda.

RF-02/05/10 permanecem parciais em relação ao MVP completo; catálogo administrativo de RF-04 foi atendido no escopo sintético de I1. Nenhuma conclusão integral dos critérios de vídeo CA-01 a CA-09. Nenhum vídeo, sensor, FFmpeg, dispositivo, controle ou dado privado foi usado nos testes.

Limitações: armazenamento pressupõe raiz local controlada, sem troca hostil de caminhos ou múltiplos escritores; verificações de caminhos não eliminam corridas TOCTOU nem detectam hard links externos. Não há fsync do diretório ou garantia contra perda de energia. Falha inicial pode deixar diretório sem manifesto, exibido como inválido. A raiz absoluta impede relocação automática. Evolução do esquema, migração, descoberta de monitor, gravação, transições de estado e demais recursos ficam fora de I1.

Nenhuma dependência instalada, alteração de sistema, acesso externo ao sandbox, adição ao índice ou commit. `requirements.txt`, `.gitignore` e o vídeo preexistente foram preservados. I1 entregue para revisão humana; I2 não iniciado e não autorizado.

### Conferência final da entrega

Comparação SHA-256 confirmou os mesmos hashes anteriores para `requirements.txt`, `.gitignore` e `tests/output/test_nvenc.mp4`. Verificados 21 arquivos de entrega (15 novos e seis documentos atualizados): referências locais existentes, sem espaços finais e elegíveis ao Git. `git diff --check` não apontou problemas, mas, como os arquivos são não rastreados, a conferência direta foi necessária. `data/sessions/` permanece sem arquivos reais de sessão.

`git status --short --untracked-files=all` retornou 23 entradas `??`: os 21 arquivos de entrega mais `.gitignore` e `requirements.txt`, preexistentes e preservados. Nenhum arquivo preparado no índice; nenhum commit criado.

## 2026-12-09 — Reconciliação funcional do MVP (histórico)

### Origem e decisões aprovadas

O usuário forneceu o prompt de referência funcional do MVP e aprovou parcialmente a estrutura documental e as práticas de engenharia. A pendência de contexto inicial foi resolvida. O produto é uma plataforma local de pesquisa, gravação, reprodução e análise de pilotagem humana em simuladores esportivos civis.

Foram definidos como escopo vídeo, região configurável, ciclo de vida, catálogo, JSON versionado, reprodução, qualidade técnica, CPU/GPU/RAM/armazenamento, relatórios, dashboard, testes e documentação. FFmpeg/FFprobe e arquitetura local modular sem banco ou serviços distribuídos são diretrizes aprovadas. Foram excluídos controle autônomo, emissão/injeção, coleta de eventos, simuladores militares e treinamento de modelos de pilotagem autônoma.

A fase atual continua documental. Autorizações futuras podem liberar incrementos específicos; não há proibição permanente de implementar. Sudo, Conda, mudanças no sistema, transmissão de gravações e versionamento de dados privados permanecem proibidos; instalações e commits dependem de autorização.

### Evidências fornecidas pelo usuário, não reproduzidas pelo agente

- Ubuntu 24.04/X11; Python nativo 3.12.3; ambiente `neuropilot/bin/activate`.
- RTX 4060 com 8188 MiB VRAM; driver 580.196.07; compatibilidade CUDA indicada 13.0, sem inferir toolkit instalado.
- Aproximadamente 32 GB RAM e 152 GiB livres em SSD NVMe no diagnóstico inicial.
- Codex CLI 0.175.0, Bubblewrap 0.9.0, sandbox operacional para leitura, Git inicializado e FFmpeg 6.1.1.
- `pip check` sem conflitos e importações OpenCV, MSS, Pygame, evdev, NumPy, Pandas e PyArrow validadas.
- DP-2 principal/MSS 1: 1920 × 1080, left=1920/top=0; HDMI-0/MSS 2: 1920 × 1080, left=0/top=0.
- ThrustMaster XB1 Classic Controller reconhecido pelo Ubuntu/Pygame sem sudo; não implica aquisição de eventos no MVP.
- Benchmark sintético FFmpeg/H.264 NVENC: 1080p, vídeo 60 FPS, 10 s, 600 frames, processamento 425 FPS, speed 7.04x, p4/CQ 23, 25.328.802 bytes, codec H.264 confirmado por FFprobe. Não demonstra desempenho concorrente com o simulador.

### Fatos observados pelo agente

A inspeção desta reconciliação confirmou os seis documentos, `.gitignore` e `requirements.txt` como não rastreados, e `src/` sem arquivos. O inventário anterior e a medição local do vídeo permanecem evidências do agente descritas na entrada histórica abaixo. Não foram executados importações, benchmark, FFmpeg, FFprobe, captura ou sensores nesta etapa.

### Propostas técnicas e validações pendentes

Reconciliados os seis documentos. Removidas do planejamento vigente as propostas de coleta de eventos, atuação e aprendizado. Numerados RF-01 a RF-12, RNF-01 a RNF-10 e RES-01 a RES-10; propostos critérios CA-01 a CA-09. O alvo de 600 s em 1080p/60 FPS é uma meta experimental futura, não um resultado.

Propostos módulos simples, catálogo por varredura de JSON, manifesto v1, FFmpeg X11/NVENC, MKV intermediário/MP4 final, amostragem de recursos a 1 s e análise pesada após gravação. Contêiner/retenção, tecnologia do dashboard e limiares de CPU/RAM/disco ainda aguardam aprovação; integração real aguarda validação.

O roadmap agora contém I0 a I6. I1 proposto limita-se a configuração, contratos de manifesto, armazenamento, catálogo e CLI com testes sintéticos. Nenhuma captura ou nova dependência faz parte dele. A implementação permanece aguardando aprovação explícita.

### Validação documental da reconciliação

Verificadas referências locais e ausência de espaços finais nos seis documentos. Confirmadas séries únicas e consecutivas de 12 requisitos RF, 10 RNF, 10 RES e 9 critérios CA. As regras existentes do `.gitignore` continuam protegendo os caminhos representativos de ambiente, sessões, vídeo, logs e credenciais; os documentos permanecem elegíveis ao Git.

Comparação SHA-256 antes/depois confirmou preservação de `requirements.txt`, `.gitignore` e `tests/output/test_nvenc.mp4`. `src/` permanece sem arquivos. Nenhuma instalação, execução de funcionalidade, alteração de sistema, solicitação de acesso externo ao sandbox, adição ao índice ou commit foi realizada. A verificação foi documental, não validação de desempenho do MVP.

### Histórico preservado

A entrada seguinte registra o planejamento anterior. Suas referências a contexto ausente e componentes de controle foram superadas pela reconciliação acima e não constituem pendências ou escopo vigente.

## 2026-12-09 — Inventário e planejamento para revisão

### Contexto e autorização

O usuário relatou instalação e carregamento do perfil Bubblewrap no AppArmor, atualização do Codex CLI para 0.175.0 e inicialização do Git. Autorizou retomada do planejamento, criação ou atualização de seis documentos e revisão do `.gitignore`, mantendo a etapa restrita à documentação e exigindo aprovação antes da implementação.

Na verificação anterior, `pwd`, `ls -la` e `python --version` funcionaram; Python informou 3.12.3. `git status` falhou naquela ocasião. Na inspeção atual, o Git respondeu normalmente, sem commits na branch `main`. Não houve auditoria do perfil AppArmor ou da versão do CLI.

### Evidências locais

- Nenhum arquivo rastreado na inspeção inicial.
- `requirements.txt` com versões fixadas, sem alteração nesta etapa.
- `neuropilot/` contém a estrutura de ambiente virtual (`bin/`, `lib/`, `pyvenv.cfg` e outros diretórios).
- `src/capture/`, `src/controller/`, `src/dataset/` e `src/utils/` estão vazios.
- Existem `configs/`, `data/raw/`, `data/processed/`, `data/sessions/`, `scripts/`, `experiments/`, `notebooks/`, `models/`, `checkpoints/`, `logs/` e `docs/`.
- O único arquivo encontrado nos diretórios de aplicação, testes e dados foi `tests/output/test_nvenc.mp4`, com 25.328.802 bytes. Não foi executado ou modificado.
- Não foram encontrados documentos anteriores ou instruções `AGENTS.md` aplicáveis nos diretórios ancestrais consultados.

### Decisões

1. Criar `AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md` e este registro.
2. Criar `.gitignore` para ambiente virtual, dados, gravações, saídas, caches e padrões usuais de credenciais, mantendo documentação e fontes elegíveis.
3. Propor separação entre aquisição, controle e dados, sem apresentá-la como implementação ou escopo funcional confirmado.
4. Registrar fases com critérios de saída e aprovação explícita antes do código.
5. Manter requisitos dependentes do prompt inicial em aberto. Solicitado ao usuário o reenvio desse texto, ausente do histórico disponível.

### Validação documental

- Referências locais dos seis documentos verificadas: todos os destinos existem.
- Verificação de espaços finais nos seis documentos concluída sem problemas.
- `git check-ignore -v --stdin` confirmou exclusão de caminhos representativos de ambiente virtual, dados, logs, gravações, modelos, checkpoints e credenciais, incluindo o vídeo existente.
- Documentos, `requirements.txt`, caminhos representativos de código e testes, configuração de exemplo e `.env.example`/`.env.sample` permanecem elegíveis ao Git.
- `git status --short --untracked-files=all` mostra os sete arquivos criados e o `requirements.txt` preexistente; ambiente virtual e vídeo deixaram de aparecer como arquivos não rastreados.
- `git diff --check` não apontou problemas, mas não cobre os arquivos novos ainda não rastreados; por isso as referências e os espaços finais foram verificados diretamente. Nenhum arquivo foi adicionado ao índice ou commitado.

### Limitações e autorização pendente

Não há aplicação ou suíte de testes executável identificada. Não foram instaladas dependências, executadas capturas, acionados dispositivos ou solicitadas permissões externas ao sandbox. O vídeo existente não comprova que NVENC funciona. As metas de desempenho, formatos e políticas de dados dependem do escopo original.

A implementação permanece aguardando aprovação do usuário e reconciliação do prompt inicial.
