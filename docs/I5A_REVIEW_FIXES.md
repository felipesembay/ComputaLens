# NeuroPilot — Relatório de implementação do I5a.1 (correções da auditoria do I5a)

- **Data:** 2026-12-10.
- **Autorização:** [I5A_HARDENING_AUTHORIZATION.md](I5A_HARDENING_AUTHORIZATION.md).
- **Fonte dos achados:** [I5A_AUDIT.md](I5A_AUDIT.md), preservada byte a byte.
- **Categorias:** *observado pelo agente* (comando executado nesta rodada), *fornecido pelo operador/auditor* (não reproduzido), *não verificado*.

## 1. Resumo executivo

Os quatro achados autorizados (`I5A-01` a `I5A-04`) receberam correção, todas aguardando auditoria independente. A suíte passou de 885 para **921 testes aprovados** com `-W error` (885 anteriores sem alteração + 36 novos). Nenhuma dependência foi instalada, atualizada ou removida; os arquivos protegidos mantiveram os mesmos hashes; versão 0.5.0; `HEAD` em `aac8c10`; nenhum stage ou commit. Este relatório não atribui parecer de auditoria.

## 2. Autorização humana D01–D08

| ID | Decisão | Cumprimento |
| --- | --- | --- |
| D01 | Aceitar a limitação histórica do Checkpoint A, sem reclassificá-lo | §4 |
| D02 | Corrigir as inconsistências documentais (`I5A-01`) | §7.1 |
| D03 | Corrigir a inconsistência entre endereço do servidor e validação das requisições (`I5A-02`), preservando as restrições | §7.2 |
| D04 | Corrigir a sanitização de erros da CLI (`I5A-03`) | §7.3 |
| D05 | Corrigir a conformidade das respostas `HEAD` (`I5A-04`) | §7.4 |
| D06 | Preservar as dívidas técnicas aceitas | §16; nenhuma virou tarefa |
| D07 | Preservar os 885 testes e acrescentar só regressões relacionadas | §12 |
| D08 | Versão 0.5.0; sem frontend, I5b, I6, stage ou commit | §13, §18 |

## 3. Baseline inicial efetivamente verificada

Observado pelo agente antes de qualquer alteração:

| Verificação | Resultado |
| --- | --- |
| `git status --short --untracked-files=all` | 7 modificados e 13 não rastreados, exatamente os listados na seção 3 da autorização |
| `git rev-parse HEAD` | `aac8c10e7858d75b8a78f9fe4b1c5c054516b57d` |
| `git diff --stat aac8c10` | 7 arquivos, 93 inserções, 10 remoções |
| `git diff --check` e `git diff --check aac8c10` | código 0 |
| `neuropilot/bin/python --version` | `Python 3.12.3` |
| `pip check` | `No broken requirements found.` |
| `pip list --format=json` | 122 pacotes (SHA-256 da saída `59f9cac0…e9d2`) |
| Suíte completa com `-W error` | `885 passed in 7.54s` |
| SHA-256 de 52 arquivos protegidos (módulos, requisitos, `.gitignore`, testes, auditorias, planos, relatórios e script) | registrados antes das alterações |

Os documentos obrigatórios da seção 4 da autorização foram lidos; nenhuma divergência material entre a autorização e a auditoria foi encontrada.

## 4. Aceitação formal da limitação do Checkpoint A

Classificação mantida: **`INCOMPLETE — Historical evidence unavailable`**.

O operador aceitou formalmente a limitação histórica (D01), com base em verificações do estado atual reportadas na autorização e na auditoria: 111/111 dependências anteriores nas versões fixadas, 10 adicionais autorizadas, nenhuma divergência no inventário, `pip check` aprovado, 727 testes anteriores preservados e 885 reproduzidos pelo auditor. A aceitação não recupera a evidência ausente. Nenhum registro de dry-run ou inventário pré-instalação foi criado, e nada foi desinstalado ou reinstalado.

## 5. Matriz de tratamento dos quatro achados

| ID | Severidade | Resumo | Classificação |
| --- | --- | --- | --- |
| `I5A-01` | MEDIUM | Documentos com afirmações contraditórias | **FIX IMPLEMENTED — AWAITING INDEPENDENT AUDIT** |
| `I5A-02` | MEDIUM | Servidor anuncia URL loopback que o próprio middleware recusa; `Host` sensível a maiúsculas | **FIX IMPLEMENTED — AWAITING INDEPENDENT AUDIT** |
| `I5A-03` | LOW | Erros durante `server.serve()` sem sanitização; raiz relativa não redigida | **FIX IMPLEMENTED — AWAITING INDEPENDENT AUDIT** |
| `I5A-04` | LOW | Recusas a `HEAD` com corpo na mensagem ASGI | **FIX IMPLEMENTED — AWAITING INDEPENDENT AUDIT** |

## 6. Evidências anteriores às correções

Observado pelo agente:

- **`I5A-01`:** [README.md](../README.md) dizia na linha 36 "Nenhuma dependência foi instalada" e na linha 187 "versionamento aguarda aprovação humana … I5 e I6 permanecem não autorizados"; [ROADMAP.md](../ROADMAP.md) linha 22, "versionamento aguarda aprovação humana"; [REQUIREMENTS.md](REQUIREMENTS.md) linha 68, "Versionamento aguarda aprovação humana; I5 e I6 permanecem não autorizados". A busca encontrou ainda três frases desatualizadas não listadas pela auditoria: `ROADMAP.md` linha 114 e [ARCHITECTURE.md](ARCHITECTURE.md) linhas 7 e 163.
- **`I5A-02`:** servidor real em `127.0.0.2`, porta efêmera, respondeu `host_not_allowed` à própria URL anunciada; `Host: LOCALHOST:8765` recebeu 400; `Origin` em maiúsculas recebeu 403.
- **`I5A-03`:** exceções sintéticas lançadas por `serve()` imprimiram caminho fictício (`/home/alice`) e senha fictícia em `stderr`; `RuntimeError` escapou da CLI sem tratamento; raiz relativa apareceu literalmente na mensagem.
- **`I5A-04`:** chamada ASGI direta com `HEAD` e recusa (Host errado, Host ausente, Origin errada, `Sec-Fetch-Site` cross-site) enviou o envelope JSON no corpo.

## 7. Correções realizadas

### 7.1 `I5A-01` — reconciliação documental

- `README.md`: dependências opcionais descritas como instaladas, com `requirements.txt` inalterado; parágrafo final com o versionamento do I4b em `aac8c10`; estado do I5a e do I5a.1; regra de `Host`; contagem de testes.
- `ROADMAP.md`: linha I4 com `aac8c10`; estado do I5a e do I5a.1; frase da linha 114 reescrita no passado.
- `docs/REQUIREMENTS.md`: parágrafos de estado, `RES-10` e Checkpoint A.
- `docs/ARCHITECTURE.md`: título e subseção do I5a.1; duas frases desatualizadas reconciliadas.
- `AGENTS.md`: registro da autorização e do estado do I5a.1.
- `docs/DEVELOPMENT_LOG.md`: entrada nova no topo; entradas históricas não foram reescritas.

O I5a.1 é descrito como autorizado e em execução, com correções aguardando auditoria; não é declarado encerrado nem aprovado.

### 7.2 `I5A-02` — contrato HTTP local

- `create_app` e `LocalSecurityMiddleware` recebem `host` (padrão `127.0.0.1`); `DashboardServer` passa o endereço vinculado.
- Aceitos: `127.0.0.1`, `localhost`, `[::1]` e o endereço vinculado, sempre com a porta efetiva. `Origin` aceita `http://` mais um desses.
- `Host` e `Origin` são comparados após `bytes.lower()` (afeta somente ASCII).
- Restrições preservadas: um endereço não loopback passado à aplicação é recusado com `ValueError`; outros endereços de `127.0.0.0/8` não vinculados, outras portas, outros nomes, `https` e `null` continuam recusados; `validate_server_config` não mudou; nenhum CORS.

### 7.3 `I5A-03` — erros da CLI

- Nova função `_dashboard_error`, usada na criação e na execução do servidor.
- `OSError` e erros do projeto: mensagem passada por `sanitize_text`, com a raiz (como digitada, quando contém separador, e em forma absoluta) substituída por `<raiz>`. Raiz `.` ou `/` não é substituída literalmente, para não corromper a pontuação.
- Qualquer outra `Exception` durante `serve()`: mensagem fixa, sem detalhes nem traceback. A auditoria recomendava tratar `OSError`/`NeuroPilotError`; a cobertura de outras exceções atende à exigência da autorização de não expor stack traces.
- Códigos de saída preservados: 1 em falha, 130 em `KeyboardInterrupt`, 0 em encerramento ordenado.

### 7.4 `I5A-04` — `HEAD` sem corpo

- Um único invólucro `_without_body` é aplicado ao `send` quando o método é `HEAD`, cobrindo recusas do middleware e respostas da aplicação; a condição equivalente em `secured_send` foi removida.
- Status e cabeçalhos, inclusive `Content-Length` e os de segurança, são os mesmos do `GET`. Rotas e entrega de mídia não foram alteradas.

## 8. Arquivos e linhas relevantes

| Arquivo | Trecho |
| --- | --- |
| [dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L67-L84) | `_loopback_authority` e `_without_body` |
| [dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L87-L94) | Conjuntos de `Host` e `Origin` |
| [dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L111-L126) | Aplicação de `HEAD` e comparação sem distinção de maiúsculas |
| [dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L143) | `create_app(..., host=...)` |
| [dashboard_server.py](../src/neuropilot_local/dashboard_server.py#L95) | Endereço vinculado repassado à aplicação |
| [cli.py](../src/neuropilot_local/cli.py#L82-L112) | `_dashboard_error` e tratamento em `_dashboard` |
| [test_dashboard_hardening.py](../tests/test_dashboard_hardening.py) | 36 regressões |

Criados: `docs/I5A_HARDENING_AUTHORIZATION.md` (texto extraído do registro da conversa, sem redigitação, com nota de proveniência), `docs/I5A_REVIEW_FIXES.md`, `tests/test_dashboard_hardening.py`. Modificados: `dashboard_api.py`, `dashboard_server.py`, `cli.py`, `AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`, `docs/DEVELOPMENT_LOG.md`.

## 9. Evidências RED

Testes escritos antes de qualquer alteração de código: **`32 failed, 4 passed`**.

| Grupo | Casos | Natureza |
| --- | --- | --- |
| Defeito reproduzido pelo comportamento | 14 | `LOCALHOST` (2), `Origin` em maiúsculas (1), servidor real em `127.0.0.2` (1), erros de `serve()` (5), raiz relativa (1), `HEAD` recusado (4) |
| Falha por interface ainda inexistente | 18 | `TypeError: create_app() got an unexpected keyword argument 'host'`; não são evidência independente do defeito |
| Aprovados antes da correção (guardas de não regressão) | 4 | aplicação padrão não aceita todo `127/8`; `KeyboardInterrupt` retorna 130; raiz `.` não corrompe mensagens; `HEAD` aceito sem corpo |

Nenhuma falha foi causada por erro de preparação das fixtures. `I5A-01` é documental e foi verificado por busca e inspeção (§6), sem testes artificiais.

## 10. Evidências GREEN

Após as correções: `tests/test_dashboard_hardening.py` → `36 passed in 0.67s`; suíte completa → `921 passed in 7.45s`. Nenhum teste precisou ser ajustado entre RED e GREEN.

## 11. Evidências REFACTOR

Apenas quebra de linhas longas introduzidas pelas correções (docstrings e a chamada de `uvicorn.Config`). Suíte completa três vezes: `921 passed` em cada. Depois do último ajuste de docstring, nova execução na §13.

## 12. Quantidade de testes anteriores e novos

- Anteriores: **885**, em arquivos não modificados.
- Novos: **36** em `tests/test_dashboard_hardening.py` (`I5A-02`: 23, um deles a integração com socket real restrito a loopback; `I5A-03`: 8; `I5A-04`: 5). Contagem inclui parametrizações.
- Total: **921**.

## 13. Resultados das verificações finais

| Verificação | Resultado observado |
| --- | --- |
| Suíte completa (`-W error -p no:cacheprovider`) | `921 passed in 7.60s` |
| 885 anteriores (`--ignore=tests/test_dashboard_hardening.py`) | `885 passed in 7.02s` |
| Somente os novos | `36 passed in 0.76s` |
| `pip check` | `No broken requirements found.` |
| `pip list --format=json` | idêntico byte a byte ao inventário inicial |
| `git diff --check` e `git diff --check aac8c10` | código 0 |
| Hashes dos 52 arquivos protegidos | todos conferem |
| `git rev-parse HEAD` | `aac8c10e7858d75b8a78f9fe4b1c5c054516b57d` |
| Arquivos no stage | 0 |
| `__version__` | `0.5.0` |
| `experimental_evaluation` | `not_evaluated` (contratos em arquivos protegidos e inalterados) |
| Links relativos e formatação de não rastreados | sem problemas (§18) |

## 14. Preservação dos arquivos protegidos

`sha256sum -c` sobre os 52 hashes iniciais não apontou diferença. A lista inclui `dashboard_service.py`, `dashboard_schemas.py`, os demais módulos protegidos, `requirements.txt`, `requirements-dashboard.txt`, `.gitignore`, todos os testes anteriores, `I5_PLAN.md`, `I5_PLAN_draft.md`, `I5_AUTHORIZATION.md`, `I5A_IMPLEMENTATION_REPORT.md`, `I5A_AUDIT.md` e os relatórios históricos. `src/controller/` e `src/dataset/` continuam vazios.

## 15. Preservação das dependências

Nenhuma instalação, atualização ou remoção. Inventário final de 122 pacotes idêntico ao inicial. Nenhuma importação nova de terceiros; `ipaddress` é da biblioteca padrão.

## 16. Limitações e dívidas técnicas remanescentes

Preservadas por D06: Uvicorn fixado com a sobrescrita de `capture_signals`; `httpx.ASGITransport`; `opentelemetry-api` obrigatória e inativa; acoplamentos a nomes internos; ausência de cache; ausência de rota Markdown bruta; `I4B-06`; compatibilidade multimídia em navegadores não verificada.

Relacionadas a esta rodada:

- Exceções durante o atendimento de uma requisição continuam registradas pelo Uvicorn no `stderr` local, com traceback (limitação já documentada no I5a; não faz parte de `I5A-03`, que trata os erros da CLI). A resposta HTTP não as expõe.
- A sanitização é heurística: uma raiz relativa de um único componente, sem separador, não é substituída; caminhos com espaços fora da raiz podem ser redigidos só parcialmente.
- Em falha inesperada do servidor, o operador não recebe detalhes para diagnóstico.
- `Host` com forma IPv6 não canônica continua recusado.
- Bind IPv6 `::1` real não foi exercitado. A integração em `127.0.0.2` depende de o Linux atender todo o `127.0.0.0/8` no loopback.

## 17. Desvios da autorização

Nenhum identificado. Escolhas feitas dentro do escopo, para conferência do auditor: tratamento de qualquer `Exception` em `serve()` (§7.3); reconciliação de três frases desatualizadas além das listadas pela auditoria, em arquivos autorizados (§6); comparação de `Host`/`Origin` sem distinção de maiúsculas, conforme recomendado pela auditoria.

## 18. Estado final do Git

```text
 M AGENTS.md
 M README.md
 M ROADMAP.md
 M docs/ARCHITECTURE.md
 M docs/DEVELOPMENT_LOG.md
 M docs/REQUIREMENTS.md
 M src/neuropilot_local/cli.py
?? docs/I5A_AUDIT.md
?? docs/I5A_HARDENING_AUTHORIZATION.md
?? docs/I5A_IMPLEMENTATION_REPORT.md
?? docs/I5A_REVIEW_FIXES.md
?? docs/I5_AUTHORIZATION.md
?? docs/I5_PLAN.md
?? docs/I5_PLAN_draft.md
?? requirements-dashboard.txt
?? src/neuropilot_local/dashboard_api.py
?? src/neuropilot_local/dashboard_schemas.py
?? src/neuropilot_local/dashboard_server.py
?? src/neuropilot_local/dashboard_service.py
?? tests/test_dashboard_api.py
?? tests/test_dashboard_cli.py
?? tests/test_dashboard_hardening.py
?? tests/test_dashboard_service.py
```

`HEAD` em `aac8c10`; nada no stage; nenhum commit, fetch, pull ou push.

Após a redação deste relatório: 165 links relativos dos documentos modificados e novos apontam para destinos existentes; os 16 arquivos não rastreados não têm espaços finais, CRLF nem falta de quebra de linha final; a suíte completa voltou a aprovar 921 testes (`921 passed in 7.58s`); `pip check`, inventário, hashes protegidos, `git diff --check` e `HEAD` repetiram os resultados da §13.

## 19. Encaminhamento para auditoria independente

1. Reproduzir `921 passed`, os 885 isolados e os 36 novos.
2. Revisar `I5A-02`: conjunto de `Host`/`Origin` e ausência de ampliação de exposição.
3. Revisar `I5A-03`: mensagens da CLI e a decisão de suprimir detalhes de exceções inesperadas.
4. Revisar `I5A-04` por chamada ASGI direta.
5. Conferir a coerência documental de `I5A-01`.
6. Persistir o parecer integral no repositório antes de qualquer nova correção.

O I5b permanece não autorizado.
