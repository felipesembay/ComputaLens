# NeuroPilot — Autorização formal de implementação do I5a.1

> **Proveniência:** texto integral da autorização fornecida pelo operador humano Felipe Sembay em 2026-12-10, persistido pelo agente implementador do I5a.1 após a leitura documental e a verificação da baseline (885 testes aprovados) e antes de qualquer alteração de código. O conteúdo abaixo é reproduzido sem alterações; somente esta nota foi acrescentada.

## 1. Papel e autorização humana

Atue como engenheiro de software sênior, especializado em Python, FastAPI, segurança de aplicações locais, APIs REST, testes automatizados, TDD e Harness Engineering.

Você será responsável exclusivamente pelo I5a.1 — Hardening do Backend Local.

O operador humano, Felipe Sembay, aprovou formalmente todas as decisões D01–D08 apresentadas nesta autorização.

Está autorizada a correção pontual dos quatro achados de software genérico e documentação identificados na auditoria independente do I5a.

Esta autorização é autossuficiente. Não depende de mensagens de outras sessões.

Não amplie o escopo autorizado.

## 2. Baseline oficial

- Projeto: NeuroPilot.
- Diretório: ~/Projeto/NeuroPilot.
- Branch: main.
- Commit-base: aac8c10e7858d75b8a78f9fe4b1c5c054516b57d.
- Versão: 0.5.0.
- Python: 3.12.3.
- Ambiente virtual: neuropilot/.
- Baseline anterior ao I5a: 727 testes.
- Testes adicionados pelo I5a: 158.
- Baseline atual: 885 testes.
- Auditor independente: Gemini 4 Carbon.
- Parecer: APPROVED WITH MINOR CHANGES.
- experimental_evaluation = not_evaluated.

Resultados reproduzidos pelo auditor:

- 727 testes anteriores aprovados em 5.12 segundos.
- 158 novos testes aprovados em 3.46 segundos.
- 885 testes aprovados em 8.17 segundos.
- pip check sem dependências quebradas.
- 111 dependências anteriores preservadas nas versões fixadas.
- 10 dependências adicionais autorizadas.
- 122 pacotes instalados, incluindo pip.
- 40 arquivos protegidos preservados.
- Nenhum achado CRITICAL ou HIGH.
- Dois achados MEDIUM.
- Dois achados LOW.

Esses resultados são referências históricas. Execute suas próprias verificações antes de modificar o código.

## 3. Estado esperado do Git

HEAD deve permanecer em aac8c10.

São esperados sete arquivos rastreados modificados:

- AGENTS.md
- README.md
- ROADMAP.md
- docs/ARCHITECTURE.md
- docs/DEVELOPMENT_LOG.md
- docs/REQUIREMENTS.md
- src/neuropilot_local/cli.py

São esperados treze arquivos novos não rastreados:

- docs/I5A_IMPLEMENTATION_REPORT.md
- docs/I5A_AUDIT.md
- docs/I5_AUTHORIZATION.md
- docs/I5_PLAN.md
- docs/I5_PLAN_draft.md
- requirements-dashboard.txt
- src/neuropilot_local/dashboard_api.py
- src/neuropilot_local/dashboard_schemas.py
- src/neuropilot_local/dashboard_server.py
- src/neuropilot_local/dashboard_service.py
- tests/test_dashboard_api.py
- tests/test_dashboard_cli.py
- tests/test_dashboard_service.py

A árvore de trabalho não estará limpa. Essas alterações constituem a implementação anterior autorizada.

Não reverta, descarte ou sobrescreva alterações existentes.

Se encontrar alterações inesperadas, interrompa a execução e solicite orientação humana.

## 4. Documentação obrigatória

Leia integralmente:

- AGENTS.md
- README.md
- ROADMAP.md
- docs/ARCHITECTURE.md
- docs/REQUIREMENTS.md
- docs/DEVELOPMENT_LOG.md
- docs/I5_PLAN_draft.md
- docs/I5_PLAN.md
- docs/I5_AUTHORIZATION.md
- docs/I5A_IMPLEMENTATION_REPORT.md
- docs/I5A_AUDIT.md
- docs/I4B_FINAL_AUDIT.md

O relatório docs/I5A_AUDIT.md constitui a fonte primária dos quatro achados.

O documento foi persistido pelo auditor com:

- 395 linhas.
- 63.420 bytes.
- 18 seções.
- 193 links relativos válidos.
- Quatro achados identificados.

Preserve integralmente esse documento.

Não reconstrua a auditoria a partir de resumos ou memória.

Caso exista divergência material entre esta autorização e a auditoria persistida, interrompa a execução antes de realizar alterações.

## 5. Persistência da autorização

Após a leitura dos documentos e a verificação inicial da baseline, persista integralmente esta autorização em:

docs/I5A_HARDENING_AUTHORIZATION.md

Não resuma as decisões aprovadas.

Atualize AGENTS.md apenas na medida necessária para registrar a autorização específica do I5a.1.

A autorização não permite iniciar o I5b ou I6.

## 6. Decisões humanas aprovadas

### D01 — Checkpoint A

O operador aceita formalmente a limitação histórica do Checkpoint A.

A classificação permanece:

INCOMPLETE — Historical evidence unavailable

A aceitação humana fundamenta-se nas verificações independentes do estado atual do ambiente:

- 111/111 dependências anteriores nas versões fixadas.
- 10 dependências adicionais autorizadas.
- Nenhuma divergência identificada no inventário atual.
- pip check aprovado.
- Preservação dos 727 testes anteriores.
- Reprodução independente dos 885 testes.

Essa aceitação não recupera evidências históricas ausentes.

Não reclassifique o Checkpoint A como PASSED.

Não invente registros de dry-run, inventário pré-instalação ou execução histórica.

Não desinstale nem reinstale dependências.

### D02 — I5A-01

Corrigir as inconsistências documentais identificadas pelo auditor.

### D03 — I5A-02

Corrigir exclusivamente a inconsistência genérica entre a configuração de endereço local do servidor HTTP e a validação das requisições.

Preservar integralmente as restrições de segurança existentes.

### D04 — I5A-03

Corrigir a sanitização de mensagens de erro da CLI nos cenários identificados pela auditoria.

### D05 — I5A-04

Corrigir a conformidade genérica das respostas HTTP HEAD nos cenários identificados pela auditoria.

### D06 — Dívidas técnicas aceitas

Preservar:

- Uvicorn na versão fixada.
- Sobrescrita existente de capture_signals.
- httpx.ASGITransport.
- Dependência obrigatória opentelemetry-api, atualmente inativa.
- Acoplamentos internos existentes.
- Ausência de cache.
- Ausência de rota Markdown bruta.
- Limitação I4B-06 anteriormente aceita.
- Compatibilidade multimídia em navegadores como não verificada.

Não transformar essas limitações em novas tarefas de implementação.

### D07 — Preservação da baseline

Preservar os 885 testes existentes.

Adicionar testes de regressão exclusivamente para os quatro achados autorizados e para os contratos genéricos diretamente relacionados.

Não remover testes, enfraquecer assertions ou alterar critérios de aprovação para obter uma suíte verde.

### D08 — Limites do incremento

Manter a versão 0.5.0.

Não iniciar o frontend.

Não iniciar o I5b ou I6.

Não realizar stage ou commit.

## 7. Checkpoint inicial

Antes de modificar código, execute:

```bash
git status --short --untracked-files=all
git rev-parse HEAD
git diff --stat aac8c10
git diff --check
git diff --check aac8c10

neuropilot/bin/python --version
neuropilot/bin/python -m pip check
neuropilot/bin/python -m pip list --format=json

PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider
```

Confirme a baseline de 885 testes aprovados.

Registre os hashes SHA-256 dos arquivos protegidos, dos testes existentes e dos documentos de auditoria e planejamento.

Registre também o inventário atual das dependências.

Caso a baseline não seja reproduzida, interrompa a execução e apresente o diagnóstico.

Não tente corrigir problemas não relacionados ao escopo autorizado.

## 8. Correções autorizadas

### I5A-01 — MEDIUM

Reconciliação documental.

Consulte as referências exatas em docs/I5A_AUDIT.md.

Corrija as afirmações contraditórias identificadas em:

- README.md.
- ROADMAP.md.
- docs/REQUIREMENTS.md.

Reconcilie também AGENTS.md, docs/ARCHITECTURE.md e docs/DEVELOPMENT_LOG.md quando necessário.

A documentação deve distinguir:

- I4b concluído e versionado.
- I5a implementado e auditado.
- I5a.1 autorizado e em execução.
- I5b e I6 ainda não autorizados.
- Dependências opcionais efetivamente instaladas.
- Versão atual 0.5.0.
- Checkpoint A incompleto, com limitação histórica aceita pelo operador.

Não declare o I5a.1 concluído antes das verificações finais.

Não declare aprovação independente do I5a.1 antes da auditoria final.

### I5A-02 — MEDIUM

Consistência do contrato HTTP local.

Resolva o defeito funcional documentado pelo auditor, exclusivamente no contexto de um servidor HTTP local genérico.

A configuração aceita, a documentação e o comportamento HTTP devem ser coerentes entre si.

Preserve as restrições existentes de loopback, Host, Origin e isolamento local.

Não amplie a exposição de rede, não introduza acesso remoto e não modifique funcionalidades relacionadas a arquivos de mídia ou dados de sessões.

Utilize testes sintéticos genéricos para comprovar a correção.

### I5A-03 — LOW

Sanitização de erros da CLI.

Corrija o cenário de mensagens de erro identificado pelo auditor.

Garanta que falhas genéricas de execução do servidor não exponham caminhos privados, credenciais, diagnósticos brutos ou stack traces ao usuário.

Preserve códigos de retorno e contratos existentes.

Utilize exceções sintéticas nos testes de regressão.

### I5A-04 — LOW

Conformidade HTTP HEAD.

Corrija a inconsistência genérica identificada nas respostas HEAD produzidas pelo middleware.

Preserve códigos HTTP, cabeçalhos de segurança e semântica das respostas GET.

Utilize testes ASGI sintéticos para verificar o contrato corrigido.

Não amplie funcionalidades de reprodução ou processamento multimídia.

## 9. Estratégia de implementação

Utilize TDD com evidências verificáveis.

### RED

- Adicione testes de regressão para os defeitos funcionais autorizados.
- Execute os testes antes das correções correspondentes.
- Registre quais falhas foram efetivamente reproduzidas.
- Diferencie falhas esperadas de erros de preparação das fixtures.

### GREEN

- Implemente as menores correções necessárias.
- Execute os testes de regressão.
- Execute a suíte completa.
- Preserve os contratos existentes.

### REFACTOR

- Remova duplicações introduzidas pelas correções, quando necessário.
- Não realize refatorações arquiteturais amplas.
- Não modifique módulos protegidos.
- Execute novamente a suíte completa.

Não invente quantidades de testes ou resultados intermediários.

Para a correção documental, utilize verificações de consistência e inspeção objetiva, sem criar testes artificiais apenas para aumentar a contagem.

## 10. Arquivos autorizados

### Novos arquivos

- docs/I5A_HARDENING_AUTHORIZATION.md
- docs/I5A_REVIEW_FIXES.md
- tests/test_dashboard_hardening.py

### Arquivos existentes passíveis de alterações localizadas

- src/neuropilot_local/dashboard_api.py
- src/neuropilot_local/dashboard_server.py
- src/neuropilot_local/cli.py
- AGENTS.md
- README.md
- ROADMAP.md
- docs/ARCHITECTURE.md
- docs/REQUIREMENTS.md
- docs/DEVELOPMENT_LOG.md

Não modifique um arquivo apenas porque sua alteração está autorizada.

Caso a solução exija modificar outro arquivo, apresente a justificativa e aguarde autorização humana.

## 11. Arquivos protegidos

Preserve integralmente:

- src/neuropilot_local/dashboard_service.py
- src/neuropilot_local/dashboard_schemas.py
- src/neuropilot_local/storage.py
- src/neuropilot_local/manifest.py
- src/neuropilot_local/quality.py
- src/neuropilot_local/resources.py
- src/neuropilot_local/report.py
- src/neuropilot_local/recorder.py
- src/neuropilot_local/session.py
- src/neuropilot_local/paths.py
- src/neuropilot_local/json_io.py
- src/neuropilot_local/config.py
- src/neuropilot_local/errors.py
- src/neuropilot_local/__init__.py
- requirements.txt
- requirements-dashboard.txt
- .gitignore
- Todos os testes anteriores.
- docs/I5_PLAN_draft.md
- docs/I5_PLAN.md
- docs/I5_AUTHORIZATION.md
- docs/I5A_IMPLEMENTATION_REPORT.md
- docs/I5A_AUDIT.md
- Todos os relatórios e auditorias históricos.

Os diretórios históricos src/controller/ e src/dataset/ devem permanecer vazios e inalterados.

## 12. Restrições absolutas

- Não instalar, atualizar ou desinstalar dependências.
- Não modificar o sistema operacional.
- Não utilizar sudo.
- Não modificar o ambiente Conda.
- Não acessar data/sessions/ ou configs/local/.
- Não acessar credenciais ou gravações privadas.
- Não utilizar dados de drones ou simuladores.
- Não executar capturas.
- Não executar FFmpeg ou FFprobe.
- Não consultar sensores.
- Não desenvolver funcionalidades de treinamento, controle ou navegação.
- Não realizar novas análises de gravações.
- Não criar séries temporais de sessões.
- Não modificar funcionalidades de gravação ou reprodução.
- Não realizar avaliação experimental.
- Não criar frontend.
- Não iniciar I5b ou I6.
- Não alterar a versão da aplicação.
- Não realizar stage, commit, fetch, pull ou push.
- Não transmitir dados a serviços externos.

Utilize exclusivamente fixtures sintéticas genéricas nas verificações autorizadas.

## 13. Checkpoint final

Execute:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider

neuropilot/bin/python -m pip check
neuropilot/bin/python -m pip list --format=json

git diff --check
git diff --check aac8c10
git status --short --untracked-files=all
git rev-parse HEAD
```

Execute também separadamente:

- Os 885 testes existentes, excluindo apenas o novo arquivo de testes do hardening.
- Os novos testes de regressão.

Confirme:

- Preservação dos 885 testes anteriores.
- Aprovação dos novos testes.
- Ausência de alterações no inventário de dependências.
- Preservação dos hashes dos arquivos protegidos.
- Preservação da auditoria original.
- Ausência de alterações não autorizadas.
- Validade dos links relativos dos documentos modificados e novos.
- Ausência de problemas de formatação nos arquivos não rastreados.
- HEAD permanece em aac8c10.
- Versão permanece em 0.5.0.
- experimental_evaluation permanece not_evaluated.

Não apresente resultados como aprovados quando não tiver conseguido verificá-los.

## 14. Relatório de implementação

Crie:

docs/I5A_REVIEW_FIXES.md

O documento deverá conter:

1. Resumo executivo.
2. Autorização humana D01–D08.
3. Baseline inicial efetivamente verificada.
4. Aceitação formal da limitação do Checkpoint A.
5. Matriz de tratamento dos quatro achados.
6. Evidências anteriores às correções.
7. Correções realizadas.
8. Arquivos e linhas relevantes.
9. Evidências RED.
10. Evidências GREEN.
11. Evidências REFACTOR.
12. Quantidade de testes anteriores e novos.
13. Resultados das verificações finais.
14. Preservação dos arquivos protegidos.
15. Preservação das dependências.
16. Limitações e dívidas técnicas remanescentes.
17. Desvios da autorização, se houver.
18. Estado final do Git.
19. Encaminhamento para auditoria independente.

Para cada achado, utilize uma das classificações:

- FIX IMPLEMENTED — AWAITING INDEPENDENT AUDIT.
- PARTIALLY ADDRESSED.
- NOT ADDRESSED.

Não atribua a si mesmo um parecer de auditoria independente.

## 15. Encerramento obrigatório

Após concluir as correções e verificações:

- Apresente o relatório completo ao operador.
- Informe o total efetivo de testes aprovados.
- Informe os arquivos criados e modificados.
- Informe qualquer limitação ou desvio.
- Confirme que nenhum commit foi realizado.
- Aguarde auditoria independente.

Não inicie novas tarefas.

Não inicie o frontend.

Não realize correções adicionais fora dos quatro achados autorizados.

A execução do I5a.1 está formalmente autorizada pelo operador humano.
