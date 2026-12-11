# NeuroPilot — Relatório de Auditoria Independente Final do I5a/I5a.1 (Backend do Dashboard Local)

- **Escopo auditado:** correções pontuais de hardening do **I5a.1** ([dashboard_api.py](../src/neuropilot_local/dashboard_api.py), [dashboard_server.py](../src/neuropilot_local/dashboard_server.py), [cli.py](../src/neuropilot_local/cli.py), [test_dashboard_hardening.py](../tests/test_dashboard_hardening.py), [I5A_HARDENING_AUTHORIZATION.md](I5A_HARDENING_AUTHORIZATION.md), [I5A_REVIEW_FIXES.md](I5A_REVIEW_FIXES.md) e reconciliação nos seis documentos vigentes) sobre o **I5a** auditado em [I5A_AUDIT.md](I5A_AUDIT.md) e o commit-base `aac8c10e7858d75b8a78f9fe4b1c5c054516b57d` (`main`, versão `0.5.0`).
- **Natureza da auditoria:** estritamente somente leitura; nenhuma alteração foi feita em código, testes, dependências ou documentos durante a auditoria, e nenhum dado privado (`data/sessions/`, `configs/local/`, credenciais), captura, sensor, FFmpeg/FFprobe ou rede externa foi acessado.
- **Separação de categorias de evidência:**
  - **Observado diretamente pelo auditor:** execução independente de `git`, `pip check`, `pip list`, suíte completa (`921 passed`), suítes separadas (`885 passed` + `36 passed`), conferência de hashes/tamanhos dos arquivos protegidos, checagem de formatação dos 16 arquivos não rastreados, validação de 358 links relativos e inspeção integral linha a linha dos arquivos modificados e novos.
  - **Evidência histórica reportada pelo implementador:** execução intermediária RED (`32 failed, 4 passed`), GREEN (`921 passed in 7.45s`), REFACTOR e instantâneo inicial de 52 hashes SHA-256 em [I5A_REVIEW_FIXES.md](I5A_REVIEW_FIXES.md).
  - **Decisão/evidência fornecida pelo operador humano:** aprovação formal das decisões `D01`–`D08` em [I5A_HARDENING_AUTHORIZATION.md](I5A_HARDENING_AUTHORIZATION.md), incluindo a aceitação formal da limitação histórica do Checkpoint A (`D01`).

---

## 1. Resumo executivo

**Parecer:** **`APPROVED`**

Todos os **quatro achados** identificados na auditoria inicial ([I5A_AUDIT.md](I5A_AUDIT.md): `I5A-01` a `I5A-04`) foram **integralmente resolvidos** (`4/4 RESOLVED`) dentro dos limites estritos de [I5A_HARDENING_AUTHORIZATION.md](I5A_HARDENING_AUTHORIZATION.md) (`D01`–`D08`), sem ampliação de escopo, sem regressões de segurança e sem qualquer modificação em módulos, testes, dependências ou documentos protegidos.

O auditor reproduziu independentemente:
- **`921 passed in 8.69s`** na suíte completa com `-W error -p no:cacheprovider`;
- **`885 passed in 7.89s`** nos testes anteriores isolados (`--ignore=tests/test_dashboard_hardening.py`);
- **`36 passed in 1.07s`** nas novas regressões de [test_dashboard_hardening.py](../tests/test_dashboard_hardening.py).

Não há novos achados (**0 CRITICAL, 0 HIGH, 0 MEDIUM e 0 LOW bloqueadores**). O incremento **I5a / I5a.1** está tecnicamente apto para encerramento, sem necessidade de nova rodada de hardening.

---

## 2. Baseline verificada

Valores **observados diretamente pelo auditor**:

| Item | Resultado verificado pelo auditor | Estado |
| --- | --- | --- |
| Revisão Git (`git rev-parse HEAD`) | `aac8c10e7858d75b8a78f9fe4b1c5c054516b57d` (`aac8c10`) | OK |
| Versão da aplicação ([__init__.py](../src/neuropilot_local/__init__.py#L3)) | `__version__ = "0.5.0"` (SHA-256 `be38ad2e…baad` idêntico à baseline) | OK (`D08`) |
| Ambiente e dependências (`pip check` / `pip list`) | `No broken requirements found.`; `122` pacotes (`111` base + `10` dashboard + `pip==26.3`), `0` divergências | OK |
| Arquivos modificados rastreados (`git status --short`) | **7** (`AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/DEVELOPMENT_LOG.md`, `docs/REQUIREMENTS.md`, `src/neuropilot_local/cli.py`) | OK (§10 autorização) |
| Arquivos não rastreados (`--untracked-files=all`) | **16** antes da persistência desta auditoria final (13 presentes após a auditoria do I5a + os 3 novos autorizados: `docs/I5A_HARDENING_AUTHORIZATION.md`, `docs/I5A_REVIEW_FIXES.md`, `tests/test_dashboard_hardening.py`) | OK (§10 autorização) |
| Preservação da auditoria original ([I5A_AUDIT.md](I5A_AUDIT.md)) | `395` linhas, `63.420` bytes, SHA-256 `dc39195c080b70c5…` (inalterado byte a byte) | OK (§4 e §11 autorização) |
| Suíte anterior (pré-I5a.1) | **`885 passed in 7.89s`** (`-W error -p no:cacheprovider`) | OK (`D07`) |
| Novas regressões (I5a.1) | **`36 passed in 1.07s`** (`-W error -p no:cacheprovider`) | OK |
| Suíte total combinada | **`921 passed in 8.69s`** (`-W error -p no:cacheprovider`) | OK |

---

## 3. Verificações executadas e não executadas

### 3.1 Verificações independentes executadas pelo auditor

| Verificação | Comando / Método | Resultado observado |
| --- | --- | --- |
| Árvore de trabalho Git | `git status --short --untracked-files=all` | 7 modificados (`M`), 16 não rastreados (`??`), 0 no stage |
| Commit-base | `git rev-parse HEAD` | `aac8c10e7858d75b8a78f9fe4b1c5c054516b57d` |
| Diff estatístico contra `aac8c10` | `git diff --stat aac8c10` | `7 files changed, 145 insertions(+), 16 deletions(-)` |
| Higiene de diff (rastreados) | `git diff --check` e `git diff --check aac8c10` | Código `0`, sem saída |
| Higiene de formatação (16 não rastreados) | Verificação em Python (espaços/tabs finais, CRLF, `\n` final) | `0` problemas nos 16 arquivos |
| Links relativos Markdown | Verificação em Python nos 9 documentos modificados/novos/auditados | `358` links locais verificados, `0` quebrados |
| Consistência de pacotes Python | `neuropilot/bin/python -m pip check` | `No broken requirements found.` (código `0`) |
| Inventário completo de pacotes | `pip list --format=json` + cruzamento `importlib.metadata` | `122` pacotes (`111` `requirements.txt` + `10` `requirements-dashboard.txt` + `pip==26.3`), `0` divergências |
| Suíte completa | `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider` | **`921 passed in 8.69s`** (código `0`) |
| Suíte anterior isolada (885) | `pytest -q -W error -p no:cacheprovider --ignore=tests/test_dashboard_hardening.py` | **`885 passed in 7.89s`** (código `0`) |
| Suíte nova isolada (36) | `pytest -q -W error -p no:cacheprovider tests/test_dashboard_hardening.py` | **`36 passed in 1.07s`** (código `0`) |
| Integridade dos arquivos protegidos | `git diff --exit-code aac8c10 -- <44 arquivos rastreados>` + conferência SHA-256/tamanho dos 11 não rastreados protegidos + `src/controller/` e `src/dataset/` | `0` diferenças nos 55 artefatos verificados; diretórios históricos vazios |

### 3.2 Verificações não executadas e motivos

| Verificação não executada | Motivo |
| --- | --- |
| Operações Git remotas (`git fetch`/`pull`/`push`) | Proibido pela Seção 6. |
| Acesso a `data/sessions/`, `configs/local/`, gravações ou credenciais | Proibido pela Seção 6. |
| Execução de FFmpeg/FFprobe, captura, sensores ou navegadores | Proibido pela Seção 6 e fora do escopo do I5a.1. |
| Reprodução histórica literal do estado RED intermediário | O código já se encontra no estado pós-correção; a decomposição `18 + 14 + 4 = 36` foi auditada analiticamente linha a linha sobre as assinaturas anteriores e atuais (Seção 6). |

---

## 4. Matriz dos quatro achados (`I5A-01` a `I5A-04`)

| ID | Severidade original | Critério de `docs/I5A_AUDIT.md` e autorização | Correção verificada no repositório | Testes de regressão | Classificação final |
| --- | --- | --- | --- | --- | --- |
| **`I5A-01`** | MEDIUM | Reconciliar afirmações contraditórias em `README.md` (`L36`, `L187`), `ROADMAP.md` (`L22`) e `docs/REQUIREMENTS.md` (`L68`), alinhando também `AGENTS.md`, `docs/ARCHITECTURE.md` e `docs/DEVELOPMENT_LOG.md` sem declarar o I5a.1 concluído ou aprovado. | Todas as 4 passagens originais e os 6 documentos vigentes foram reconciliados ([README.md](../README.md#L36), [L164-L187](../README.md#L164-L187); [ROADMAP.md](../ROADMAP.md#L9), [L22-L23](../ROADMAP.md#L22-L23), [L140-L158](../ROADMAP.md#L140-L158); [REQUIREMENTS.md](REQUIREMENTS.md#L7), [L54](REQUIREMENTS.md#L54), [L68-L70](REQUIREMENTS.md#L68-L70); [AGENTS.md](../AGENTS.md#L7); [ARCHITECTURE.md](ARCHITECTURE.md#L157-L169); [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md#L3-L16)), distinguindo com exatidão I4b em `aac8c10`, I5a auditado (`APPROVED WITH MINOR CHANGES`), I5a.1 em execução aguardando auditoria, I5b/I6 não autorizados, dependências opcionais em `neuropilot/`, versão `0.5.0` e Checkpoint A `INCOMPLETE` aceito pelo operador. | Verificação documental direta + `358/358` links válidos (sem testes artificiais, conforme §9 da autorização). | **`RESOLVED`** |
| **`I5A-02`** | MEDIUM | Alinhar o endereço loopback vinculado por `DashboardServer` com a validação de `Host` e `Origin` em `LocalSecurityMiddleware`, normalizando maiúsculas/minúsculas e preservando todas as restrições de segurança local. | `_loopback_authority(host)` ([dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L67-L75)) valida `ipaddress.ip_address(host).is_loopback` (recusando não-loopback com `ValueError`); `LocalSecurityMiddleware` ([L90-L95](../src/neuropilot_local/dashboard_api.py#L90-L95), [L117-L127](../src/neuropilot_local/dashboard_api.py#L117-L127)) inclui apenas `127.0.0.1`, `localhost`, `[::1]` e o endereço loopback efetivamente vinculado na porta efetiva, comparando `Host` e `Origin` com `bytes.lower()` (ASCII); `DashboardServer` passa `host=self.host` a `create_app` ([dashboard_server.py](../src/neuropilot_local/dashboard_server.py#L95)). Endereços `127.0.0.0/8` não vinculados, outras portas, `https`, `null` e origens externas continuam recusados; zero CORS. | **23 casos** em [test_dashboard_hardening.py](../tests/test_dashboard_hardening.py#L48-L132), incluindo servidor real com socket em `127.0.0.2` respondendo `200` à própria `server.url`. | **`RESOLVED`** |
| **`I5A-03`** | LOW | Garantir que falhas de execução do servidor (`server.serve()`) e raízes relativas na CLI `dashboard` sejam sanitizadas, sem expor caminhos do host, credenciais, diagnósticos brutos ou stack traces, preservando códigos de saída. | `_dashboard_error(exc, root)` e `try ... except Exception` em torno de `server.serve()` ([cli.py](../src/neuropilot_local/cli.py#L82-L113)): `NeuroPilotError`/`OSError` usam `exc.strerror` (omitindo `exc.filename`) ou `str(exc)` sanitizado com `private` contendo a raiz digitada e absoluta (excluindo `.` e `/` isolados); exceções inesperadas retornam mensagem fixa sem traceback com código `1`; `KeyboardInterrupt` propaga para `main()` preservando código `130`. | **8 casos** em [test_dashboard_hardening.py](../tests/test_dashboard_hardening.py#L136-L195) (`OSError` com/sem `strerror`, `PermissionError` com `filename`, `ValidationError`, `RuntimeError`, `KeyboardInterrupt` → `130`, raiz relativa `dados/privados` e raiz `.`). | **`RESOLVED`** |
| **`I5A-04`** | LOW | Eliminar envio de corpo na mensagem ASGI `http.response.body` em recusas do middleware a requisições `HEAD`, preservando status, `Content-Length`, cabeçalhos de segurança e semântica `GET`. | `_without_body(send)` ([dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L78-L84)) envolve `send` no início de `LocalSecurityMiddleware.__call__` quando `method == "HEAD"` ([L111-L113](../src/neuropilot_local/dashboard_api.py#L111-L113)), zerando `body` tanto nas recusas do middleware quanto nas respostas da aplicação e removendo a duplicação anterior em `secured_send`. | **5 casos** por invocação ASGI direta (`raw_call`) em [test_dashboard_hardening.py](../tests/test_dashboard_hardening.py#L199-L241) (4 recusas `400`/`403` + 1 `HEAD` aceito `200`). | **`RESOLVED`** |

---

## 5. Avaliação das escolhas adicionais do implementador

Conforme solicitado na Seção 4 da autorização de auditoria, cada escolha técnica complementar reportada em [I5A_REVIEW_FIXES.md](I5A_REVIEW_FIXES.md) foi verificada:

1. **Três correções documentais adicionais ([ROADMAP.md](../ROADMAP.md#L114), [ARCHITECTURE.md](ARCHITECTURE.md#L7) e [L169](ARCHITECTURE.md#L169)):**
   - Em `ROADMAP.md:114`, a frase ao final do bloco histórico do I4a.1 foi ajustada para o passado (*"naquele encerramento, I5 e I6 ainda não estavam autorizados"*); em `docs/ARCHITECTURE.md:7` e `L169`, as menções da proposta original sobre escolha pendente do backend do dashboard foram contextualizadas para apontar a seção do I5a ao final do arquivo, mantendo explícito que o frontend (I5b) permanece não autorizado.
   - **Avaliação:** **integralmente dentro do escopo autorizado**. Ambos os arquivos constam da lista autorizada (§10) e cumprem a instrução explícita da Seção 8 (`I5A-01`: *"Reconcilie também AGENTS.md, docs/ARCHITECTURE.md e docs/DEVELOPMENT_LOG.md quando necessário"*), eliminando contradições residuais sem reescrever fatos históricos.
2. **Mensagem fixa para `Exception` inesperada em `server.serve()` vs sanitização em `NeuroPilotError`/`OSError` ([cli.py](../src/neuropilot_local/cli.py#L82-L90)):**
   - Para falhas operacionais esperadas (`NeuroPilotError` e `OSError`, como porta em uso, permissão negada, host/porta/raiz inválidos), `_dashboard_error` preserva a causa operacional específica (`exc.strerror` ou mensagem de validação sanitizada), permitindo identificação clara da falha sem expor `exc.filename`, caminhos privados ou credenciais.
   - Para exceções internas não previstas (`Exception` fora de `NeuroPilotError`/`OSError`, como `RuntimeError`), retorna mensagem fixa (`"Erro: falha inesperada no servidor do dashboard; detalhes não são exibidos."`) com código `1`.
   - **Avaliação:** **adequada e proporcional**. Atende diretamente ao requisito da autorização (§8 `I5A-03`: *"Garanta que falhas genéricas de execução do servidor não exponham caminhos privados, credenciais, diagnósticos brutos ou stack traces ao usuário"*), pois mensagens de exceções internas arbitrárias de bibliotecas não seguem estrutura previsível que permita garantir ausência de vazamento apenas por regex, enquanto todos os erros operacionais acionáveis pelo usuário continuam identificados.
3. **Limitação dos tracebacks locais do Uvicorn durante o atendimento de requisições HTTP:**
   - Quando uma rota lança exceção inesperada durante uma requisição HTTP, o cliente HTTP recebe exclusivamente o envelope JSON fixo `500 internal_error` sem stack trace nem caminhos ([dashboard_api.py](../src/neuropilot_local/dashboard_api.py#L185-L187)), mas o logger interno do Uvicorn/Starlette registra o traceback no `stderr` do terminal local do operador.
   - **Avaliação:** **limitação aceitável frente aos requisitos existentes**. A autorização original do I5a ([I5_AUTHORIZATION.md](I5_AUTHORIZATION.md#L404-L405)) exigiu ausência de stack traces **nas respostas HTTP** e ausência de caminhos privados **nos diagnósticos públicos** — ambos integralmente atendidos. Essa característica já constava documentada em [I5A_IMPLEMENTATION_REPORT.md](I5A_IMPLEMENTATION_REPORT.md#L162) e não viola `I5A-03` (que tratava de exceções não capturadas escapando de `server.serve()` na CLI).
4. **Preservação dos controles de segurança HTTP em `I5A-02` e `I5A-04`:**
   - A adição de `host` em `create_app` / `LocalSecurityMiddleware` **não** abre `127.0.0.0/8` indiscriminadamente: uma instância vinculada ao padrão `127.0.0.1` continua recusando `Host: 127.0.0.2:8765` com `400` (`test_default_application_does_not_accept_every_loopback_address`), e `_loopback_authority` bloqueia qualquer IP não loopback na construção da aplicação. `bytes.lower()` opera apenas sobre bytes ASCII (`A-Z`), sem riscos de normalização Unicode. `_without_body` cria cópia rasa da mensagem ASGI (`{**message, "body": b""}`) preservando `more_body`, status e todos os 7 cabeçalhos de segurança.

---

## 6. Avaliação dos testes

- **Preservação integral dos testes anteriores:** os 15 arquivos de teste existentes antes do I5a.1 (`727` da baseline `aac8c10` + `158` do I5a = **`885` testes**) permaneceram com **0 bytes alterados** e passaram integralmente (`885 passed in 7.89s`). Nenhuma asserção anterior foi removida ou enfraquecida.
- **Qualidade das 36 novas regressões em [test_dashboard_hardening.py](../tests/test_dashboard_hardening.py):**
  - Importa a barreira `autouse` `forbid_tools_and_sensors` de `test_dashboard_service.py` (somada à barreira global `forbid_external_activity` de `conftest.py`); apenas o teste de integração `test_server_answers_on_the_url_it_announces` reabre sockets com asserção estrita `ipaddress.ip_address(address[0]).is_loopback`.
  - Exercita `I5A-02` tanto em memória (aceitação de `127.0.0.2` e `127.1.2.3` para `Host` e `Origin`, insensibilidade a caixa em `LOCALHOST` e `HTTP://LOCALHOST`, recusa de IPs loopback não vinculados, portas divergentes, `https`, `null` e recusa `ValueError` de hosts não loopback em `create_app`) quanto em **socket TCP real** vinculado a `127.0.0.2` na porta `0`.
  - Exercita `I5A-03` simulando falhas em `serve()` sem bind de rede (`OSError` com e sem `strerror`, `PermissionError` com `filename`, `ValidationError`, `RuntimeError`, `KeyboardInterrupt` com código `130`, redação de raiz relativa `dados/privados` para `<raiz>` e preservação de pontuação com `--root .`).
  - Exercita `I5A-04` invocando o app ASGI diretamente (`raw_call`), sem Uvicorn nem `httpx` (que mascarariam corpos em `HEAD`), comprovando igualdade exata de status e headers com `GET` e `head_body == b""`.
- **Verificação analítica da decomposição RED reportada (`32 failed, 4 passed` = 36):**
  A conferência estática caso a caso sobre [test_dashboard_hardening.py](../tests/test_dashboard_hardening.py) confirma exatamente os números reportados pelo implementador:
  - **18 falhas por interface ainda inexistente (`TypeError`):** `2` (`test_bound_loopback_address_is_accepted_as_host_and_origin`) + `7` (`test_other_hosts_stay_refused_on_a_specific_bind`) + `4` (`test_other_origins_stay_refused_on_a_specific_bind`) + `5` (`test_application_refuses_a_non_loopback_bound_address`), todas chamando `create_app(..., host=...)` antes da adição do parâmetro `host`. Corretamente separadas pelo implementador por não constituírem reprodução comportamental independente.
  - **14 falhas reproduzindo diretamente os defeitos originais:** `2` (`LOCALHOST`/`LocalHost`) + `1` (`HTTP://LOCALHOST` em `Origin`) + `1` (servidor real em `127.0.0.2` recusando a própria `server.url`) + `5` (`test_serve_failure_is_sanitized`) + `1` (`test_relative_root_is_redacted_from_errors`) + `4` (`test_refused_head_has_the_get_status_and_headers_but_no_body`).
  - **4 guardas de não regressão aprovadas desde o início:** `1` (`127.0.0.2` recusado no bind padrão `127.0.0.1`) + `1` (`KeyboardInterrupt` em `serve()` mantendo saída `130`) + `1` (`--root .` não corrompendo pontos da mensagem) + `1` (`HEAD` `200` aceito continuando sem corpo após unificar a lógica em `_without_body`).

---

## 7. Preservação dos arquivos e dependências

Confirmado mecanicamente pelo auditor:

- **44 arquivos rastreados protegidos:** `git diff --exit-code aac8c10` retornou código `0` (saída vazia) para todos os 13 módulos Python anteriores (`storage.py`, `manifest.py`, `quality.py`, `resources.py`, `report.py`, `recorder.py`, `session.py`, `paths.py`, `json_io.py`, `config.py`, `errors.py`, `__init__.py`, `__main__.py`), `requirements.txt`, `.gitignore`, `pytest.ini`, `configs/i1.example.json`, `scripts/i4a_synthetic_validation.py`, os 13 arquivos de testes pré-I5a e os 13 documentos históricos `docs/I1_*` a `docs/I4B_*`.
- **11 arquivos não rastreados protegidos do I5/I5a:** tamanhos em bytes e hashes SHA-256 idênticos aos observados na auditoria do I5a para [dashboard_service.py](../src/neuropilot_local/dashboard_service.py) (`36.489` B), [dashboard_schemas.py](../src/neuropilot_local/dashboard_schemas.py) (`5.890` B), [requirements-dashboard.txt](../requirements-dashboard.txt) (`735` B), [test_dashboard_service.py](../tests/test_dashboard_service.py) (`29.683` B), [test_dashboard_api.py](../tests/test_dashboard_api.py) (`14.694` B), [test_dashboard_cli.py](../tests/test_dashboard_cli.py) (`11.493` B), [I5_PLAN_draft.md](I5_PLAN_draft.md) (`406` linhas, SHA-256 `5feda02b…55f6`), [I5_PLAN.md](I5_PLAN.md) (`348` linhas, SHA-256 `b0cc6807…9c03`), [I5_AUTHORIZATION.md](I5_AUTHORIZATION.md) (`17.956` B), [I5A_IMPLEMENTATION_REPORT.md](I5A_IMPLEMENTATION_REPORT.md) (`25.449` B) e [I5A_AUDIT.md](I5A_AUDIT.md) (`395` linhas, `63.420` B).
- **Diretórios históricos reservados:** `src/controller/` e `src/dataset/` permanecem vazios (`[]`).
- **Dependências:** inventário de `122` pacotes inalterado (`111` de `requirements.txt` + `10` de `requirements-dashboard.txt` + `pip==26.3`, `0` divergências).
- **Escopo estrito de alterações do I5a.1:** apenas os 3 novos arquivos e os 9 arquivos existentes autorizados na Seção 10 de [I5A_HARDENING_AUTHORIZATION.md](I5A_HARDENING_AUTHORIZATION.md#L336-L355) foram criados ou tocados.

---

## 8. Aceitação humana do Checkpoint A

- **Classificação mantida:** **`INCOMPLETE — Historical evidence unavailable`** (com **aceitação humana formal** registrada na decisão `D01` de [I5A_HARDENING_AUTHORIZATION.md](I5A_HARDENING_AUTHORIZATION.md#L134-L158)).
- **Verificação de conformidade documental e operacional:** o implementador **não** reclassificou o Checkpoint A como `PASSED`, **não** inventou logs históricos de dry-run ou inventário pré-instalação e **não** desinstalou ou reinstalou pacotes. Todos os documentos atualizados ([AGENTS.md](../AGENTS.md#L7), [README.md](../README.md#L164), [ROADMAP.md](../ROADMAP.md#L145), [REQUIREMENTS.md](REQUIREMENTS.md#L70), [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md#L7) e [I5A_REVIEW_FIXES.md](I5A_REVIEW_FIXES.md#L43-L48)) preservam fielmente a classificação `INCOMPLETE — Historical evidence unavailable` acompanhada do registro da aceitação humana formal.

---

## 9. Limitações remanescentes

Permanecem registradas e aceitas (conforme `D06`, sem constituir defeitos nem pendências bloqueadoras para o encerramento do I5a/I5a.1):

1. **Dívidas técnicas preservadas por `D06`:** `uvicorn==0.56.0` fixado com sobrescrita de `capture_signals`; testes de API em memória via `httpx.ASGITransport` complementados por testes reais de socket/subprocesso loopback; presença inativa da dependência transitiva obrigatória `opentelemetry-api==1.46.1` (`NativeTelemetry.enabled() == False`, sem SDK nem exportadores); acoplamento intra-pacote aos helpers internos de `report.py` e `SessionStorage._session_dir`; consultas sem cache em memória; ausência de rota de Markdown bruto; limitação herdada `I4B-06`; compatibilidade de MKV/H.264 em navegadores não garantida e ainda não verificada.
2. **Limitações operacionais locais documentadas no I5a.1:** tracebacks de exceções não tratadas durante requisições HTTP continuam emitidos apenas no `stderr` local pelo logger do Uvicorn (nunca na resposta HTTP); raízes relativas de um único componente sem separador (`/`) não sofrem substituição literal para evitar corromper palavras comuns; mensagens de `Exception` inesperada em `serve()` omitem detalhes internos no terminal; bind real em IPv6 `::1` não foi exercitado na suíte.
3. **Observação preventiva já registrada para o futuro I5b (fora do escopo do I5a/I5a.1):** ajustar `Content-Security-Policy` por tipo de rota quando a SPA do I5b for introduzida (`default-src 'none'` nas rotas JSON `/api/v1/*` e `default-src 'self'` nas rotas HTML/mídia da SPA).

---

## 10. Novos achados

- **CRITICAL:** `0`
- **HIGH:** `0`
- **MEDIUM:** `0`
- **LOW:** `0`

Nenhuma regressão funcional, de segurança, de privacidade ou documental foi introduzida no I5a.1. *(Nota editorial meramente informativa, não classificada como achado: em [REQUIREMENTS.md](REQUIREMENTS.md#L7) falta uma vírgula entre `([autorização](I5_AUTHORIZATION.md))` e `implementado`, sem qualquer ambiguidade semântica ou impacto técnico.)*

---

## 11. Estado final do Git

Estado verificado por `git status --short --untracked-files=all` ao final da auditoria (zero arquivos em stage, zero commits realizados, antes da persistência autorizada deste relatório em `docs/I5A_FINAL_AUDIT.md`):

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

`HEAD` permanece em `aac8c10e7858d75b8a78f9fe4b1c5c054516b57d`; `__version__` permanece `"0.5.0"`; `experimental_evaluation` permanece `"not_evaluated"`.

---

## 12. Parecer final

**Parecer final:** **`APPROVED`**

Com **4/4 achados originais `RESOLVED`** (`I5A-01`, `I5A-02`, `I5A-03` e `I5A-04`), a limitação histórica do **Checkpoint A** formalmente aceita pelo operador humano mantendo sua classificação `INCOMPLETE — Historical evidence unavailable` (`D01`), **921 testes sintéticos aprovados** reproduzidos independentemente com `-W error` (`885` anteriores intactos + `36` novas regressões), preservação integral dos arquivos protegidos e das dependências e **zero novos achados**, recomendo o **encerramento técnico e formal do I5a / I5a.1** sem nova rodada de hardening.

---

*Relatório de auditoria independente final persistido integralmente em `docs/I5A_FINAL_AUDIT.md` mediante autorização humana.*
