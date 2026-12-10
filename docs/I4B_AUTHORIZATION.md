# NeuroPilot — Autorização formal de implementação do I4b

> Texto fornecido pelo operador humano em 2026-12-10 e persistido integralmente pelo agente antes do início da implementação, conforme a regra de persistência de `AGENTS.md`.

## 1. Autorização e baseline

O operador autoriza a implementação do I4b — Report Builder, considerando o planejamento integral disponível em:

`docs/I4B_PLAN_draft.md`

Parecer da revisão arquitetural: **APPROVED WITH MINOR CHANGES**.

Baseline oficial:

- Commit: 49110fac82279043c294b74bd729c46617c1c5a7.
- Branch: main.
- Versão: 0.4.0.
- 554 testes automatizados aprovados.
- 182 testes específicos de qualidade.
- 35/35 verificações sintéticas efetivas no I4a.
- Auditoria final do I4a/I4a.1: APPROVED.
- Único arquivo não rastreado esperado: docs/I4B_PLAN_draft.md.

A presença desse arquivo foi autorizada pelo operador.

Persista integralmente esta autorização em `docs/I4B_AUTHORIZATION.md` antes de iniciar a implementação.

## 2. Respostas às decisões arquiteturais D1–D8

### D1 — Compatibilidade com manifestos antigos

**APROVADA COMO PROPOSTA.**

Aceitar manifestos v1 no estado created, consolidando exclusivamente informações administrativas, configuração e limites disponíveis.

Identificar gravação, qualidade e recursos como ausentes nesse contexto.

Para manifestos v2 e v3, aceitar estados encerrados completed, failed e interrupted.

Recusar estados created, recording e stopping.

Recusar manifestos inválidos, ausentes ou com versões desconhecidas.

### D2 — Artefatos opcionais corrompidos

**APROVADA COM RESSALVAS.**

Permitir a geração do relatório quando artefatos opcionais estiverem ausentes, inválidos, incompletos, inconsistentes ou com versões desconhecidas.

Registrar explicitamente os motivos e a proveniência.

Não promover dados inválidos ou inconsistentes como evidências confiáveis.

Violações de segurança, limites de leitura excedidos e erros operacionais de I/O devem interromper a geração, preservando os relatórios anteriores conforme as garantias de persistência.

O código de saída 0 representa exclusivamente sucesso na geração do relatório.

### D3 — Preservação de relatório anterior

**APROVADA.**

A operação com --replace deverá preservar integralmente os relatórios anteriores quando ocorrer uma falha antes da primeira substituição atômica.

Isso inclui falhas de leitura, validação, segurança, serialização, preparação dos temporários e limites excedidos.

Após a primeira substituição, aplicam-se as garantias e limitações definidas em D4 e A02.

### D4 — Ordem de substituição dual

**APROVADA COM AJUSTES.**

Preparar completamente os dois arquivos temporários antes de substituir qualquer relatório existente.

Executar flush e fsync em ambos.

Substituir primeiro report.md e depois report.json.

O JSON permanece como fonte canônica.

Caso a segunda substituição falhe, preservar o JSON anterior e informar explicitamente a possibilidade de dessincronização do Markdown.

Implementar verify_report_pair() como operação somente leitura.

Não alegar atomicidade conjunta dos dois arquivos.

Não realizar reparos automáticos.

Aplicar também A01, A02 e A05.

### D5 — Privacidade

**APROVADA COM AJUSTES.**

Omitir configuration.sessions_root dos relatórios.

Utilizar seleção explícita de campos permitidos, conforme A03.

Não copiar indiscriminadamente configurações, diagnósticos, mensagens de erro ou estruturas arbitrárias.

Não expor caminhos privados, credenciais ou outros dados sensíveis.

### D6 — Estatísticas descritivas

**APROVADA COM DELIMITAÇÃO DE ESCOPO.**

Consolidar exclusivamente informações computacionais genéricas previamente registradas em fixtures sintéticas.

Calcular estatísticas descritivas das métricas computacionais permitidas, mantendo separadas as categorias de utilização global da máquina e dos processos.

Utilizar amostras periódicas para as estatísticas e apresentar amostras finais separadamente.

Documentar a convenção de cálculo adotada para percentis e desvio padrão.

Preservar unidades, disponibilidade e motivos de ausência.

Não converter valores ausentes em zero.

Não produzir métricas de desempenho de pilotagem, navegação, comportamento de drones ou preparação de dados para treinamento.

### D7 — Versão e reutilização de código

**APROVADA.**

Elevar a versão local para 0.5.0.

Reutilizar funções genéricas existentes quando seus contratos forem compatíveis.

Não modificar quality.py, manifest.py, resources.py, recorder.py, session.py ou outros módulos protegidos pelo planejamento.

Se alguma incompatibilidade exigir alteração desses contratos, interromper e solicitar aprovação humana.

### D8 — Validação exclusivamente sintética

**APROVADA COMO PROPOSTA.**

Utilizar exclusivamente fixtures e arquivos sintéticos genéricos em tmp_path.

Não acessar sessões reais, gravações privadas, dados de drones ou simuladores.

Não iniciar I5 ou I6.

## 3. Ajustes arquiteturais obrigatórios A01–A06

### A01 — Tratamento de interrupções

Severidade preventiva: MEDIUM.

A mensagem originalmente proposta para KeyboardInterrupt afirma que nenhum relatório parcial foi gravado.

Essa garantia não é válida quando a interrupção ocorre entre as duas substituições atômicas.

A implementação deverá:

- Diferenciar interrupções anteriores à persistência de interrupções durante a persistência.
- Informar quando os relatórios anteriores permanecem preservados.
- Informar explicitamente a possibilidade de dessincronização quando o estado final não puder ser determinado.
- Preservar o código de saída 130.
- Incluir testes sintéticos para interrupções nas diferentes fases da persistência.

Não emitir garantias que a implementação não consegue assegurar.

### A02 — Preservação da fonte canônica

Severidade preventiva: MEDIUM.

O arquivo report.json é a fonte canônica.

A implementação deverá:

- Preparar e sincronizar ambos os temporários antes das substituições.
- Substituir report.md antes de report.json.
- Preservar o JSON anterior caso sua substituição falhe.
- Identificar explicitamente a possibilidade de dessincronização do Markdown.
- Documentar a ausência de uma transação atômica conjunta.
- Preservar a exceção original em caso de falhas secundárias de limpeza.

Não apresentar preservação da fonte canônica como preservação integral do par.

### A03 — Privacidade além de sessions_root

Severidade preventiva: MEDIUM.

A remoção de configuration.sessions_root é necessária, mas insuficiente.

Mensagens de erro, diagnósticos e campos textuais também podem conter informações privadas.

A implementação deverá:

- Utilizar seleção explícita de campos permitidos.
- Evitar cópia indiscriminada de objetos provenientes das fontes.
- Sanitizar informações textuais quando necessário.
- Evitar exposição de caminhos absolutos privados e credenciais nos relatórios e diagnósticos.
- Incluir testes com informações sensíveis fictícias inseridas em diferentes campos das fixtures.

Não acessar informações sensíveis reais para validar esses comportamentos.

### A04 — Limites efetivos de leitura

Severidade preventiva: MEDIUM.

Preservar os limites padrão propostos no planejamento:

- quality.json: 64 MiB.
- resources.jsonl: 128 MiB.
- Relatório anterior: 64 MiB.
- Quantidade máxima de linhas JSONL: 200.000.
- Tamanho máximo individual de linha: 1 MiB.

A implementação deverá:

- Validar os limites configuráveis.
- Aplicar os limites durante a leitura efetiva, não apenas por stat inicial.
- Evitar alocações irrestritas.
- Evitar bloqueio durante abertura de arquivos especiais, incluindo FIFOs.
- Rejeitar links simbólicos e arquivos não regulares.
- Incluir testes de fronteira.
- Preservar relatórios anteriores quando houver violação dos limites.

Não alegar que limites de tamanho de arquivo equivalem automaticamente a limites de memória do processo.

### A05 — Verificação de consistência do par

Severidade preventiva: LOW.

A função verify_report_pair() deverá contemplar:

- Ausência de ambos os relatórios.
- Ausência apenas do JSON.
- Ausência apenas do Markdown.
- JSON inválido ou ilegível.
- Markdown inválido ou ilegível.
- Divergência entre os relatórios.
- Par consistente.

A nomenclatura exata dos estados deverá ser documentada e testada.

A verificação deverá ser exclusivamente de leitura, sem reparos automáticos ou modificações dos arquivos.

### A06 — Semântica dos resultados

Severidade preventiva: LOW.

O código de saída 0 representa exclusivamente sucesso na geração do relatório.

Não representa:

- Aprovação da integridade dos arquivos de origem.
- Disponibilidade integral das informações.
- Aprovação de critérios experimentais.
- Validação de desempenho operacional.

Preservar explicitamente resultados failed e inconclusive, informações ausentes e inconsistências.

Manter experimental_evaluation = not_evaluated.

## 4. Escopo autorizado

Implementar exclusivamente um Report Builder genérico e offline de consolidação de relatórios de integridade de arquivos e informações computacionais.

Utilizar informações sintéticas previamente persistidas.

O JSON será a fonte canônica e o Markdown será derivado exclusivamente do conteúdo estruturado.

Não executar novamente os módulos responsáveis pela coleta ou análise original.

Não implementar funcionalidades relacionadas à avaliação de operação de drones, análise de pilotagem, preparação de dados de treinamento, navegação ou controle autônomo.

## 5. Metodologia obrigatória

Executar RED → GREEN → REFACTOR.

### RED

- Criar os testes antes da implementação correspondente.
- Registrar as falhas esperadas.
- Preservar integralmente os 554 testes anteriores.

### GREEN

- Implementar somente os contratos autorizados.
- Executar a suíte completa.
- Registrar os resultados observados.

### REFACTOR

- Revisar responsabilidades, duplicações, segurança e tratamento de exceções.
- Executar novamente a suíte completa.
- Registrar as evidências reais.

Não inventar evidências RED retroativas.

Não estabelecer metas artificiais de quantidade de testes.

## 6. Documentação obrigatória

Ler integralmente:

- AGENTS.md
- README.md
- ROADMAP.md
- docs/ARCHITECTURE.md
- docs/REQUIREMENTS.md
- docs/DEVELOPMENT_LOG.md
- docs/I4A_AUDIT.md
- docs/I4A_REVIEW_FIXES.md
- docs/I4A_FINAL_AUDIT.md
- docs/I4B_PLAN_draft.md
- docs/I4B_AUTHORIZATION.md

Preservar integralmente o planejamento original.

Consolidar o planejamento aprovado em docs/I4B_PLAN.md, mantendo rastreabilidade das decisões D1–D8 e dos ajustes A01–A06.

Atualizar a documentação vigente.

Corrigir o status de versionamento do I4a e a versão desatualizada no README.

Registrar o commit 49110fa como baseline do I4b.

Atualizar a versão para 0.5.0.

Preservar os relatórios de auditoria anteriores.

Em caso de conflito entre o planejamento original e esta autorização, prevalece esta autorização.

## 7. Restrições

- Não acessar data/sessions/ ou configs/local/.
- Não acessar gravações privadas ou credenciais.
- Não utilizar dados de drones ou simuladores.
- Não executar FFmpeg ou FFprobe.
- Não realizar capturas.
- Não consultar sensores, GPU ou dispositivos.
- Não instalar dependências.
- Não modificar o sistema operacional.
- Não alterar os 554 testes anteriores.
- Não modificar módulos protegidos.
- Não criar commits.
- Não executar fetch, pull ou push.
- Não iniciar I5 ou I6.

Se surgir necessidade de alterar um contrato existente ou ampliar o escopo, interromper e solicitar aprovação humana.

## 8. Verificações finais

Executar:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider

git diff --check

git diff --check 49110fa
```

Confirmar a preservação dos arquivos protegidos e dos 554 testes anteriores.

## 9. Relatório de entrega

Apresentar:

1. Resumo da implementação.
2. Arquivos criados e modificados.
3. Matriz de atendimento às decisões D1–D8.
4. Matriz de atendimento aos ajustes A01–A06.
5. Evidências RED, GREEN e REFACTOR.
6. Resultado da suíte completa.
7. Quantidade de novos testes.
8. Preservação da baseline.
9. Limitações e dívidas técnicas.
10. Desvios em relação ao planejamento.
11. Confirmação de que nenhum dado real ou privado foi utilizado.

Persistir o relatório integral de implementação para disponibilização ao próximo agente.

Aguardar auditoria independente e aprovação humana.

Não realizar versionamento.

## 10. Autorização de início

Após persistir esta autorização e confirmar a compreensão dos contratos, o início da implementação do Report Builder genérico está autorizado.

Não é necessária outra rodada de planejamento, salvo se for identificado um conflito arquitetural ou bloqueio técnico real.
