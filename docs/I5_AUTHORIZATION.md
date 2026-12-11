# NeuroPilot — Autorização formal consolidada do I5a

> **Proveniência:** texto integral da autorização fornecida pelo operador Felipe Sembay em 2026-12-10, persistido sem alterações de conteúdo pelo agente implementador antes de qualquer instalação ou código. O Markdown foi apenas reformatado para o repositório. Substitui as mensagens anteriores de autorização e adendos do I5a, que não continham a autorização integral.

## 1. Autorização humana

Esta mensagem constitui a autorização formal do operador Felipe Sembay para implementação do I5a — Backend do Dashboard Local.

Substitui integralmente as instruções anteriores de autorização e seus adendos.

As decisões Q1–Q8 e os ajustes A01–A06 foram aprovados pelo operador e consolidados pelo Gemini 4 Neon em docs/I5_PLAN.md.

Sua responsabilidade é implementar exclusivamente a camada genérica de consulta e apresentação de relatórios locais existentes.

## 2. Baseline oficial

- Diretório: ~/Projeto/NeuroPilot.
- Branch: main.
- HEAD: aac8c10e7858d75b8a78f9fe4b1c5c054516b57d.
- Versão: 0.5.0.
- I0 até I4b/I4b.1 concluídos e versionados.
- Auditoria final I4b/I4b.1: APPROVED.
- Baseline histórica: 727 testes aprovados.
- Última execução pelo operador: 727 passed in 4.53s.
- HEAD e referência local origin/main alinhados: 0 / 0.
- Python 3.12.3.
- Node.js 22.18.0.
- npm 10.9.3.
- Google Chrome e Firefox disponíveis.
- pip check sem dependências quebradas na última verificação.
- experimental_evaluation = not_evaluated.

Alterações não versionadas esperadas:

- docs/I5_PLAN_draft.md — 406 linhas.
- docs/I5_PLAN.md — 348 linhas.

A confirmação anterior do estado do repositório não substitui a execução da suíte de testes nesta etapa.

Não execute fetch para confirmar a referência remota.

## 3. Documentação obrigatória

Leia integralmente:

- AGENTS.md
- README.md
- ROADMAP.md
- docs/ARCHITECTURE.md
- docs/REQUIREMENTS.md
- docs/DEVELOPMENT_LOG.md
- docs/I4B_PLAN.md
- docs/I4B_AUTHORIZATION.md
- docs/I4B_IMPLEMENTATION_REPORT.md
- docs/I4B_AUDIT.md
- docs/I4B_REVIEW_FIXES.md
- docs/I4B_FINAL_AUDIT.md
- docs/I5_PLAN_draft.md
- docs/I5_PLAN.md

Inspecione os contratos públicos dos módulos existentes necessários à implementação.

Preserve integralmente os dois documentos de planejamento do I5.

Não os recrie, reescreva ou consolide novamente.

Caso encontre contradições materiais entre o planejamento definitivo e esta autorização, interrompa e solicite decisão humana.

## 4. Persistência da autorização

Após verificar a coerência documental e antes de instalar dependências ou implementar código:

1. Persista integralmente esta mensagem em docs/I5_AUTHORIZATION.md.
2. Atualize AGENTS.md exclusivamente para registrar a autorização específica do I5a.
3. Reconcilie nos documentos principais o encerramento e versionamento do I4b.
4. Registre que o I5a está autorizado, mas ainda não concluído.
5. Preserve todas as restrições permanentes que não foram explicitamente alteradas nesta autorização.

A autorização é limitada ao I5a e não constitui autorização para I5b ou I6.

## 5. Decisões arquiteturais Q1–Q8

### Q1 — Stack

Backend autorizado:

- FastAPI.
- Pydantic v2.
- Uvicorn sem extras desnecessários.
- Python 3.12.3.

Stack futura do frontend:

- React.
- TypeScript.
- Vite.
- Tailwind CSS.
- shadcn/ui seletivo.
- Recharts.

A stack frontend está aprovada arquiteturalmente, mas sua instalação e implementação não estão autorizadas nesta etapa.

### Q2 — Dependências

Criar requirements-dashboard.txt.

Preservar requirements.txt integralmente.

Registrar versões efetivamente resolvidas das dependências adicionais.

### Q3 — Fonte canônica

Utilizar report.json como fonte canônica dos resultados técnicos.

Quando ausente, inválido ou inconsistente, apresentar somente metadados administrativos seguros e estados de disponibilidade dos artefatos.

Reutilizar contratos existentes quando apropriado.

Não reimplementar o Report Builder.

### Q4 — Estatísticas

Apresentar exclusivamente estatísticas computacionais genéricas já consolidadas nos relatórios existentes.

Não implementar resources/series.

Não criar leitores temporais de resources.jsonl, novos pipelines de análise, downsampling, processamento de quadros ou extração de características.

### Q5 — Distribuição

No futuro I5b, versionar código-fonte e lockfile.

Não versionar builds compilados, node_modules ou caches.

Não criar frontend nesta etapa.

### Q6 — Playwright

Reservado ao I5b.

Avaliar futuramente a compatibilidade com o Google Chrome existente antes de solicitar instalação adicional de navegadores.

Não instalar Playwright nesta etapa.

### Q7 — CLI

Implementar o comando dashboard conforme o planejamento definitivo.

- Porta padrão: 8765.
- Host padrão: 127.0.0.1.
- Bind exclusivamente loopback.
- Execução em primeiro plano.
- Sem abertura automática de navegador.
- Porta 0 permitida para testes.
- Portas não privilegiadas para utilização normal.

Qualquer suporte a diretório estático deve permanecer confinado a uma raiz explicitamente autorizada, sem exposição arbitrária do filesystem.

### Q8 — Baseline

Preservar o commit-base aac8c10, a versão 0.5.0 e os 727 testes existentes.

## 6. Ajustes arquiteturais A01–A06

### A01 — Dependências opcionais

Utilizar importações localizadas das dependências do dashboard.

Os sete comandos anteriores devem continuar funcionando sem FastAPI, Pydantic e Uvicorn.

Quando as dependências estiverem ausentes, dashboard deve apresentar erro claro, sanitizado e documentado.

### A02 — Projeção segura

Não retornar report.json ou manifest.json bruto.

Utilizar contratos Pydantic v2, allowlists explícitas e sanitização.

Não expor caminhos absolutos, credenciais, configurações privadas ou diagnósticos brutos.

Tratar conteúdo dos artefatos como não confiável.

Digest válido não equivale a autorização de exposição integral.

### A03 — Escopo

Consumir exclusivamente metadados administrativos, relatórios genéricos de integridade de arquivos e estatísticas computacionais consolidadas.

Não introduzir análises adicionais de gravações, processamento de quadros, avaliação de pilotagem, séries temporais de sessões ou funcionalidades de treinamento.

### A04 — Reprodução manual

Eventual reprodução multimídia deverá ser genérica, manual e somente leitura.

Não prometer compatibilidade universal com MKV/H.264.

Não executar transcodificação, remux ou processamento de vídeo.

Utilizar exclusivamente fixtures multimídia genéricas sintéticas nas verificações autorizadas.

### A05 — Versionamento

Consultar dinamicamente __version__.

Preservar 0.5.0 durante I5a e I5b.

A versão 0.6.0 será introduzida somente no encerramento completo do I5, mediante autorização posterior.

### A06 — Limites e consistência

Distinguir:

- Limites de leitura.
- Limites de quantidade de entradas.
- Limites de tamanho das respostas.
- Limites de paginação.
- Limitações herdadas.

Preservar e documentar a limitação aceita I4B-06.

Não apresentar paginação como garantia de leitura limitada.

Não declarar garantias de segurança que não tenham sido demonstradas.

## 7. Política formal de instalação

Está expressamente autorizada a instalação de:

- FastAPI.
- Pydantic v2.
- Uvicorn sem extras.
- Dependências transitivas estritamente necessárias, incluindo Starlette quando exigida pela resolução.

A instalação deve ocorrer exclusivamente no ambiente virtual neuropilot/.

Utilizar neuropilot/bin/python -m pip.

Não utilizar pip global, Conda, sudo ou gerenciadores de pacotes do sistema operacional.

Não atualizar pip.

Não executar upgrades indiscriminados.

Não instalar dependências frontend ou navegadores.

Não modificar requirements.txt.

Não alterar versões de dependências preexistentes sem autorização humana adicional.

### Checkpoint A — Antes da instalação

Registrar:

- git status --short.
- git rev-parse HEAD.
- Versão do Python.
- pip check.
- Inventário das versões instaladas.
- Resultado da suíte completa.

Executar:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider
```

Resultado esperado: 727 testes aprovados.

Se houver falha, interromper.

### Resolução prévia

Avaliar a resolução de dependências antes da instalação, preferencialmente utilizando pip dry-run e restrições derivadas das versões preexistentes.

Selecionar versões compatíveis com Python 3.12.3 e com o ambiente atual.

Se a resolução exigir atualização, downgrade ou remoção de pacote preexistente, interromper e solicitar autorização.

Registrar dependências diretas e transitivas efetivamente adicionadas.

Fixar as versões adicionais necessárias em requirements-dashboard.txt.

Não copiar indiscriminadamente todo o pip freeze.

### Checkpoint B — Após a instalação

Executar:

```bash
neuropilot/bin/python -m pip check

PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider
```

Comparar os inventários anterior e posterior.

Confirmar:

- 727 testes aprovados.
- Nenhuma dependência quebrada.
- Nenhuma versão preexistente alterada sem autorização.
- requirements.txt preservado.

Se houver regressão, interromper antes da implementação.

Não modificar módulos protegidos para compensar problemas introduzidos pelas dependências.

## 8. Arquitetura autorizada

Criar:

- src/neuropilot_local/dashboard_schemas.py
- src/neuropilot_local/dashboard_service.py
- src/neuropilot_local/dashboard_api.py
- src/neuropilot_local/dashboard_server.py

Responsabilidades:

dashboard_schemas.py:

- Contratos tipados de apresentação.
- Estados explícitos de disponibilidade.
- Validação das respostas.

dashboard_service.py:

- Consulta genérica de catálogo.
- Projeção segura de metadados.
- Consulta de relatórios consolidados.
- Tratamento de estados ausentes, inválidos e inconsistentes.
- Ausência de efeitos colaterais.

dashboard_api.py:

- Rotas REST versionadas.
- Respostas tipadas.
- Tratamento sanitizado de erros.
- Métodos somente leitura.
- Segurança HTTP local.

dashboard_server.py:

- Inicialização exclusivamente em loopback.
- Configuração validada.
- Ciclo de vida local.
- Encerramento ordenado.

Alterar cli.py exclusivamente para integrar dashboard, preservando os sete comandos anteriores.

Não introduzir novas regras de negócio de gravação, análise ou consolidação.

## 9. Contratos da API

Implementar os contratos genéricos aprovados no planejamento definitivo, incluindo:

- GET /api/v1/health
- GET /api/v1/about
- GET /api/v1/overview
- GET /api/v1/sessions
- GET /api/v1/sessions/{session_id}

Suporte HEAD quando aplicável.

Eventuais rotas de apresentação Markdown ou entrega manual de mídia genérica deverão respeitar integralmente as restrições de privacidade, confinamento e leitura.

Não servir Markdown bruto contendo informações privadas.

Não servir arquivos arbitrários do filesystem.

Não implementar resources/series.

Não aceitar POST, PUT, PATCH ou DELETE para operações da aplicação.

Não implementar endpoints de gravação, processamento, treinamento, controle ou alteração de sessões.

Distinguir:

- Estado administrativo.
- Disponibilidade de artefatos.
- Integridade técnica.
- Inconsistências.
- Avaliação experimental.

experimental_evaluation deve permanecer not_evaluated.

Valores indisponíveis devem permanecer null, acompanhados de motivo quando disponível.

## 10. Segurança e privacidade

Implementar e verificar:

- Bind exclusivamente loopback.
- Validação de Host.
- Política de mesma origem.
- Ausência de CORS permissivo.
- Content-Security-Policy restritiva.
- X-Content-Type-Options: nosniff.
- Referrer-Policy: no-referrer.
- X-Frame-Options: DENY.
- Cache-Control: no-store nas respostas da API.
- Ausência de telemetria.
- Ausência de serviços externos.
- Ausência de CDN.
- Ausência de stacktraces nas respostas HTTP.
- Ausência de caminhos privados nos diagnósticos públicos.

A raiz de consulta deve ser explicitamente fornecida.

A aplicação não pode criar, reparar, editar ou remover arquivos da raiz de sessões.

Não declarar proteção absoluta contra processos locais concorrentes ou limitações de filesystem não demonstradas.

## 11. Metodologia e testes

Adotar RED → GREEN → REFACTOR.

Criar:

- tests/test_dashboard_service.py
- tests/test_dashboard_api.py
- tests/test_dashboard_cli.py

Preservar integralmente os 727 testes anteriores.

Utilizar exclusivamente fixtures sintéticas em tmp_path.

Cobrir:

- Compatibilidade com manifestos existentes.
- Catálogo vazio.
- Entradas inválidas.
- Relatórios ausentes.
- Relatórios inválidos.
- Estados inconsistentes.
- Projeção allowlisted.
- Ausência de exposição de caminhos e segredos fictícios.
- Preservação de null.
- Versionamento dinâmico.
- Métodos HTTP não permitidos.
- Configuração exclusivamente loopback.
- Limites de leitura e resposta.
- Ausência de efeitos colaterais.
- Dependências opcionais.
- Compatibilidade dos comandos anteriores.
- Encerramento local ordenado.

Testes HTTP de integração poderão utilizar exclusivamente loopback e fixtures sintéticas.

Não executar FFmpeg ou FFprobe.

Não consultar hardware, sensores ou gravações reais.

Registrar evidências efetivas de RED, GREEN e REFACTOR.

Não estabelecer metas arbitrárias de quantidade de testes.

Não inventar resultados, benchmarks ou percentuais de cobertura.

## 12. Arquivos autorizados

Novos:

- docs/I5_AUTHORIZATION.md
- docs/I5A_IMPLEMENTATION_REPORT.md
- requirements-dashboard.txt
- src/neuropilot_local/dashboard_schemas.py
- src/neuropilot_local/dashboard_service.py
- src/neuropilot_local/dashboard_api.py
- src/neuropilot_local/dashboard_server.py
- tests/test_dashboard_service.py
- tests/test_dashboard_api.py
- tests/test_dashboard_cli.py

Alterações localizadas:

- src/neuropilot_local/cli.py
- AGENTS.md
- README.md
- ROADMAP.md
- docs/ARCHITECTURE.md
- docs/REQUIREMENTS.md
- docs/DEVELOPMENT_LOG.md

Qualquer outro arquivo exige autorização humana adicional.

## 13. Arquivos protegidos

Não modificar:

- storage.py
- manifest.py
- quality.py
- resources.py
- report.py
- recorder.py
- session.py
- paths.py
- json_io.py
- config.py
- errors.py
- __init__.py
- requirements.txt
- .gitignore
- Testes anteriores.
- Auditorias anteriores.
- Planejamentos históricos.
- docs/I5_PLAN_draft.md.
- docs/I5_PLAN.md.
- src/controller/.
- src/dataset/.

Caso algum requisito não possa ser implementado sem alterar um contrato protegido, interromper e solicitar autorização humana.

## 14. Restrições absolutas

- Não acessar data/sessions/ ou configs/local/.
- Não acessar gravações privadas.
- Não acessar credenciais.
- Não utilizar dados de drones ou simuladores.
- Não executar capturas.
- Não consultar sensores.
- Não executar FFmpeg ou FFprobe.
- Não coletar comandos de controle.
- Não desenvolver funcionalidades de pilotagem, navegação ou controle autônomo.
- Não desenvolver treinamento de modelos.
- Não criar datasets de treinamento.
- Não realizar avaliação experimental.
- Não modificar o sistema operacional.
- Não instalar dependências fora do ambiente autorizado.
- Não iniciar I5b.
- Não iniciar I6.
- Não elevar a versão para 0.6.0.
- Não realizar commit, fetch, pull ou push.

A única utilização de rede externa autorizada é a estritamente necessária à resolução e instalação das dependências Python aprovadas, por meio do gerenciador de pacotes.

## 15. Checkpoint C — Verificações finais

Executar:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider

neuropilot/bin/python -m pip check

git diff --check

git diff --check aac8c10

git status --short

git rev-parse HEAD
```

Verificar também arquivos novos não rastreados, pois git diff --check não os cobre automaticamente.

Confirmar:

- Preservação dos 727 testes anteriores.
- Quantidade efetiva de novos testes.
- Ausência de regressões.
- Ausência de alterações em módulos protegidos.
- Preservação de requirements.txt.
- Preservação dos dois planejamentos I5.
- Preservação da versão 0.5.0.
- experimental_evaluation = not_evaluated.
- Ausência de efeitos colaterais nas fixtures.
- Coerência documental.
- Validade dos links relativos introduzidos.

Não declarar verificações como executadas sem evidência.

## 16. Relatório de implementação

Persistir o relatório integral em:

docs/I5A_IMPLEMENTATION_REPORT.md

Incluir:

1. Baseline confirmada.
2. Matriz das decisões Q1–Q8.
3. Matriz dos ajustes A01–A06.
4. Dependências diretas e transitivas adicionadas.
5. Resultados dos checkpoints A, B e C.
6. Arquitetura efetivamente implementada.
7. Contratos da API.
8. Arquivos criados e modificados.
9. Evidências RED, GREEN e REFACTOR.
10. Resultados dos testes.
11. Evidências de preservação dos módulos protegidos.
12. Desvios do planejamento.
13. Limitações e dívidas técnicas.
14. Verificações não realizadas e respectivos motivos.
15. Restrições preservadas.
16. Estado final do Git.
17. Pendências para auditoria independente.

Distinguir implementação concluída de implementação auditada.

Não atribuir a si próprio o parecer de auditoria independente APPROVED.

## 17. Encerramento

Ao concluir, apresente um resumo técnico e aguarde auditoria independente.

Não realize commit.

Não inicie o frontend.

Não amplie unilateralmente o escopo autorizado.

Esta autorização permite iniciar o I5a após a leitura documental, verificação de coerência e persistência integral em docs/I5_AUTHORIZATION.md.
