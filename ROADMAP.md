# Roadmap incremental — NeuroPilot

## Estado e regras de avanço

Em 2026-12-09, o usuário aprovou I0 e autorizou exclusivamente I1. A fundação administrativa foi implementada e testada com dados sintéticos; está entregue para revisão humana. Nenhuma captura foi implementada ou executada.

Na revisão seguinte, I1 recebeu parecer independente `APPROVED WITH MINOR CHANGES`, referência `74fed2f`. O usuário autorizou I1.1 exclusivamente para hardening e regressões do relatório. Correções implementadas; aguardando revisão humana. Nenhum avanço a I2 foi autorizado.

A proibição temporária de implementar aplica-se à fase documental I0. Aprovação explícita de um incremento autoriza seu código e testes dentro do escopo descrito, sem autorizar instalações, commits ou incrementos seguintes. As exclusões permanentes do MVP continuam válidas.

| Incremento | Entrega | Critérios de saída | Dependência/estado |
| --- | --- | --- | --- |
| I0 — Reconciliação | Seis documentos, requisitos RF/RNF/RES, evidências e metas CA | Referências e rastreabilidade verificadas; propostas e evidências diferenciadas | Aprovado pelo usuário |
| I1 — Fundação local | Configuração, manifesto v1, Session Storage e catálogo mínimo pela CLI | Casos e limites detalhados abaixo verificados em testes sintéticos | Implementado; aguarda revisão humana |
| I1.1 — Hardening | Criação/atualização separadas, raízes consistentes, Unicode, argumentos e regressões | 86 testes originais preservados; regressões M-01 a M-05 e LOW pertinentes aprovadas; documentação atualizada | Implementado; aguarda revisão humana |
| I2 — Gravação mínima | Video Recorder/Session Manager, FFmpeg X11/NVENC, início e parada pela CLI, inspeção básica por FFprobe | Testes de falhas de subprocesso; captura autorizada de 30 s na região correta; decode sem erros; estado final correto; parada ≤ 10 s | Após I1 e aprovação de captura |
| I3 — Recursos e resistência | Amostragem CPU/GPU/RAM/disco, reserva e parada por falta de espaço, recuperação explícita | Casos CA-05/06/07; métricas ou indisponibilidade claras; gravação curta acompanhada sem processos órfãos | Após I2 |
| I4 — Qualidade e relatórios | Análise completa offline, hash, métricas temporais e relatório JSON | Vídeos sintéticos válidos/corrompidos diferenciados; CA-01/03/09; origem preservada | Após I2, integração de recursos após I3 |
| I5 — Reprodução e dashboard | Interface local, player, catálogo, gráficos e resultados de critérios | RF-06/11, seek/pausa, arquivos inválidos tratados; acesso restrito local; sem conexão externa | Após I3/I4 e escolha de tecnologia |
| I6 — Experimento integrado | Protocolo de 10 min em 1080p/60 FPS com simulador civil, relatório e documentação | Resultado por CA-01 a CA-09; falhas/inconclusões registradas; ajustes aprovados antes de nova rodada; três repetições propostas para repetibilidade | Após I5 e autorização do experimento |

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
