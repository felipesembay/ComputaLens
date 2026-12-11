# Registro de desenvolvimento

<a id="encerramento-i5a"></a>

## 2026-12-11 — Consolidação documental e encerramento técnico de I5a/I5a.1

### Autorização e fontes oficiais

**Aprovado pelo operador humano, Felipe Sembay:** consolidação exclusivamente documental nos seis documentos vigentes e retomada após a interrupção preventiva do Codex. A exigência anterior de reprodução local de pytest pelo Codex foi substituída, somente nesta consolidação, pelas evidências aceitas do operador e da auditoria independente. **Não executar pytest nesta retomada**, não modificar código, testes, dependências, configurações, contratos técnicos ou documentos históricos.

Referências preservadas integralmente: [plano consolidado](I5_PLAN.md), [autorização original](I5_AUTHORIZATION.md), [implementação](I5A_IMPLEMENTATION_REPORT.md), [auditoria inicial](I5A_AUDIT.md), [autorização do hardening](I5A_HARDENING_AUTHORIZATION.md), [correções](I5A_REVIEW_FIXES.md) e [auditoria independente final](I5A_FINAL_AUDIT.md). O rascunho [I5_PLAN_draft.md](I5_PLAN_draft.md) e todas as entradas históricas abaixo permanecem integrais.

### Parecer independente e decisão de encerramento

**Evidência registrada pelo auditor independente (Gemini Carbon, identificado pelo operador), não reproduzida nesta retomada pelo Codex:** parecer final **`APPROVED`**, **quatro achados integralmente resolvidos** e **zero novos achados** (0 CRITICAL, 0 HIGH, 0 MEDIUM e 0 LOW).

| Achado | Classificação final |
| --- | --- |
| I5A-01 — reconciliação documental | RESOLVED |
| I5A-02 — endereço loopback e validação HTTP | RESOLVED |
| I5A-03 — sanitização de erros da CLI | RESOLVED |
| I5A-04 — respostas HEAD sem corpo ASGI | RESOLVED |

O auditor reproduziu independentemente **`921 passed in 8.69s`** com `-W error -p no:cacheprovider`, além dos **885 anteriores** e **36 novos** isolados, confirmando preservação das dependências e arquivos protegidos. Contagem consolidada: **727 anteriores ao I5a + 158 I5a + 36 I5a.1 = 921 testes aprovados**.

**Decisão humana:** I5a/I5a.1 **tecnicamente concluído e aprovado**, sem nova rodada de hardening. **Versão permanece 0.5.0; versionamento do incremento pendente de aprovação humana. I5b e I6 permanecem não autorizados. `experimental_evaluation = not_evaluated`.** Nenhuma avaliação experimental foi concluída.

### Interrupção preventiva anterior do Codex (observado pelo agente)

Na tentativa anterior, a baseline Git, os documentos e o `pip check` conferiram, mas a suíte deixou de avançar após **57 testes aprovados**, em `tests/test_dashboard_api.py::test_health`. O Codex interrompeu preventivamente a execução. Uma execução diagnóstica repetiu a espera no mesmo teste e também foi encerrada. A classificação dessa tentativa permanece **`INCOMPLETE`**: não é evidência de 921 testes reproduzidos pelo Codex.

**Ausência de alterações na tentativa interrompida:** nenhum documento, código, teste, dependência ou outro arquivo público versionável foi alterado; **68/68 hashes SHA-256** permaneceram iguais e o inventário de **122 pacotes** não mudou. O HEAD e o stage foram preservados. Na abertura desta retomada, os mesmos 68 hashes foram reconferidos e continuavam idênticos.

**Causa raiz não confirmada.** O bloqueio não foi reproduzido no terminal nativo, conforme relato do operador abaixo. O diagnóstico da espera não permite atribuir conclusivamente a causa ao sandbox, asyncio ou AnyIO, nem concluir defeito no produto.

### Validações fornecidas pelo operador humano e aceitação formal

**Evidências fornecidas por Felipe Sembay**, executadas no terminal nativo, fora do ambiente de execução do Codex, não reproduzidas pelo agente nesta retomada:

| Escopo | Resultado fornecido | Código de saída |
| --- | --- | --- |
| `tests/test_dashboard_api.py::test_health` | **1 passed in 0.56s** | 0 |
| `tests/test_dashboard_api.py` | **72 passed in 1.30s** | 0 |
| Suíte completa | **921 passed in 9.10s** | 0 |

O operador informou que todas as execuções usaram `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, `-W error`, `-p no:cacheprovider` e limites explícitos de timeout. **Felipe aceitou formalmente esses resultados, em conjunto com a reprodução independente de 921 testes pelo Gemini Carbon, como evidência suficiente para esta tarefa documental**, autorizando sua retomada. Não se reclassifica a execução incompleta do Codex e não se recupera evidência histórica ausente. **Nenhum pytest foi executado nesta retomada.**

### Checkpoint A e limitações remanescentes

O Checkpoint A permanece **`INCOMPLETE — Historical evidence unavailable`**, com **aceitação humana formal** em D01 da autorização de hardening. Essa aceitação não cria logs de dry-run ou inventários pré-instalação e não o transforma em `PASSED`.

Limitações aceitas da seção 9 da auditoria final, preservadas sem implementação adicional:

- Uvicorn 0.56.0 fixado e sobrescrita de `capture_signals`; uso de `httpx.ASGITransport` complementado por testes reais loopback; `opentelemetry-api` obrigatória e inativa, sem SDK/exportadores; acoplamentos internos a `report.py` e `SessionStorage._session_dir`; consultas sem cache; ausência de Markdown bruto; resíduo herdado `I4B-06`; compatibilidade MKV/H.264 em navegadores não garantida e não verificada.
- Tracebacks de exceções não tratadas durante requisições HTTP podem aparecer apenas no `stderr` local do Uvicorn, nunca nas respostas HTTP; raízes relativas de um componente sem separador não sofrem substituição literal; mensagens de exceções inesperadas em `serve()` omitem detalhes internos; bind IPv6 `::1` real não foi exercitado na suíte.
- Diferenciar futuramente a CSP por tipo de rota é observação preventiva para o I5b, não autorizado, e não uma nova tarefa desta consolidação.

As demais limitações históricas e pendências experimentais, incluindo CA-04 integral, cenários adicionais de CA-07 e experimento de 600 s, continuam preservadas. Nenhuma nova avaliação, captura, análise de gravação, instalação, acesso privado ou avanço a I5b/I6 ocorreu.

### Escopo e estado da retomada (observado pelo agente)

Baseline inicial confirmada: branch `main`, HEAD `aac8c10e7858d75b8a78f9fe4b1c5c054516b57d`, versão `0.5.0`, **sete arquivos rastreados modificados**, **dezessete não rastreados** e **stage vazio**. A auditoria final já estava disponível com **203 linhas, 26.125 bytes e 66 links relativos válidos**.

Somente `AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md` e este registro receberam edições nesta retomada. As alterações da implementação já presentes na árvore foram preservadas. Não houve stage, commit, fetch, pull ou push. As verificações próprias de Git, hashes, dependências, formatação e links são registradas abaixo, separadamente das evidências de testes fornecidas.

### Verificações finais da retomada (observado diretamente pelo Codex)

| Verificação | Resultado observado |
| --- | --- |
| `git status --short --untracked-files=all` | Sete rastreados modificados e dezessete não rastreados, mesmas entradas da baseline inicial; as edições desta retomada abrangem exclusivamente os seis documentos autorizados |
| `git rev-parse HEAD` | `aac8c10e7858d75b8a78f9fe4b1c5c054516b57d`, inalterado; branch `main` |
| `git diff --check` | Código 0, sem apontamentos |
| `git diff --check aac8c10` | Código 0, sem apontamentos |
| `neuropilot/bin/python -m pip check` | `No broken requirements found.`, código 0 |
| Inventário de dependências antes/depois (`pip list --format=json`) | 122 pacotes, versões idênticas, sem instalação, atualização ou remoção |
| SHA-256 de 68 arquivos públicos versionáveis, antes/depois | Somente os seis documentos autorizados diferem; 62 arquivos fora do escopo preservados, incluindo código, testes, requisitos, configurações públicas, planos, autorizações e auditorias |
| Auditoria final integral | Hash inalterado; 203 linhas, 26.125 bytes e 66 links relativos válidos |
| Links relativos da documentação | 891 destinos existentes, zero quebrados; nova âncora explícita `encerramento-i5a` validada |
| Formatação dos seis documentos e dezessete não rastreados | Sem espaços/tabs finais, CRLF ou ausência de quebra de linha final |
| Histórico do registro | Conteúdo anterior preservado integralmente abaixo, sem reescrita |
| Stage e versão | Stage vazio; `__version__ = "0.5.0"` preservada |
| pytest nesta retomada | **Não executado**, conforme decisão humana; resultados aceitos do operador e do auditor registrados separadamente acima |

**Ressalva operacional sem impacto no resultado:** pip avisou que seu diretório de cache não era gravável e desativou o cache; `pip check` passou. Não foram alteradas permissões nem configurações do sistema. Não houve divergência material na baseline ou nos arquivos preservados. A limitação de reprodução da tentativa anterior do Codex continua `INCOMPLETE`, com causa raiz não confirmada; não foi convertida em resultado aprovado do agente.

**Entrega:** consolidação documental e encerramento técnico concluídos. **Versionamento aguarda o operador humano.** Nenhum stage, commit, fetch, pull ou push; nenhum novo incremento iniciado. I5b/I6 continuam não autorizados e nenhuma avaliação experimental foi concluída.

## 2026-12-10 — I5a.1: correções da auditoria do backend do dashboard (em execução, aguardando auditoria independente)

**Fornecido pelo usuário:** auditoria independente do I5a, persistida em [I5A_AUDIT.md](I5A_AUDIT.md), `APPROVED WITH MINOR CHANGES` (0 CRITICAL, 0 HIGH, 2 MEDIUM, 2 LOW); autorização do I5a.1, persistida em [I5A_HARDENING_AUTHORIZATION.md](I5A_HARDENING_AUTHORIZATION.md) (D01–D08).

**Checkpoint A:** permanece `INCOMPLETE — Historical evidence unavailable`. O operador aceitou formalmente a limitação histórica (D01); isso não recupera a evidência ausente.

**Observado pelo agente antes das alterações:** `HEAD` `aac8c10`, Python 3.12.3, `pip check` sem dependências quebradas, 122 pacotes, `885 passed`.

**RED → GREEN → REFACTOR:** `tests/test_dashboard_hardening.py` deu `32 failed, 4 passed` antes das correções (14 falhas reproduzindo os defeitos; 18 por ainda não existir o parâmetro `host` em `create_app`; os 4 aprovados são guardas de não regressão). Depois: `36 passed` e `921 passed` na suíte completa, repetida após a limpeza.

**Correções:** `I5A-01` reconciliação documental; `I5A-02` `Host`/`Origin` coerentes com o endereço loopback vinculado; `I5A-03` erros do servidor sanitizados na CLI; `I5A-04` sem corpo ASGI em respostas a `HEAD`. Detalhes, verificações finais e limitações em [I5A_REVIEW_FIXES.md](I5A_REVIEW_FIXES.md).

**O que não foi feito:** nenhuma instalação, dado privado, gravação, FFmpeg/FFprobe, sensor, rede externa, frontend, stage ou commit; I5b e I6 não iniciados; versão mantida em 0.5.0; `experimental_evaluation` permanece `not_evaluated`.

## 2026-12-10 — I5a: backend do dashboard local (implementado, aguardando auditoria)

**Aprovado pelo usuário:** autorização formal do I5a ([I5_AUTHORIZATION.md](I5_AUTHORIZATION.md)), decisões Q1–Q8 e ajustes A01–A06 do [plano consolidado](I5_PLAN.md). I5b, I6, versão 0.6.0, commits, fetch, pull e push não autorizados.

**Reconciliação documental:** I4b/I4b.1 foi versionado e enviado em `aac8c10` (baseline do I5, versão 0.5.0, 727 testes). As menções a "versionamento aguarda aprovação humana" na entrada de encerramento do I4b abaixo descrevem o estado anterior a esse commit.

**Observado pelo agente:** `HEAD` `aac8c10`, Python 3.12.3, `pip check` sem dependências quebradas, `727 passed` antes do código do I5a; dependências do dashboard (fastapi 0.167.0, pydantic 2.14.4, uvicorn 0.56.0 e 7 transitivas, incluindo `opentelemetry-api` exigida pelo FastAPI) já instaladas por sessão anterior do agente e fixadas em `requirements-dashboard.txt`; `requirements.txt` idêntico ao de `aac8c10`. **Desvio:** o Checkpoint A pré-instalação não tem registro persistido; restam apenas evidências indiretas (mtimes de `site-packages`, versões de `requirements.txt` intactas) — ver [relatório](I5A_IMPLEMENTATION_REPORT.md#5-checkpoints-a-b-e-c).

**Implementado (escopo sintético):** `dashboard_service.py` (consulta somente leitura, projeção allowlisted de `report.json` consistente, fallback administrativo, disponibilidade por `lstat`, limites A06), `dashboard_schemas.py` (Pydantic v2, `extra="forbid"`), `dashboard_api.py` (GET/HEAD `/api/v1`, validação de `Host`/origem, cabeçalhos de segurança, envelope de erro sanitizado), `dashboard_server.py` (bind loopback, porta 0 para testes, encerramento ordenado por SIGINT/SIGTERM) e comando `dashboard` com importação localizada. Sem `resources/series`, Markdown bruto, diretório estático, frontend ou novas análises.

**Testes:** RED (`85 failed, 3 passed, 70 errors` com esqueletos) → GREEN → REFACTOR; **885 aprovados** com `-W error` (727 anteriores intactos + 158 novos), três execuções consecutivas estáveis. Integração somente em loopback com raiz sintética em `tmp_path`.

**Limitações:** `I4B-06` herdada; acoplamento a nomes privados de `report.py` e à API interna do Uvicorn; sem transação conjunta do par; custo de leitura por consulta sem cache; sem lock do gravador; compatibilidade de MKV/H.264 não verificada. **Estado:** implementação concluída, **não auditada**; aguarda auditoria independente (`docs/I5A_AUDIT.md`). Nenhuma gravação real, dado privado, sensor, FFmpeg/FFprobe, rede externa ou commit nesta sessão.

<a id="encerramento-i4b"></a>

## 2026-12-10 — Encerramento documental de I4b/I4b.1 (0.5.0)

### Autorização e parecer final

**Aprovado pelo usuário:** exclusivamente a consolidação documental de I4b/I4b.1 nos seis documentos vigentes e as verificações finais, sem código, testes, dependências, alteração de versão, commit ou avanço a I5/I6. **I4b/I4b.1 está tecnicamente concluído e aprovado**, versão **0.5.0**; **versionamento aguarda aprovação humana**.

**Evidência da auditoria independente:** relatório integral já disponível em [I4B_FINAL_AUDIT.md](I4B_FINAL_AUDIT.md), parecer **`APPROVED`**, sem necessidade de nova rodada de hardening:

| Achado | Classificação final |
| --- | --- |
| I4B-01 | RESOLVED |
| I4B-02 | RESOLVED |
| I4B-03 | RESOLVED |
| I4B-04 | RESOLVED |
| I4B-05 | RESOLVED |
| I4B-06 | RESOLVED WITH ACCEPTED LIMITATION |
| I4B-07 | RESOLVED |

São **6 achados `RESOLVED`**, **1 `RESOLVED WITH ACCEPTED LIMITATION`**, **5 lacunas de testes tratadas** (interrupção em `completed`, argumentos inválidos, privacidade adicional, alvos especiais/limites e proveniência de recursos) e **nenhum novo bloqueador**: 0 CRITICAL, 0 HIGH, 0 MEDIUM e 0 LOW bloqueadores.

### Proveniência das verificações

- **Bloqueio na auditoria independente:** o launcher falhou antes do spawn, referenciando um executável antigo removido (`agy.*.old`); pytest/Git não foram reproduzidos pelo auditor. A causa é descrita como provável no relatório, sem confirmação adicional nesta consolidação.
- **Fornecido pelo operador humano:** reprodução da suíte completa com **`727 passed in 4.48s`**, `git diff --check` limpo e `HEAD` em `49110fa`; não são execuções do auditor nem desta consolidação.
- **Contagem consolidada:** **554** testes anteriores ao I4b + **128** I4b + **45** I4b.1 = **727 testes sintéticos aprovados**.
- **Observado pelo agente nesta consolidação:** leitura integral dos 12 documentos obrigatórios, auditoria final disponível e `HEAD` inicial `49110fac82279043c294b74bd729c46617c1c5a7`. As alterações de implementação já presentes, inclusive arquivos não rastreados, foram preservadas. Resultados próprios das verificações finais são registrados abaixo, separadamente da execução do operador.

### Limitações aceitas, dívidas opcionais e validação pendente

Conforme as seções 4 e 9 da auditoria final, ficam **aceitas como dívidas técnicas opcionais**, sem necessidade de implementação para encerrar I4b/I4b.1:

1. Resíduo de `I4B-06`: `SessionStorage.read` sem limite próprio, janela TOCTOU entre a leitura limitada e as leituras validadas, e uso de `SessionStorage._session_dir`. Eventual suporte a limites e resolução pública em `storage.py`/`json_io.py` exige incremento futuro autorizado; esses módulos permanecem protegidos.
2. Recusa estrutural de múltiplas amostras `trigger="final"` (hoje somente a última é exibida).
3. Subcomando CLI para `verify_report_pair` (hoje API).
4. Reaproveitamento do Markdown já renderizado para evitar chamada redundante em `verify_report_pair`.
5. `fsync` do diretório pai após `os.replace`.
6. Avaliação experimental CA-* e relatórios sobre sessões reais, somente mediante autorização futura.

Permanecem as limitações operacionais: validação exclusivamente sintética, nenhuma sessão real consolidada pelo agente, sem transação conjunta do par, sanitização heurística mitigada por allowlist e limites de arquivo que não equivalem a limites de RAM. **`experimental_evaluation = not_evaluated`**. O CA-04 integral, cenários adicionais de CA-07 e o experimento de 600 s continuam pendentes. **I5 e I6 permanecem não autorizados.**

### Preservação do histórico e escopo

Os registros de planejamento, autorização, implementação, auditoria original, hardening e auditoria final permanecem integrais e inalterados, incluindo [rascunho](I4B_PLAN_draft.md), [autorização](I4B_AUTHORIZATION.md), [plano consolidado](I4B_PLAN.md), [implementação](I4B_IMPLEMENTATION_REPORT.md), [auditoria](I4B_AUDIT.md), [correções](I4B_REVIEW_FIXES.md) e [auditoria final](I4B_FINAL_AUDIT.md). As entradas anteriores abaixo são históricas; menções à auditoria ainda pendente descrevem o estado na respectiva etapa.

Arquivos atualizados nesta consolidação: `AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md` e este registro. Nenhum acesso a gravações/dados privados, captura, sensor, dependência instalada, alteração de sistema, commit, fetch, pull ou push; I5/I6 não iniciados.

### Verificações finais desta consolidação (observado pelo agente)

| Comando ou conferência | Resultado nesta execução |
| --- | --- |
| `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider` | **`727 passed in 4.57s`**, código 0; validação sintética, distinta dos `4.48s` fornecidos pelo operador |
| `git diff --check` | Código 0, sem apontamentos |
| `git diff --check 49110fa` | Código 0, sem apontamentos |
| `git status --short` | 8 modificados e 10 não rastreados; a implementação já estava presente; apenas os seis documentos autorizados foram alterados nesta consolidação |
| `git rev-parse --short HEAD` | `49110fa`; HEAD completo inalterado: `49110fac82279043c294b74bd729c46617c1c5a7` |
| Links relativos da documentação | **507 destinos em 19 documentos**, todos existentes; âncora explícita `encerramento-i4b` validada nos novos links |
| SHA-256 antes/depois de 51 arquivos públicos | Apenas os seis documentos autorizados divergem; 45 arquivos preservados, incluindo código, testes, dependências e documentos históricos I4b |
| Histórico deste registro | Conteúdo anterior integralmente preservado abaixo, sem reescrita |
| Espaços finais nos seis documentos e em todos os arquivos não rastreados | **Uma ocorrência preexistente em `docs/I4B_PLAN_draft.md:1`**; demais arquivos sem apontamentos |

**Ressalva documental observada:** a conferência direta de espaços finais sinalizou o espaço ao fim da primeira linha do rascunho histórico não rastreado e retornou código 1. Esse arquivo permanece byte a byte igual ao instantâneo inicial: sua correção está fora dos seis arquivos autorizados e contrariaria a preservação integral exigida. Os dois `git diff --check` não incluem arquivos não rastreados. A checagem de links foi concluída separadamente e passou. Esta ressalva de formatação não altera o parecer técnico da auditoria, nem foi ocultada como verificação integralmente limpa.

**Estado de entrega:** consolidação documental concluída; aguardando aprovação humana para versionamento. Nenhum arquivo foi preparado no índice e nenhum commit foi criado.

## 2026-12-10 — I4b.1: correções da auditoria do Report Builder (aguardando auditoria independente final)

- **Fornecido pelo usuário:**
  - auditoria independente do I4b, persistida integralmente em [I4B_AUDIT.md](I4B_AUDIT.md), com parecer `APPROVED WITH MINOR CHANGES` (0 CRITICAL, 0 HIGH, 2 MEDIUM, 5 LOW);
  - autorização do hardening I4b.1: I4B-01 e I4B-02 obrigatórios; I4B-03 a I4B-05; I4B-06 e I4B-07 dentro dos contratos existentes.
- **Observado pelo agente antes das alterações:** `HEAD` `49110fa`, suíte `682 passed`, instantâneo SHA-256 de 43 arquivos e coleta dos 682 IDs de teste.
- **RED:**
  - `tests/test_report_hardening.py` deu `26 failed, 19 passed`, registrado depois de corrigir uma fixture que o manifesto recusava;
  - `grep` das quatro frases contraditórias de I4B-02 encontrou todas.
- **GREEN:**
  - correções em `report.py` e na documentação;
  - `727 passed` (682 + 45), nenhum ID anterior perdido.
- **REFACTOR:**
  - limpeza de retorno e de tipos;
  - fuzz fora da suíte com 5.000 corpos mutados, sem exceção em `_valid_document`;
  - suíte três vezes `727 passed`;
  - os 682 anteriores isolados também passaram.
- **Detalhes:** matriz, evidências, limitações (resíduo do I4B-06 em `SessionStorage.read`, protegido) e desvios em [I4B_REVIEW_FIXES.md](I4B_REVIEW_FIXES.md).
- **O que não foi feito:**
  - nenhum dado real, FFmpeg/FFprobe, captura, GPU ou sensor;
  - nenhuma instalação, commit, fetch, pull ou push;
  - I5 e I6 não iniciados;
  - versão mantida em 0.5.0.

## 2026-12-10 — I4b: Report Builder (implementado; aguardando auditoria independente)

### Autorização, baseline e correção de estado documental

- **Fornecido pelo usuário:** autorização formal do I4b, persistida integralmente em [I4B_AUTHORIZATION.md](I4B_AUTHORIZATION.md) (D1–D8 respondidas; ajustes obrigatórios A01–A06). Plano original preservado em [I4B_PLAN_draft.md](I4B_PLAN_draft.md); plano aprovado consolidado em [I4B_PLAN.md](I4B_PLAN.md); a autorização prevalece sobre o rascunho.
- **Observado pelo agente:** `HEAD` = `49110fac82279043c294b74bd729c46617c1c5a7` em `main`, igual à referência local `origin/main` (sem fetch); árvore limpa exceto `docs/I4B_PLAN_draft.md`; versão 0.4.0; suíte de baseline `554 passed`.
- **Correção documental:** o I4a/I4a.1 **já está versionado e enviado em `49110fa`**; as menções anteriores a "versionamento/commit aguarda aprovação humana" referiam-se ao estado antes desse commit. `49110fa` é a baseline do I4b. A versão do README (0.3.0, desatualizada) passou a 0.5.0.

### Entrega

- `src/neuropilot_local/report.py` (novo): consolidação offline e somente leitura de `manifest.json`, `quality.json` e `resources.jsonl` em `report.json` (canônico) e `report.md` (derivado); `ReportOptions`, `ReportInterrupted`, `sanitize_text`, `render_markdown`, `verify_report_pair`, `report_session`.
- `src/neuropilot_local/cli.py`: comando `report --root <raiz> <session_id> [--replace]`, saída compacta, aviso em stderr, erros sanitizados e mensagens de interrupção por fase (código 130). Demais comandos inalterados.
- `src/neuropilot_local/__init__.py`: versão 0.5.0.
- `tests/test_report.py` (novo): 128 casos sintéticos em `tmp_path`, com barreiras autouse contra subprocessos, `shutil.which`, `shutil.disk_usage`, psutil e `mss`.
- Módulos protegidos (`quality.py`, `manifest.py`, `resources.py`, `recorder.py`, `session.py`, `storage.py`, `paths.py`, `json_io.py`, `config.py`, `errors.py`) e os 554 testes anteriores inalterados (SHA-256 comparado com o instantâneo prévio).

### RED → GREEN → REFACTOR (observado pelo agente)

- **RED 1:** `tests/test_report.py` escrito antes da implementação → erro de coleta `ImportError: cannot import name 'report' from 'neuropilot_local'`; com `--ignore=tests/test_report.py` → `554 passed`.
- **RED 2:** esqueleto com nomes públicos levantando `NotImplementedError` → **127 failed, 555 passed** (554 anteriores + `test_cli_syntax_error_is_exit_2`, que passava pelo motivo errado: o subcomando ainda não existia e o argparse já devolvia 2).
- **GREEN:** implementação de `report.py`, CLI e versão → 1 falha (`md_marker`: o marcador com digest adulterado não casava com o regex de 64 dígitos e era classificado `invalid_markdown`, não `mismatch`); regex relaxado para `[0-9a-f]+` → **682 passed** (554 anteriores + 128 novos); `--ignore=tests/test_report.py` → `554 passed`.
- **REFACTOR:** estado do parser de `resources.jsonl` passou de atributo de classe compartilhado (`_ResourcesParser.last`) para atributo de instância; `_no_previous()` eliminou duplicação; a nota de falha de limpeza passou a usar tipo + `strerror` (sem `repr` do `OSError`) e o teste correspondente foi reforçado para recusar caminho do host nas notas (passa antes e depois: o `repr` não continha o nome do arquivo, portanto não é evidência RED). Suíte completa três vezes → `682 passed` em cada; `tests/test_report.py` → `128 passed`; `git diff --check` e `git diff --check 49110fa` → código 0.

### Limitações

- Validação exclusivamente sintética: nenhuma sessão real, gravação privada, `data/sessions/`, `configs/local/`, FFmpeg/FFprobe, captura, GPU ou sensor foi usado.
- Não há transação atômica conjunta do par; dessincronização de `report.md` é possível após falha ou interrupção entre as substituições e é sinalizada, não reparada.
- Limites de arquivo não são limites de memória; o JSON de `quality.json` (até 64 MiB) é carregado inteiro após a leitura limitada.
- Critérios CA-* não são julgados; `experimental_evaluation` permanece `not_evaluated`.
- Sem linter/mypy no ambiente; verificação de imports não usados feita por script AST local.

## 2026-12-10 — Encerramento técnico/formal de I4a e I4a.1

### Parecer da reauditoria final independente e escopo autorizado

A reauditoria independente final do **I4a / I4a.1** (relatório completo persistido em [I4A_FINAL_AUDIT.md](I4A_FINAL_AUDIT.md)) emitiu parecer **`APPROVED`**, confirmando:

- **0 CRITICAL, 0 HIGH, 0 MEDIUM, 0 LOW bloqueadores**;
- **8/8 achados originais** ([I4A_AUDIT.md](I4A_AUDIT.md)) integralmente resolvidos ([I4A_REVIEW_FIXES.md](I4A_REVIEW_FIXES.md));
- **554 testes sintéticos aprovados** com `-W error`, zero falhas, zero ignorados: **372** anteriores ao I4a preservados + **182** específicos de qualidade (**67** I4a + **85** I4a.1 Claude Code + **30** I4a.1 rodada residual);
- **Baseline `ee4ad5f` preservada** (gravador, monitoramento, manifestos, testes anteriores ao I4a e arquivos protegidos intactos; `git diff --check` e `git diff --check ee4ad5f` com saída `0`).

**I4a e I4a.1 estão concluídos e encerrados tecnicamente.** Esta consolidação final abrange exclusivamente documentação (`docs/I4A_FINAL_AUDIT.md`, `AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md` e este registro) e verificações finais da suíte/Git. Nenhuma alteração de código ou testes, acesso a `data/sessions/`, `configs/local/`, credenciais ou gravações privadas, instalação, commit, push ou início de I4b/I5/I6 foi realizado; o versionamento aguarda aprovação humana. (Atualização: o I4a/I4a.1 foi posteriormente versionado e enviado em `49110fa`.)

### Regra institucional acrescentada em `AGENTS.md`

Ficou registrada em [AGENTS.md](../AGENTS.md) a obrigatoriedade de **persistir integralmente os relatórios de auditoria independente no repositório** (ex.: `docs/<FASE>_AUDIT.md` e `docs/<FASE>_FINAL_AUDIT.md`) **antes** de encaminhar correções a outro agente implementador, evitando reconstrução de achados a partir apenas de títulos.

### Validação sintética complementar pós-rodada residual (evidência fornecida pelo operador humano, não reproduzida pelo agente)

Comando executado pelo operador na raiz do repositório: `PYTHONPATH=src neuropilot/bin/python scripts/i4a_synthetic_validation.py`.

Resultado relatado: **`35/35` verificações efetivas aprovadas** e **`1` registro informativo não contabilizado (`INFO`)**, sobre vídeos sintéticos `testsrc2` gerados em CPU em diretório temporário isolado:

| Cenário sintético | Resultado esperado | Resultado observado (fornecido pelo operador) |
| --- | --- | --- |
| `ok.mkv` (íntegro) | `integrity`/`completeness`/`conformance` `passed`; 600 quadros; 0 intervalos > 100 ms e 0 posições nominais vazias; repetição `passed`; origem preservada | `passed`/`passed`/`passed`; `600` quadros; pacotes/DTS ausentes `(600, 2)`; intervalos `16.0–17.0 ms` (`n=599`, `p50=17.0`, `mean=16.66611`, `stdev=0.471601`); repetição `passed`; SHA-256 preservado (`1fc93ff1164d8b1f`) |
| `empty.mkv` | `integrity` e `completeness` `failed`; origem preservada | `integrity=failed`, `completeness=failed`, `conformance=inconclusive`; SHA-256 `e3b0c44298fc1c14` |
| `truncated.mkv` | `integrity` e `completeness` `failed` | `File ended prematurely` (`count=1`, `sample` normalizada, `truncated=False`); déficit `6.001 s` frente a `10.0 s` declarados; SHA-256 `60df45455343e75d` |
| `corrupted.mkv` | `integrity` `failed` mesmo com código de saída `0` | `(0, 401, 11)` (código `0`, `401` quadros, `11` mensagens); SHA-256 `aafe9f492fd04f04` |
| `garbage.mkv` | `integrity` `failed` e decodificação não executada | `FFprobe não conseguiu ler o contêiner`; SHA-256 `4a833ec599c32771` |
| Conformidade divergente (`ok.mkv`) | `codec`, `resolution` e `duration` `failed` | Os 3 itens `failed` (`\|declarada − esperada\| = 590.0 s`) |
| `gap.mkv` | 1 intervalo > 100 ms, 12 posições nominais sem quadro, `integrity=passed` sem classificar descarte | `217.0 ms` (`ge_2_5T=1`), `12` posições nominais; `integrity=passed`, `completeness=passed`, `conformance=inconclusive`; SHA-256 `9e749272345e0059` |
| `jitter.mkv` | Base `1/1000` preservada e jitter visível em ms | `('1/1000', 11.0, 22.0)`; SHA-256 `2f9cd0241e5d684b` |
| `ok.ts` e `cut.ts` (`I4A-02`) | `completeness=inconclusive` em ambos (duração estimada); `cut.ts` com `integrity=failed` | `ok.ts`: `passed`/`inconclusive`/`inconclusive` (`fd14629b98ac2c9d`); `cut.ts`: `failed`/`inconclusive`/`inconclusive` (`2b45523aba31ddc9`) |
| `FFREPORT` (`I4A-03`) | Nenhum arquivo de relatório criado | `[]` |
| Timeout real (`I4A-03/04`) | `decode.status=timeout` e `integrity=inconclusive` | `status=timeout`, `returncode=None`, `elapsed_seconds=0.059`, `stderr_truncated=False`, `partial_messages=None` |
| Origem por link (`I4A-05`) e `Expectations(fps=0)` (`I4A-06`) | Recusa explícita | `True` em ambos |
| Limite de saída (`I4A-03`) | Encerramento por `SIGXFSZ` (`-25`) com `stdout <= 1 MiB` | `(-25, 0)` (`returncode=-25`, `len(stdout)=0`, confirmando também a proteção de `stdout` em sinal da rodada residual) |
| Limite de memória (`I4A-03/04`) | Recusa sem veredito sobre o arquivo | `recusada: Versão de ffprobe não reconhecida ou não verificável.` |
| Diretório de trabalho final | Apenas os 9 arquivos sintéticos criados no diretório temporário | `['corrupted.mkv', 'cut.ts', 'empty.mkv', 'gap.mkv', 'garbage.mkv', 'jitter.mkv', 'ok.mkv', 'ok.ts', 'truncated.mkv']` |
| Registro informativo (`INFO`, não contabilizado) | Observação descritiva fora da contagem | `2.41 s` para 10 s de vídeo 1080p60 sintético em CPU (observação única; não mede desempenho nem vale para gravações reais) |

### Histórico preservado, limitações e dívidas técnicas opcionais

- Todo o histórico de implementação e auditorias anteriores (I4a inicial, I4a.1 Claude Code, I4a.1 rodada residual e incrementos I0–I3.1) permanece preservado abaixo e nos documentos `I4A_AUDIT.md`, `I4A_REVIEW_FIXES.md` e `I4A_FINAL_AUDIT.md`.
- **Limitações mantidas:** análise de gravações reais pelo Quality Analyzer não foi executada pelo agente; `CA-01`, `CA-02`, `CA-03` e `CA-09` não são julgados no I4a (pertencem ao I4b, não autorizado); ocultação de erros H.264 não reportada pelo decodificador não é detectável; duração truncada gravada no próprio cabeçalho não é detectável por comparação de duração; formatos sem duração no cabeçalho (ex.: MPEG-TS) ficam `inconclusive` em completude; marcadores de falta de memória/carregamento dependem de texto/código do FFmpeg/loader; `RLIMIT_*` exige POSIX; ferramentas recebem caminho (não descritor).
- **Dívidas técnicas opcionais preservadas sem implementação:** passagem de descritor (`/proc/self/fd` ou `pipe:`) às ferramentas; streaming de `packets` e `framemd5`; ampliação futura de `HEADER_DURATION_FORMATS`; consolidação global das barreiras sintéticas em `tests/conftest.py` e isolamento local de `os.replace` no teste antigo de `test_quality.py`; releitura do manifesto sob lock e nota explícita para vídeo de 1 quadro.

### Verificações desta consolidação (observado pelo agente)

- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider` → **554 aprovados, 0 reprovados, 0 ignorados** (3,02 s; 372 pré-I4a + 182 específicos de qualidade; zero avisos).
- `git diff --check` e `git diff --check ee4ad5f` → saída `0`.
- Conferência de links locais e ausência de espaços finais nos nove documentos Markdown (`AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`, `docs/DEVELOPMENT_LOG.md`, `docs/I4A_AUDIT.md`, `docs/I4A_REVIEW_FIXES.md`, `docs/I4A_FINAL_AUDIT.md`) → `ALL_9_DOCS_OK`.
- Conferência SHA-256 antes/depois (35 arquivos: `src/neuropilot_local/*.py`, `tests/*.py`, `scripts/i4a_synthetic_validation.py`, relatórios anteriores e arquivos protegidos) → `SHA256_PROTECTED_OK` (zero alterações em código-fonte ou testes nesta consolidação).
- Nenhum acesso a `data/sessions/`, `configs/local/`, credenciais ou gravações privadas; nenhuma captura, consulta a hardware/sensores, instalação, commit, push ou início de I4b/I5/I6.

## 2026-12-10 — I4a.1 (rodada residual): correções frente ao relatório completo da auditoria (aguarda reauditoria e aprovação humana)

### Autorização, diagnóstico e separação de proveniência

Como a rodada inicial do I4a.1 (Claude Code, 439 → 524 testes, +85 regressões) foi implementada sem acesso ao relatório completo da auditoria, o usuário autorizou uma rodada pontual de correções residuais pelo **Antigravity**, preservando integralmente as correções já adequadas do Claude Code e salvando o relatório completo da auditoria original em [I4A_AUDIT.md](I4A_AUDIT.md).

O diagnóstico completo item a item em [I4A_REVIEW_FIXES.md](I4A_REVIEW_FIXES.md) classificou `I4A-01` como **`RESOLVED`** (não refeito) e `I4A-02` a `I4A-08` como **`PARTIALLY RESOLVED`** devido a lacunas específicas do relatório original que não eram dedutíveis apenas pelos títulos.

### Ciclo RED → GREEN → REFACTOR (observado pelo agente)

Comando: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider`.

- **Baseline (pós-Claude Code):** **524 aprovados**, 0 reprovados, 0 ignorados (3,24 s).
- **RED (30 regressões novas ao final de `tests/test_quality_hardening.py` antes de alterar código/docs):** **23 reprovados, 531 aprovados** (os 524 anteriores preservados + 7 guardas em caminhos de erro antes sem cobertura).
- **GREEN (correções residuais em `quality.py`, `cli.py`, `docs/REQUIREMENTS.md` e barreiras em `test_quality.py`/`test_quality_hardening.py`):** **554 aprovados**, 0 reprovados, 0 ignorados (3,17 s).
- **REFACTOR (guarda contra `OverflowError` em `_fraction` e reconciliação documental):** verificação final executada abaixo com `-W error`.

### Resumo das correções residuais

- **`I4A-02`:** `_completeness()` mede a cobertura exata `(last.pts + last.duration - first.pts) * time_base` em `Fraction`, reprovando início tardio (`first_pts > tolerance` com déficit) e anotando offset não nulo quando a duração é coberta.
- **`I4A-03`:** `QualityDeps.decode_timeout_max` (padrão `3600.0` s) impõe teto absoluto independente dos metadados do arquivo e de `decode_timeout_factor`, registrado em `execution.limits.decode_timeout_max_seconds`; `limited_run()` retorna `stdout=b""` se o filho morre por sinal (`returncode < 0`) e limita a leitura a `output_bytes`.
- **`I4A-04`:** consulta de pacotes omitida quando `video_streams == 0`; `_packets()` registra `status`/`returncode`; `_integrity()` e `tool_failures()` refletem falhas/timeouts/erros de parsing de pacotes (preservando `quality.json` válido em `--replace`).
- **`I4A-05`:** `_source_identity()` inclui `st_ctime_ns`; `analyze_session()` reexecuta `reject_symlinks(target)` e checagem de arquivo regular imediatamente antes de `atomic_write_json`.
- **`I4A-06`:** `_path_names()` inclui `str(path.absolute())`; `compare_previous()` classifica divergência de `expectations` ou `context` como `inconclusive`.
- **`I4A-07`:** `cli.py` diferencia mensagem de `KeyboardInterrupt` para `analyze`; `docs/REQUIREMENTS.md` reconciliado nas linhas 7, 54 (`RES-10`) e 64.
- **`I4A-08`:** barreiras de `tests/test_quality.py` e `tests/test_quality_hardening.py` stubam `mss.exception` e bloqueiam `shutil.disk_usage`; 30 regressões adicionais cobrem os itens residuais e lacunas anteriores.

### Verificações desta rodada (observado pelo agente)

- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider` → **554 aprovados, 0 reprovados, 0 ignorados** (3,17 s no GREEN; 3,29 s após REFACTOR/docs).
- `git diff --check` e `git diff --check ee4ad5f` → saída `0`; conferência de links locais e ausência de espaços finais nos oito documentos Markdown e nos arquivos Python de I4a/I4a.1 sem apontamentos.
- Conferência SHA-256 antes/depois (26 arquivos protegidos) e `git diff --exit-code ee4ad5f` confirmaram preservação integral do gravador, monitoramento, manifestos, testes anteriores ao I4a, `tests/output/test_nvenc.mp4` (`25.328.802` bytes) e diretórios vazios `src/controller/` e `src/dataset/`.
- Nenhum acesso a `data/sessions/`, `configs/local/`, credenciais ou gravações privadas; nenhuma captura, consulta a hardware/sensores, instalação de dependências, commit, push ou início de I4b/I5/I6.

## 2026-12-10 — I4a.1: hardening do Quality Analyzer (aguarda reauditoria independente e aprovação humana)

### Autorização e escopo (fornecidos pelo usuário)

Auditoria independente do I4a: `APPROVED WITH MINOR CHANGES` (0 CRITICAL, 0 HIGH, 3 MEDIUM, 5 LOW). Autorizada rodada pontual de hardening exclusivamente no módulo genérico de verificação de integridade técnica de vídeo, para os achados `I4A-01` a `I4A-08`, com regressões executadas **antes** das correções, contratos obrigatórios (ausência de evidência inconclusiva; falha de ferramenta nunca aprova; subprocessos com limites efetivos; origem e manifesto imutáveis; reanálise com falha não destrói relatório válido; erro de segurança não mascarado como concorrência; resultado determinístico separado da execução) e validação somente com vídeos sintéticos gerados em CPU em diretórios temporários. Base: `ee4ad5f` + I4a não versionado (0.4.0, 439 testes). Não autorizados: `data/sessions/`, `configs/local/`, gravações privadas, capturas, simuladores, sensores, dispositivos, alterações no gravador/monitoramento, instalação, sudo, commits, pull/push e I4b. O relatório detalhado da auditoria não estava no repositório; os achados foram reconstruídos a partir dos títulos fornecidos e de evidências reproduzidas pelo agente, conforme [I4A_REVIEW_FIXES.md](I4A_REVIEW_FIXES.md).

### Ciclo (observado pelo agente)

- **Evidência prévia com ferramentas reais (vídeos sintéticos):** MPEG-TS cortado com completude `passed` (duração estimada); `FFREPORT` criando `ffreport-ffmpeg.log` e `ffreport-ffprobe.log`; `sha256_file(chunk_bytes=0)` igual ao SHA-256 vazio; `Expectations(fps=0)` → `ZeroDivisionError`; tolerância `NaN` → `ValueError`.
- **RED:** `tests/test_quality_hardening.py` com 82 casos → **78 reprovados, 4 aprovados** (guardas de não regressão); 439 anteriores intactos. Na validação real, um limite de memória baixo fez o FFmpeg terminar com código 127 por falha do carregador; 3 regressões adicionais → **3 reprovados** antes da correção.
- **GREEN:** **524 aprovados** (439 + 85).
- **REFACTOR:** validação do relatório anterior sem duplicação (`_well_formed`/`_valid_previous`) e linhas longas → **524 aprovados**.
- Distribuição das regressões (RED/total): I4A-01 10/10, I4A-02 5/5, I4A-03 7/7, I4A-04 11/13, I4A-05 5/6, I4A-06 35/35, I4A-07 6/6, I4A-08 2/3.

### Validação sintética real (fora da suíte)

`PYTHONPATH=src neuropilot/bin/python scripts/i4a_synthetic_validation.py`: **35/35 verificações efetivas** e 1 registro informativo não contabilizado (uma análise de 10 s de vídeo 1080p60 sintético levou cerca de 2,5 s; observação única, não medição de desempenho). Inclui TS íntegro/truncado com completude `inconclusive`, `FFREPORT` sem arquivos criados, timeout real `inconclusive`, origem por link recusada, parâmetro inválido recusado, limite de saída com `SIGXFSZ` (código −25, saída de 1.048.576 bytes) e limite de memória que recusa a análise sem veredito. Todas as análises reais usaram o executor limitado padrão.

### Arquivos

- Criados: `tests/test_quality_hardening.py` (85 casos), `docs/I4A_REVIEW_FIXES.md`.
- Modificados: `src/neuropilot_local/quality.py`, `src/neuropilot_local/cli.py` (ajuda de `analyze`), `scripts/i4a_synthetic_validation.py`, `tests/test_quality.py` (somente a barreira de psutil reforçada; nenhuma expectativa alterada), `AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md` e este registro.
- Não modificados: gravador, monitoramento, manifestos, `storage.py` (desde o I4a), testes anteriores ao I4a e arquivos protegidos.

### Limitações

Ver [I4A_REVIEW_FIXES.md](I4A_REVIEW_FIXES.md). Em resumo: classificação de falta de memória/carregamento por marcadores textuais; código positivo do FFprobe tratado como recusa do arquivo; ferramentas recebem o caminho, não o descritor; quadros mantidos em memória; formatos sem duração de cabeçalho ficam com completude `inconclusive`; nenhuma gravação real analisada pelo agente; I4b, I5 e I6 não autorizados.

## 2026-12-10 — I4a: Quality Analyzer (aguarda auditoria independente e aprovação humana)

### Autorização e escopo (fornecidos pelo usuário)

Planejamento do I4 aprovado com as decisões D1–D7: divisão em I4a/I4b, análise por comando próprio (`analyze`), `--replace` explícito, sessões `failed`/`interrupted` aceitas, código 0 quando a análise é gravada, relatório JSON/Markdown no I4b e validação fora da suíte com vídeos sintéticos. Autorizado **exclusivamente o I4a** como módulo genérico de verificação de integridade técnica de arquivos de vídeo, com oito correções conceituais obrigatórias (separar integridade, completude, conformidade e reprodutibilidade; SHA-256 não prova integridade; pacotes ≠ quadros; ordem de decodificação ≠ ordem de apresentação; resultados determinísticos separados da execução; ausência nunca vira zero ou aprovação; sem classificar quadros como descartados/duplicados; nenhum critério experimental declarado validado fora do protocolo). Baseline: `ee4ad5f` = `origin/main`, árvore limpa, 372 testes. Não autorizados: alterar o gravador ou manifestos, acessar `data/sessions/` ou `configs/local/`, gravações privadas, capturas, dispositivos, instalação, I4b/I5/I6, commit e push.

### Observações de comportamento das ferramentas (observado pelo agente, vídeos sintéticos em CPU)

Antes do desenho, FFmpeg/FFprobe 6.1.1 foram exercitados em vídeos `testsrc2` gerados em diretório temporário do scratchpad:

- `-f framemd5` sem opções quantiza os timestamps à taxa nominal (`#tb 0: 1/60`); com `-fps_mode passthrough -enc_time_base:v demux` a base do demuxer (1/1000 no MKV) é preservada.
- Arquivo truncado (primeiros bytes de um MKV de 3 s): FFprobe declara a duração completa, FFmpeg termina com **código 0**, imprime `File ended prematurely` e entrega 83/180 quadros.
- Arquivo com bytes corrompidos no meio: FFmpeg termina com **código 0**, entrega 180/180 quadros por ocultação de erros e imprime 51 mensagens. Conclusão: o código de saída não basta; mensagens e completude são verificadas separadamente.
- Matroska não armazena DTS (`N/A` nos pacotes); mensagens trazem nome do arquivo e endereços de memória variáveis, normalizados no relatório.

### Ciclo RED → GREEN → REFACTOR (observado pelo agente)

Comando: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider`.

- **Baseline:** 372 aprovados.
- **RED:** `tests/test_quality.py` escrito antes do módulo → erro de coleta (`neuropilot_local.quality` inexistente); 372 anteriores intactos. Com o núcleo escrito e a CLI ainda ausente: 2 reprovados (`analyze` inexistente), 437 aprovados. Um defeito do próprio teste (fake de processo sem `stderr`) foi corrigido no teste. Como o núcleo foi escrito antes da primeira execução dos testes, a capacidade dos testes de detectar defeitos foi comprovada por **8 mutações temporárias** do núcleo, todas detectadas (1 a 5 reprovações cada; arquivo restaurado e conferido com `cmp`): ignorar mensagens do decodificador, aceitar retrocesso de PTS, remover a checagem de cobertura, tratar timeout como aprovado, igualar pacotes a quadros, tratar ausência de expectativa como aprovada, não normalizar endereços e ignorar alteração da origem.
- **GREEN:** CLI `analyze` e versão 0.4.0 → **439 aprovados**.
- **REFACTOR:** lock via `ExitStack` com mensagem própria, nova verificação de `quality.json` existente sob o lock, prefixo `.quality-` no temporário (`atomic_write_json` ganhou parâmetro `prefix` com padrão inalterado), ramos duplicados removidos → **439 aprovados**.

### Validação sintética com ferramentas reais (observado pelo agente; fora da suíte)

`PYTHONPATH=src neuropilot/bin/python scripts/i4a_synthetic_validation.py` gera vídeos `testsrc2` 1920 × 1080, 60 FPS, 10 s, libx264 em CPU, em diretório temporário removido ao final, e deriva cópias vazia, truncada (40% dos bytes), corrompida (bytes invertidos entre 40% e 60%), ilegível, com lacuna de 12 quadros e com jitter de 5 ms. Resultado: **25/25 verificações aprovadas** em 22 s:

| Caso | Integridade | Completude | Observação |
| --- | --- | --- | --- |
| Íntegro | passed | passed | 600 quadros e 600 pacotes; conformidade passed; nenhum intervalo > 100 ms |
| Repetição do íntegro | — | — | mesmo digest; reprodutibilidade passed |
| Vazio | failed | failed | ferramentas de mídia não executadas |
| Truncado | failed | failed | `File ended prematurely`; apresentação termina 6,001 s antes dos 10 s declarados |
| Corrompido | failed | — | código 0, 401 quadros, 11 mensagens do decodificador |
| Ilegível | failed | inconclusive | FFprobe não lê o contêiner; decodificação não executada |
| Expectativa divergente | — | — | conformidade failed em codec, resolução e duração |
| Lacuna de 12 quadros | passed | passed | 1 intervalo de 217 ms; 12 posições nominais sem quadro; não classificado como descarte |
| Jitter de 5 ms | — | — | base 1/1000 preservada; intervalos de 11 a 22 ms |

Em todos os casos o SHA-256 da origem é idêntico antes e depois, e nenhum arquivo extra é criado. A análise do vídeo íntegro de 10 s levou 2,44 s (cerca de 4,1× o tempo real com `-threads 1`); a extrapolação para 600 s (cerca de 2,5 min) é estimativa, não medição.

### Arquivos

- Criados: `src/neuropilot_local/quality.py`, `tests/test_quality.py` (67 casos), `scripts/i4a_synthetic_validation.py` (integração local fora da suíte).
- Modificados: `src/neuropilot_local/cli.py` (comando `analyze`), `src/neuropilot_local/storage.py` (parâmetro `prefix` opcional em `atomic_write_json`), `src/neuropilot_local/__init__.py` (0.4.0), `AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md` e este registro.
- Não modificados: gravador (`recorder.py`, `session.py`), `manifest.py`, `resources.py`, testes anteriores e arquivos protegidos.

### Limitações

- Ocultação de erros do H.264: dano que o decodificador não reporta não é detectável por esta análise; integridade `passed` significa ausência de evidência de erro, não prova de conteúdo visual correto.
- Lacunas de timestamps e quadros idênticos são descritos sem atribuir causa. O `x11grab` atual não registra contadores de descarte em `ffmpeg.log` (nível `error`).
- A completude compara com a duração declarada pelo contêiner; se o próprio contêiner declarar uma duração truncada, a falta não é detectável por esse critério.
- A análise das gravações reais (30 s, 60 s e `Ctrl+C`) não foi feita pelo agente e depende do operador. CA-01/CA-02/CA-03/CA-09 não foram julgados (I4b). O desempenho foi observado apenas em vídeo sintético.
- Versões de FFmpeg diferentes podem produzir mensagens ou digests diferentes; nesse caso a reprodutibilidade é `inconclusive`, não `failed`.

## 2026-12-10 — Encerramento formal de I3 e I3.1

### Decisão e autorização (fornecidas pelo usuário)

O operador humano aprovou a validação operacional em hardware real (gravação preliminar de 60 s e teste de encerramento manual por `Ctrl+C`) e autorizou a consolidação documental final e o **encerramento formal de I3 e I3.1**:

- **I3 e I3.1:** formalmente aprovados e encerrados.
- **Auditoria independente:** parecer **`APPROVED`** (evidência fornecida pelo usuário); oito achados (`I3-01` a `I3-08` de [I3_REVIEW_FIXES.md](I3_REVIEW_FIXES.md)) corrigidos.
- **Baseline final de testes sintéticos:** **372 testes aprovados**, zero falhas, zero ignorados.
- **Validação operacional de 60 segundos:** aprovada pelo operador humano (registrada na entrada seguinte).
- **Validação operacional de encerramento manual (`Ctrl+C`):** aprovada pelo operador humano (registrada abaixo).
- **Melhorias opcionais e recuperação explícita:** permanecem registradas como dívida técnica, sem implementação.
- **Próximo incremento previsto:** **I4 — Qualidade e relatórios**, **ainda não autorizado para implementação**.

Autorização desta etapa: exclusivamente consolidação documental (`AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/REQUIREMENTS.md` e `docs/DEVELOPMENT_LOG.md`), suíte completa com avisos tratados como erros (`-W error`) e `git diff --check`. Nenhuma modificação de código ou testes, leitura de artefatos privados (`data/sessions/`, `configs/local/`, credenciais), nova captura, consulta a hardware, instalação de dependências, commit ou início de I4 foi autorizado. O commit permanece sob responsabilidade do operador humano.

### Evidências do teste de encerramento manual por `Ctrl+C` (evidência fornecida pelo operador humano, não reproduzida pelo agente)

**Session ID:** `ebbc209f-b79e-4b28-9221-eab41cfac56a`.

#### Encerramento e processos

| Campo ou indicador | Valor fornecido pelo operador | Observação / limite |
| --- | --- | --- |
| `schema_version` | `3` | Manifesto v3 |
| `state` | `completed` | Encerramento limpo + inspeção básica válida |
| `recording.stop_reason` | `user` | Parada manual solicitada via `Ctrl+C` |
| `recording.stop_requested` | `true` | Pedido de parada registrado |
| `recording.shutdown_seconds` | `0.26381001200002174` | Abaixo do limite de ≤ 10 s do CA-07 **nesta sessão**, sem representar validação de todos os cenários |
| `recording.returncode` | `255` | Retorno do FFmpeg ao `SIGINT`; **não** usado isoladamente como evidência de integridade do vídeo |
| `recording.forced` | `false` | Sem escalonamento para `SIGTERM`/`SIGKILL` |
| Código de saída da CLI (`EXIT`) | `0` | Saída normal para `completed` com `stop_reason == "user"` |
| `PGREP` / processos residuais | `PGREP=1` | Nenhum processo residual correspondente encontrado |
| `recording.experimental_evaluation` | `not_evaluated` | Mantido não avaliado automaticamente |

#### Vídeo

| Medida ou verificação | Valor fornecido pelo operador | Observação / limite |
| --- | --- | --- |
| Codec / resolução | H.264 / 1920 × 1080 | Relato do operador |
| FPS nominal / duração | 60 FPS / 29,35 s | Relato do operador |
| Quadros registrados / nominais esperados | 1.746 / 1.761 | Conferência aritmética: 29,35 × 60 = 1.761; diferença = 15 quadros. **Não classificar a diferença de 15 quadros como descarte ou duplicação** sem evidências adicionais |
| Tamanho (`final_video_bytes`) | 70.217.624 bytes | Relato do operador |
| Decodificação completa por CPU | `DECODE=0` | Validação externa de integridade independente de `returncode: 255` |
| `ffmpeg.log` | Vazio | Relato do operador; arquivo não lido pelo agente |

#### Telemetria (`resources.jsonl` e `manifest.monitoring.resources`)

| Campo ou indicador | Valor fornecido pelo operador | Observação / limite |
| --- | --- | --- |
| `status` | `complete` | Escrita completa dos registros JSONL (não afirma disponibilidade de 100% de todas as métricas) |
| `expected_samples` / `attempted_samples` / `written_samples` | `30` / `29` / `29` | `missed: 0`; `final_samples: 1`; total de **32 registros JSONL** (1 cabeçalho + 29 periódicas + 1 final + 1 resumo) |
| `temporal_coverage` | `0.966667` | Conferência aritmética: 29 / 30 ≈ 0,966667 (96,67%) |
| `collector_errors` / `error` | `0` / `null` | Sem erros de coleta reportados |
| Consistência JSONL × manifesto | Consistente | Contadores e indicadores comuns do resumo JSONL consistentes com o manifesto |
| CPU da árvore de processos | 28 válidas; disponibilidade `96,5517%`; cobertura efetiva `93,3333%` | **Não inferir a causa da amostra indisponível de CPU** |
| Demais métricas apresentadas | 29 válidas; disponibilidade `100%`; cobertura efetiva `96,6667%` | Valores individuais de consumo computacional não fornecidos e não inferidos |
| `gpu_returncode` / `gpu_start_error` / `gpu_stop_error` | `0` / `null` / `null` | `gpu_unsupported_fields: []`; `host_unavailable: null` |

#### Armazenamento (`monitoring.storage_guard`, `preflight` e `budget`)

| Campo | Valor fornecido pelo operador |
| --- | --- |
| `preflight_free_bytes` | `163431092224` |
| `min_free_bytes_observed` | `163359080448` |
| `reserve_bytes` | `5368709120` |
| `video_budget_bytes` | `4294967296` |
| `final_video_bytes` | `70217624` |
| `exceeded` | `false` |
| `storage_guard.status` | `stopped` |
| `degraded` / `failed_checks` | `false` / `0` |
| `trigger` / `last_error` | `null` / `null` |

### Estado após o encerramento e limitações obrigatórias

- **I3 e I3.1: formalmente concluídos e encerrados** (auditoria independente `APPROVED`, 8 achados `I3-01` a `I3-08` corrigidos, 372 testes sintéticos aprovados, validação operacional de 60 s aprovada e validação operacional de encerramento manual por `Ctrl+C` aprovada pelo operador humano).
- **Próximo incremento previsto: I4 (Qualidade e relatórios)** — **ainda não autorizado para implementação**.
- **Limitações mantidas explicitamente:**
  - Todas as evidências operacionais (60 s e `Ctrl+C`) são **fornecidas pelo operador humano, não reproduzidas pelo agente**.
  - O **CA-04 integral** permanece pendente.
  - O tempo observado de encerramento (`0,26381001200002174 s`) atende ao limite de 10 s do **CA-07** **nesta sessão**, sem representar validação de todos os cenários (como contenção extrema, escalonamento forçado ou parada protetiva por armazenamento).
  - O **experimento de 600 segundos** permanece pendente.
  - `recording.experimental_evaluation` permanece `"not_evaluated"`.
  - Valores ausentes de consumo computacional não foram inferidos; não se infere a causa da amostra indisponível de CPU nem se classificam os 15 quadros de diferença (ou os 22 da sessão de 60 s) como descarte ou duplicação sem evidências adicionais.
  - Melhorias opcionais (incluindo recuperação explícita de sessões presas, consolidação global de barreiras em `tests/conftest.py`, resolução dinâmica de display, tratamento de montagens travadas e VRAM por processo) permanecem como **dívida técnica**, sem implementação.

### Verificações do agente no encerramento de I3/I3.1

- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider` → **372 aprovados, 0 reprovados, 0 ignorados, 2,36 s** (avisos tratados como erros; testes sintéticos preservados sem acesso a hardware, tela, rede ou dados privados).
- `git diff --check` → saída `0`; conferência de links locais e ausência de espaços finais nos cinco documentos atualizados (`AGENTS.md`, `README.md`, `ROADMAP.md`, `docs/REQUIREMENTS.md`, `docs/DEVELOPMENT_LOG.md`) sem apontamentos.
- Conferência SHA-256 antes/depois (30 arquivos: `src/neuropilot_local/*.py`, `tests/*.py`, `docs/ARCHITECTURE.md`, `docs/I1_REVIEW_FIXES.md`, `docs/I2_REVIEW_FIXES.md`, `docs/I3_REVIEW_FIXES.md`, `requirements.txt`, `.gitignore`, `pytest.ini`, `configs/i1.example.json`, `tests/output/test_nvenc.mp4`) e `git status --short --untracked-files=all` confirmaram alterações exclusivas nos cinco documentos autorizados.
- Nenhuma modificação de código ou testes, leitura de artefatos privados, nova captura, consulta a hardware, instalação de dependência, adição ao índice, commit ou início de I4 foi realizado. O commit fica a cargo do operador humano.

## 2026-12-10 — Consolidação da validação preliminar de 60 s (I3/I3.1) e roteiro do teste de Ctrl+C

### Escopo, aprovação preliminar e proveniência

O operador humano aprovou a **validação preliminar de 60 segundos** e autorizou exclusivamente:

1. A consolidação documental das evidências da primeira gravação real monitorada de 60 s em `docs/DEVELOPMENT_LOG.md`, `ROADMAP.md` e `AGENTS.md`;
2. A preparação do roteiro para o **teste de encerramento manual por `Ctrl+C`**, a ser executado pelo operador humano em ambiente civil.

Todas as informações experimentais da sessão de 60 s abaixo constituem **evidência fornecida pelo operador humano, não reproduzida pelo agente nesta conversa**. O agente não acessou `data/sessions/`, vídeos privados, configurações privadas (`configs/local/`) ou credenciais, não executou capturas nem consultas a hardware, não inferiu valores ausentes, não modificou código ou testes, não criou commits e não iniciou I4. O encerramento formal de **I3/I3.1** permanece pendente dos resultados do teste de `Ctrl+C` e de aprovação humana explícita.

### Evidências da validação preliminar de 60 segundos (evidência fornecida pelo operador humano, não reproduzida pelo agente)

#### Manifesto v3

| Campo ou indicador | Valor fornecido pelo operador | Observação / limite |
| --- | --- | --- |
| `state` | `completed` | Integridade técnica básica na finalização; não julga critérios CA |
| `recording.stop_reason` | `duration` | Término natural pela duração configurada |
| `recording.returncode` | `0` | Retorno do processo FFmpeg |
| Código de saída da CLI | `0` | Retorno normal da CLI `record` |
| `recording.forced` | `false` | Sem escalonamento forçado |
| `recording.shutdown_seconds` | `null` | Sem pedido antecipado de parada; CA-07 não medido nesta sessão |
| `recording.experimental_evaluation` | `not_evaluated` | Nenhum critério CA é julgado automaticamente |
| `session_id` | Não fornecido nesta conversa | Não inferido nem consultado pelo agente |

#### Vídeo

| Medida ou verificação | Valor fornecido pelo operador | Observação / limite |
| --- | --- | --- |
| Codec / resolução | H.264 / 1920 × 1080 | Relato do operador |
| Duração / FPS nominal | 60,0 s / 60 FPS | Relato do operador |
| Quadros esperados (nominais) | 3.600 | Conferência aritmética: 60 × 60 = 3.600 |
| Quadros registrados | 3.578 | Relato do operador |
| Diferença frente ao nominal | 22 quadros (≈ 99,39% registrados) | Conferência aritmética: 3.600 − 3.578 = 22; 3.578 / 3.600 ≈ 99,39%. **Não classificar como quadros descartados** nem afirmar ausência de duplicações sem evidência adicional (estatísticas de drop/dup ou PTS) |
| Tamanho aproximado | ≈ 139 MB | Valor aproximado fornecido; contagem exata de bytes não fornecida |
| Decodificação completa | Código de retorno `0` | Evidência fornecida pelo operador |
| `ffmpeg.log` | Vazio | Relato do operador; arquivo não lido pelo agente |

#### Telemetria (`resources.jsonl`), GPU, armazenamento e processos

- **Telemetria (`resources.jsonl`):** cabeçalho presente; **60 amostras periódicas**; **1 amostra final**; resumo presente; numeração contínua; resumo idêntico ao registrado no manifesto (`manifest.monitoring.resources`); **cobertura temporal observada de 98,4%**; nenhuma amostra perdida reportada; nenhum erro de coleta reportado; nenhum valor ausente substituído por zero.
- **GPU (`nvidia-smi`):** **8 campos** consultados pelo `nvidia-smi` apresentaram valores reais; nenhum campo identificado como não suportado; código de retorno do `nvidia-smi`: `0`. Os valores individuais das métricas de GPU, CPU, RAM e VRAM **não foram fornecidos nesta conversa** e não foram inferidos.
- **Proteção de armazenamento (`storage_guard` e `budget`):** guarda encerrada normalmente; nenhuma degradação; nenhum gatilho de proteção acionado; tamanho do vídeo dentro do orçamento de 4 GiB.
- **Encerramento dos processos:** verificador com zero falhas; nenhum processo residual encontrado pela consulta realizada (`PGREP=1`).

#### Limitações e ressalvas mantidas explicitamente

- A validação de 60 segundos é **preliminar** (aprovada pelo operador como validação preliminar, sem encerrar formalmente I3/I3.1).
- O `session_id` e os valores individuais detalhados de consumo de recursos (GPU, CPU, RAM e VRAM) não foram fornecidos nesta conversa.
- A cobertura temporal observada foi de **98,4%** (acima do limiar proposto de 95%), porém **o CA-04 não está integralmente validado** (faltam os valores quantitativos detalhados de recursos, métricas p95/máximo e execução do protocolo completo).
- Os **22 quadros de diferença** não podem ser classificados como descartados, e nenhuma conclusão sobre quadros descartados ou duplicados está autorizada sem evidência adicional.
- O **CA-07 ainda não foi medido**, pois a gravação terminou naturalmente pela duração (`shutdown_seconds: null`).
- Não foi comprovada a carga computacional do simulador durante a sessão.
- O **experimento de 600 segundos** permanece pendente.
- `recording.experimental_evaluation` permanece `"not_evaluated"`.

### Procedimento preparado para o teste de encerramento manual por `Ctrl+C` (NÃO executado pelo agente)

**Objetivo:** validar em hardware real, durante uma sessão de gravação manual de vídeo em ambiente civil (simulador esportivo civil, sem coleta de controles), o encerramento controlado acionado pelo operador via **`Ctrl+C`**, medindo `shutdown_seconds` para comparação direta com o limite de **≤ 10 segundos** estabelecido no **CA-07**, além de confirmar integridade do vídeo por decodificação completa, consistência entre `resources.jsonl` e manifesto e ausência de processos órfãos.

**Pré-condições (conferir antes de iniciar):**

1. Confirmar display ativo da sessão X11 (`echo $DISPLAY`) e conferir que a configuração privada `configs/local/record.json` (ignorada em `.gitignore:66:/configs/local/`) aponta para o display, monitor/região autorizados e `sessions_root` corretos.
2. Verificar pelo catálogo que não há sessão ativa/incompleta bloqueando a raiz (`PYTHONPATH=src neuropilot/bin/python -m neuropilot_local list --root data/sessions`) e confirmar que não há processos `ffmpeg` ou `nvidia-smi` residuais antes de iniciar.
3. Abrir o ambiente civil / simulador esportivo civil na região configurada (pilotagem manual; sem aquisição de eventos de controle).

**Execução pelo operador (em primeiro plano, a partir da raiz do repositório):**

```bash
PYTHONPATH=src neuropilot/bin/python -m neuropilot_local record \
  --config configs/local/record.json \
  --duration 60 \
  --confirm-capture
```

1. Aguardar a confirmação de captura em andamento por cerca de **15 a 20 segundos** (tempo suficiente para gerar amostras periódicas em `resources.jsonl`, mantendo margem ampla antes do término automático de 60 s).
2. Pressionar **`Ctrl+C` uma única vez** no terminal em primeiro plano e aguardar o retorno completo ao prompt, sem enviar sinais repetidos (se ocorrer sinal repetido durante a finalização, registrar o aviso de sinal adiado emitido em `stderr`).
3. Capturar imediatamente o código de saída da CLI (`echo $?`), eventuais mensagens em `stderr` e o `session_id` do JSON impresso em `stdout`.

**Itens obrigatórios a registrar e verificar (substituir `<UUID>` pelo `session_id` gerado):**

1. **Estado final do manifesto (`state`):** inspecionar via `PYTHONPATH=src neuropilot/bin/python -m neuropilot_local show --root data/sessions <UUID>`. Esperado em encerramento limpo: `state == "completed"` (com `"schema_version": 3` e `recording.experimental_evaluation == "not_evaluated"`). Se houver escalonamento ou falha, registrar `"interrupted"` ou `"failed"` e o campo `recording.error`.
2. **Motivo da parada (`recording.stop_reason`):** esperado `"user"` (salvo se a guarda de armazenamento disparar antes, caso em que apareceria `"storage"` ou `"guard_unavailable"`).
3. **`recording.stop_requested`:** esperado `true`.
4. **`recording.shutdown_seconds` (comparação com CA-07):** registrar o valor numérico obtido (intervalo monotônico do primeiro pedido de parada ao FFmpeg até a saída observada) e compará-lo explicitamente ao limite de **10 segundos** estabelecido no **CA-07** (`shutdown_seconds <= 10.0`).
5. **Código de retorno do FFmpeg (`recording.returncode`):** registrar o código exato retornado pelo FFmpeg (em parada via `SIGINT`, o contrato v3 aceita `0` ou `255` para `completed`). **Regra obrigatória:** não considerar exclusivamente o código de retorno do FFmpeg (`0` ou `255`) como evidência de integridade do vídeo.
6. **Código de saída da CLI:** registrar o retorno de `echo $?` (esperado `0` quando `state == "completed"` e `stop_reason == "user"`; `1` em `failed`/`interrupted`; `3` em parada protetiva de armazenamento; `130` apenas se cancelado antes do início da captura).
7. **Indicador de encerramento forçado (`recording.forced`):** esperado `false`; se `true`, indica escalonamento forçado (`SIGTERM`/`SIGKILL`), impedindo `state == "completed"`.
8. **Integridade do vídeo por decodificação completa:** não se apoiar apenas em `recording.returncode` nem na inspeção básica (`inspection.decode_checked == false`). Conferir `data/sessions/<UUID>/recording.mkv` não vazio (`ls -lh`), inspecionar metadados e contagem de quadros via `ffprobe -v error -protocol_whitelist file -show_streams -show_format -count_frames -of json data/sessions/<UUID>/recording.mkv` e executar **decodificação completa externa por CPU**:

   ```bash
   ffmpeg -v error -protocol_whitelist file -i data/sessions/<UUID>/recording.mkv -map 0:v:0 -f null -
   echo $?
   ```

   Registrar o código de retorno da decodificação (esperado `0`), `stderr` (esperado vazio), duração/frames observados e tamanho/conteúdo de `data/sessions/<UUID>/ffmpeg.log`.
9. **Consistência entre `resources.jsonl` e manifesto:** verificar que `data/sessions/<UUID>/resources.jsonl` contém `"kind": "header"`, amostras `"kind": "sample"` (`"trigger": "tick"` e `"trigger": "final"`) com numeração contínua e `"kind": "summary"` ao final, e confirmar **correspondência exata** entre `"kind": "summary"` e `manifest.monitoring.resources` (`status`, `expected_samples`, `attempted_samples`, `written_samples`/`samples`, `final_samples`, `missed`, `temporal_coverage`/`coverage`, `valid_samples_by_metric`, `availability_by_metric`, `effective_coverage_by_metric`, `errors_by_source`, `collector_errors`), bem como `monitoring.storage_guard` e `monitoring.budget`.
10. **Ausência de processos órfãos associados à sessão:** imediatamente após o retorno da CLI, verificar que não restaram processos `ffmpeg` ou `nvidia-smi` associados à sessão (por exemplo: `pgrep -fa 'ffmpeg|nvidia-smi'; echo "PGREP=$?"` — esperado `PGREP=1` sem outros processos em execução, ou `ps -ef | grep -E 'ffmpeg|nvidia-smi'` confirmando ausência de processos residuais da sessão).

**Observação:** o agente **não executou** este teste; os resultados serão relatados pelo operador e registrados como evidência fornecida pelo operador humano, aguardando aprovação humana para o encerramento formal de I3/I3.1.

### Verificações desta consolidação (observado pelo agente)

- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider` → **372 aprovados, 0 reprovados, 0 ignorados, 2,35 s** (testes sintéticos preservados, sem acesso a hardware/sensores/vídeos).
- `git diff --check` → saída 0; conferência de links locais e ausência de espaços finais em `docs/DEVELOPMENT_LOG.md`, `ROADMAP.md` e `AGENTS.md` sem apontamentos.
- Conferência SHA-256 antes/depois e `git status --short --untracked-files=all` confirmaram alterações exclusivas em `docs/DEVELOPMENT_LOG.md`, `ROADMAP.md` e `AGENTS.md`, com **zero** modificações em código (`src/neuropilot_local/*.py`), testes (`tests/*.py`), outros documentos ou artefatos protegidos.
- Nenhuma captura, consulta a hardware, leitura de `data/sessions/` ou `configs/local/`, instalação de dependências, commit ou início de I4 foi realizado.

## 2026-12-10 — Consolidação técnica de I3 e I3.1 (validação prática pendente)

### Parecer da auditoria independente e escopo (evidência fornecida pelo usuário)

O usuário informou que a auditoria independente realizada pelo Claude Code sobre o **I3/I3.1** emitiu parecer **`APPROVED`**, confirmando:

- **372 testes aprovados**, zero falhas e zero testes ignorados;
- **113 testes** introduzidos no I3/I3.1 (88 no I3 + 25 novos no I3.1), com os 259 anteriores preservados;
- Oito achados (`I3-01` a `I3-08` de [I3_REVIEW_FIXES.md](I3_REVIEW_FIXES.md)) resolvidos e nenhuma regressão identificada;
- Arquivos protegidos preservados e `git diff --check` aprovado.

Esses resultados da auditoria são **evidência fornecida pelo usuário**, separada das verificações do agente abaixo. Autorização desta etapa: **exclusivamente documentação** (consolidar aprovação técnica do I3/I3.1, registrar validação prática pendente, dívida técnica opcional, semântica de `status="complete"` e procedimento de validação de 60 s para o operador), suíte sintética completa e `git diff --check`. Nenhuma alteração de código ou testes, instalação, consulta a hardware/sensores, captura, início de I4 ou commit foi autorizada.

### Semântica consolidada de telemetria e critérios experimentais

- `monitoring.resources.status == "complete"` descreve exclusivamente a **conclusão da escrita dos registros** em `resources.jsonl` (cabeçalho, amostras coletadas, amostra final e resumo gravados sem timeout da thread nem erro de escrita/loop) — **não** afirma disponibilidade integral de todas as métricas coletadas. A disponibilidade real de cada métrica ou fonte deve ser verificada em `valid_samples_by_metric`, `availability_by_metric`, `effective_coverage_by_metric`, `unavailable` e `collector_errors`.
- `written_samples` representa amostras cuja escrita e `flush` ocorreram sem erro de E/S no processo (com `fsync` do arquivo no fechamento, D7), sem constituir garantia absoluta de durabilidade contra perda de energia ou `fsync` do diretório.
- `recording.experimental_evaluation` permanece estritamente `"not_evaluated"`. Nenhum critério CA-01 a CA-09 é julgado automaticamente pelo gravador ou pela CLI.

### Dívida técnica registrada (melhorias opcionais, sem implementação)

- **Recuperação explícita de sessões presas:** tratamento explícito para sessões interrompidas por `SIGKILL` do próprio NeuroPilot ou falha na escrita final (`recording`/`stopping`/encerramento não confirmado) — sub-incremento separado, não autorizado.
- **Consolidação global das barreiras sintéticas:** unificar em `tests/conftest.py` a barreira de `mss`/`mss.exception` e `shutil.which` (atualmente mantidas em fixtures locais de `test_recording.py`, `test_resources.py` e `test_monitoring_lifecycle.py`, preservando `tests/conftest.py` intocado desde `fe3f13b`).
- **Resolução explícita de display X11:** evoluir seleção de display com precedência explícita sem troca silenciosa de display ou monitor.
- **Limitações de sensores e sistema de arquivos:** `disk_usage` bloqueante em montagens travadas (hoje mitigado apenas por `status="unresponsive"` da guarda), deduplicação de memória compartilhada no RSS somado e coleta de VRAM por processo.
- **Refinamento futuro de resumo de disponibilidade:** eventual indicador consolidado de completude de sensores, mantendo hoje `monitoring.resources.status="complete"` estritamente para a conclusão da escrita dos registros.

### Procedimento preparado para validação prática do operador (NÃO executado pelo agente)

**Objetivo:** realizar uma gravação manual monitorada de **60 segundos** em simulador esportivo civil, no ambiente Ubuntu 24.04/X11 do operador, para validar em hardware real o fluxo I3/I3.1 (manifesto v3, `resources.jsonl`, guarda de armazenamento e encerramento controlado) sem alterar configurações do sistema nem instalar dependências.

**Pré-condições (conferir antes de iniciar):**

1. Confirmar display ativo da sessão X11 (`echo $DISPLAY`) e conferir que a configuração privada `configs/local/record.json` (protegida por `.gitignore:66:/configs/local/`) aponta para o display correto, monitor/região autorizados, `sessions_root` correto (`../../data/sessions`) e limiares de `storage` (`min_free_bytes`, `reserve_bytes`, `video_budget_bytes`) coerentes com o volume de destino.
2. Opcionalmente, verificar quais campos o driver NVIDIA expõe neste host com uma consulta única: `nvidia-smi --help-query-gpu | grep -E '^"(index|utilization\.gpu|memory\.used|memory\.total|temperature\.gpu|utilization\.encoder|encoder\.stats\.(sessionCount|averageFps))"'`.
3. Abrir o simulador esportivo civil na região configurada (pilotagem manual; sem coleta de controles).

**Execução da gravação (em primeiro plano, a partir da raiz do repositório):**

```bash
PYTHONPATH=src neuropilot/bin/python -m neuropilot_local record \
  --config configs/local/record.json \
  --duration 60 \
  --confirm-capture
```

Registrar o código de saída do comando (`echo $?`), mensagens em `stderr` (eventuais avisos de display, guarda degradada ou sinal adiado) e o `session_id` retornado no JSON em `stdout`.

**Checklist de verificação posterior (substituir `<UUID>` pelo `session_id` gerado):**

1. **Existência e integridade do vídeo:** confirmar `data/sessions/<UUID>/recording.mkv` não vazio (`ls -lh`), inspecionar stream/duração/frames via `ffprobe -v error -protocol_whitelist file -show_streams -show_format -count_frames -of json data/sessions/<UUID>/recording.mkv` e executar decodificação integral externa por CPU via `ffmpeg -v error -protocol_whitelist file -i data/sessions/<UUID>/recording.mkv -map 0:v:0 -f null -` (esperado: código de retorno `0` e `stderr` vazio).
2. **Existência do manifesto v3:** confirmar `data/sessions/<UUID>/manifest.json` legível por `PYTHONPATH=src neuropilot/bin/python -m neuropilot_local show --root data/sessions <UUID>`, verificando `"schema_version": 3`, `versions.application == "0.3.0"` e `artifacts` contendo `diagnostic`, `video` e `resources`.
3. **Existência e legibilidade de `resources.jsonl`:** confirmar `data/sessions/<UUID>/resources.jsonl` não vazio e parseável linha a linha em JSON, começando por `"kind": "header"`, seguido por registros `"kind": "sample"` (`trigger` `"tick"` e `"final"`) e terminando por `"kind": "summary"`.
4. **Disponibilidade das métricas:** inspecionar `valid_samples_by_metric`, `availability_by_metric` e `effective_coverage_by_metric` no manifesto e no `summary` do JSONL (conferindo se métricas de CPU/RAM/GPU/disco/vídeo tiveram valores válidos numéricos e se qualquer campo não suportado pelo driver aparece como `0` / `0.0` ou `null`, nunca zero substituto nas amostras).
5. **Cobertura temporal dos registros:** conferir `expected_samples` (próximo de 60 para intervalo de 1 s), `attempted_samples`, `written_samples` (`samples`), `missed` e `temporal_coverage` (`coverage = written_samples / expected_samples`), lembrando que `status == "complete"` indica conclusão da escrita dos registros e não disponibilidade integral de todas as métricas.
6. **Coerência entre manifesto e JSONL:** conferir se `manifest.monitoring.resources` coincide exatamente com os campos equivalentes da linha `"kind": "summary"` de `resources.jsonl`, se o número de linhas `"kind": "sample"` com `trigger == "tick"` coincide com `written_samples` e se `final_samples` coincide com a presença da linha `trigger == "final"`.
7. **Diagnósticos de indisponibilidade:** inspecionar `header.gpu_fields`, `header.gpu_unsupported_fields`, `header.gpu_unavailable`, `header.host_unavailable`, `summary.errors_by_source`, `summary.collector_errors`, `unavailable`/`errors` nas amostras, `monitoring.storage_guard` (`status`, `degraded`, `failed_checks`, `min_free_bytes_observed`, `trigger`, `last_error`), `monitoring.budget` (`final_video_bytes`, `exceeded`) e `data/sessions/<UUID>/ffmpeg.log`.
8. **Estado final da sessão e ausência de órfãos:** conferir `state == "completed"`, `recording.stop_reason` (`"duration"` em execução normal, código CLI `0`; ou `"storage"`/`"guard_unavailable"`, código CLI `3`), `returncode`, `forced == false`, `stop_requested`, `shutdown_seconds` (`null` em término por duração), `experimental_evaluation == "not_evaluated"` e confirmar via `ps -ef | grep -E 'ffmpeg|nvidia-smi'` que não restaram subprocessos órfãos.

**Observação:** o agente **não executou** este procedimento; resultados futuros deverão ser relatados pelo operador e registrados sob a categoria "evidência fornecida pelo usuário, não reproduzida pelo agente".

### Verificações desta consolidação (observado pelo agente)

- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider` → **372 aprovados, 0 reprovados, 0 ignorados, 2,17 s**; `git diff --check fe3f13b` → saída 0; conferência de links locais e espaços finais nos oito documentos sem apontamentos.
- Conferência SHA-256 antes/depois confirmou que **zero** arquivos de código (`src/neuropilot_local/*.py`), testes (`tests/*.py`), relatórios (`docs/I1_REVIEW_FIXES.md`, `docs/I2_REVIEW_FIXES.md`, `docs/I3_REVIEW_FIXES.md`) ou artefatos protegidos foram modificados nesta consolidação.
- Nenhuma dependência instalada, nenhum acesso a hardware/sensores/vídeos privados, nenhum commit criado e I4 não iniciado.

## 2026-12-10 — I3.1: correções da auditoria independente do I3 (histórico)

### Autorização, papel e base

Após a auditoria independente do I3 emitir parecer **`APPROVED WITH MINOR CHANGES`** (0 CRITICAL, 0 HIGH, 3 MEDIUM e 5 LOW), o usuário autorizou o Antigravity a assumir temporariamente o papel de implementador exclusivamente para o **I3.1** (achados `I3-01` a `I3-08`), preservando o relatório da auditoria em [I3_REVIEW_FIXES.md](I3_REVIEW_FIXES.md). Base: commit `fe3f13b` com as alterações não commitadas do I3 preservadas. Não autorizados: validação em hardware real (`nvidia-smi`, `psutil` real, X11, GPU), captura, acesso a vídeos/configurações privadas, instalação de dependências, commits, recuperação explícita ou I4.

### Ciclo RED → GREEN → REFACTOR (observado pelo agente)

Comando da suíte: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider`.

- **Baseline:** **347 aprovados, 0 reprovados, 0 ignorados, 1,96 s** (259 anteriores ao I3 + 88 do I3).
- **RED (25 casos novos adicionados a `tests/test_resources.py` e `tests/test_monitoring_lifecycle.py` antes de alterar o runtime):** **17 reprovados, 355 aprovados, 2,56 s**. Os 17 reprovados comprovaram os oito achados (`I3-01`: 5, `I3-02`: 1, `I3-03`: 2, `I3-04`: 1, `I3-05`: 1, `I3-06`: 2, `I3-07`: 1, `I3-08`: 4); os outros 8 casos novos (invariantes de validação v3) já levantavam `ValidationError` por chaves ainda desconhecidas antes da extensão do esquema.
- **GREEN inicial:** **371 aprovados, 1 reprovado, 2,27 s**. A única falha foi em `test_v3_transitions_and_final_immutability`, que incrementava apenas `samples += 1` sem ajustar `written_samples`/`attempted_samples`, sendo bloqueado pela nova invariante de esquema antes da checagem de imutabilidade em `SessionStorage.write_manifest`; o teste foi atualizado para manter o documento modificado válido no esquema (atualizando os três contadores juntos) e continuar exercitando a imutabilidade final. Em `test_monitor_schedule_header_samples_summary`, a asserção de dicionário exato foi ampliada para validar os novos campos de qualidade de telemetria.
- **REFACTOR / verificação final:** adicionada checagem simétrica em `manifest.py` exigindo fração não nula quando o denominador (`expected_samples` ou `written_samples`) é positivo. Suíte completa executada **3 vezes consecutivas** com `-W error`: **372 aprovados, 0 reprovados, 0 ignorados** (2,15 s; 2,17 s; 2,20 s).

### Achados tratados (I3-01 a I3-08)

| ID | Gravidade | Correção aplicada | Regressões |
| --- | --- | --- | --- |
| I3-01 | MEDIUM | `resources.py`: verificar `thread.ident is not None` antes de `join()` em `GpuStream.stop`, `ResourceMonitor.stop` e `StorageGuard.stop` | Falha em `Thread.start()` nos 3 componentes + `SessionManager.record()` com parada normal e `SIGKILL` não confirmado (5) |
| I3-02 | MEDIUM | `resources.py`: contabilizar `attempted_samples`, `written_samples` (`samples`) e `written_records` separadamente; 0 amostras escritas com erro de escrita → `status="failed"` e `written_samples=0` | Falha de escrita logo após cabeçalho (1) |
| I3-03 | MEDIUM | `resources.py` e `manifest.py`: distinguir explicitamente `expected_samples`, `attempted_samples`, `written_samples`, `missed`, `valid_samples_by_metric`, `temporal_coverage`, `availability_by_metric`, `effective_coverage_by_metric`; denominadores zero → `null`; cabeçalho/docs separam escrita bem-sucedida de durabilidade contra perda de energia; `experimental_evaluation` mantido como `not_evaluated` | Cobertura temporal vs disponibilidade vs efetiva, denominadores zero, `psutil` ausente e 8 invariantes v3 no manifesto (10) |
| I3-04 | LOW | `resources.py`: `StorageGuard._run()` atualiza `failed_checks += 1` e `last_error` sob `self._lock` (e `status` sincronizado em `start`/`stop`), mantendo `degraded=true` | Exceção na thread da guarda (1) |
| I3-05 | LOW | `session.py`: `_finalize()` lê `trigger` do snapshot congelado em `data["monitoring"]["storage_guard"]["trigger"]` | Mutação tardia do atributo vivo após `_stop_monitoring()` (1) |
| I3-06 | LOW | `cli.py` e `README.md`: código 3 informa `"critérios experimentais permanecem não avaliados (parada antecipada)"`; seção I2 do `README.md` reconciliada com I3 (v3 e código 3) | Mensagem e código 3 para `storage` e `guard_unavailable` (2) |
| I3-07 | LOW | `tests/test_monitoring_lifecycle.py`: `forbid_real_sensors` bloqueia `mss`/`mss.exception` com `AssertionError` e bloqueia `shutil.which` | Chamada direta a `monitor_geometry` e `shutil.which` (1) |
| I3-08 | LOW | `manifest.py` e `resources.py`: `budget.exceeded` exige `type(...) is bool`; `HostCollector._tree` classifica `AccessDenied` como `access_denied` (distinto de `process_gone`) | `budget.exceeded` com `0`/`1` e `AccessDenied` em `ffmpeg`/`smi` (4) |

### Verificações

- `git diff --exit-code fe3f13b -- requirements.txt .gitignore pytest.ini configs/i1.example.json tests/conftest.py tests/test_cli.py tests/test_config.py tests/test_storage.py tests/test_hardening.py tests/test_r01.py tests/test_recording.py docs/I1_REVIEW_FIXES.md docs/I2_REVIEW_FIXES.md src/neuropilot_local/config.py src/neuropilot_local/errors.py src/neuropilot_local/json_io.py src/neuropilot_local/paths.py` → saída 0.
- `tests/output/test_nvenc.mp4` preservado com `25.328.802` bytes; `src/controller/` e `src/dataset/` vazios.
- `git diff --check fe3f13b`, espaços finais nos arquivos não rastreados e links locais dos documentos conferidos sem apontamentos.

### Limitações

Validação exclusivamente sintética: nenhuma consulta real ao `nvidia-smi`, `psutil`, disco real fora de `tmp_path`, X11 ou NVENC. `written_samples` indica escrita e `flush` sem erro de E/S no processo (com `fsync` do arquivo no fechamento, D7), não garantia absoluta de durabilidade contra perda de energia ou `fsync` do diretório. `experimental_evaluation` permanece `"not_evaluated"`. Sem instalação, commit, recuperação explícita ou I4; aguarda revisão e aprovação humana.

## 2026-12-10 — I3: monitoramento de recursos, proteção de armazenamento e resiliência (histórico pré-I3.1)

### Autorização e base

Base: `fe3f13b` (encerramento de I2/I2.1), igual a `origin/main`, árvore limpa. O usuário aprovou o plano técnico do I3 com as decisões D1–D10: D1 psutil; D2 `nvidia-smi -lms` contínuo, com encerramento previsível e métricas desatualizadas identificadas; D2b várias GPUs; D3 manifesto v3 compatível com v1/v2; D4 parada protetiva como `completed` mantendo integridade, motivo e critérios experimentais separados; D5 recusa sem sessão; D6 corrigir A e B, recuperação explícita como sub-incremento separado; D7 `fsync` no fechamento; D8 revisado (comportamento conservador e testável para guarda indisponível); D9 orçamento excedido registrado; D10 validação real condicionada a autorização posterior. A mensagem de autorização chegou truncada após "A cobertura deve"; o trecho legível foi seguido, com cobertura guiada por requisitos e riscos.

Não houve captura, execução de `nvidia-smi`, leitura real de psutil/sensores, acesso a vídeos, rede, instalação ou commit. psutil 7.2.2 já estava fixado em `requirements.txt` e instalado no ambiente virtual; o agente apenas consultou a versão.

### Decisões de implementação do agente (para revisão)

- **D8 concretizado:** a guarda verifica a cada 0,5 s; medição indisponível por ≥ 5 s contínuos para a gravação com motivo `guard_unavailable`; exceção na thread da guarda também para; falhas transitórias ficam como `degraded=true` com contagem, maior intervalo sem medição e último erro. Preflight sem medição recusa a gravação.
- **Código de saída 3** na CLI para vídeo íntegro encerrado pela proteção de armazenamento (`storage`/`guard_unavailable`), distinto de 0 (normal) e 1 (falha).
- **Compatibilidade:** `SessionManager` sem `monitoring` mantém o contrato v2 de I2 (os 259 testes anteriores dependem dele); a CLI `record` sempre passa `MonitoringDeps()` e grava v3.
- A guarda roda em thread própria e envia um único SIGINT ao FFmpeg via `request_graceful_stop`; a espera única do I2 (duração + 10 s) foi mantida. O gatilho é gravado antes do sinal, para que a causa nunca apareça depois do efeito.

### Ciclo RED → GREEN → REFACTOR (observado pelo agente)

Comando: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -p no:cacheprovider`.

- Baseline: **259 aprovados, 0 reprovados, 0 ignorados, 1,24 s**.
- Um rascunho de `resources.py` foi escrito antes dos testes. Para obter RED válido, os testes foram executados (1) com o módulo retirado da árvore: **2 erros de coleta**, 259 anteriores aprovados; (2) com o módulo presente e sessão/manifesto/recorder/CLI ainda inalterados: **47 reprovados, 299 aprovados** (346 coletados). Das 47, 40 eram do ciclo de vida ainda não implementado e 7 revelaram um defeito real no rascunho: `GpuStream.sample` lançava `KeyError` para campo não consultado (corrigido para `not_queried`).
- Defeitos encontrados durante o GREEN: registro v3 `created` reprovado pela própria validação (novos campos com valor desde a criação); uma substituição falha aninhou a verificação de versões FFmpeg/FFprobe apenas no ramo v3, detectado por inspeção antes de rodar os testes e corrigido. Ajustes de testes novos: `stdout` falso do nvidia-smi passou a `io.StringIO`, teste de transição isolado com `preflight_free_bytes`, leitura de `schema_version` pelo manifesto (o catálogo não o expõe), teste de falha transitória simplificado.
- GREEN: **346 aprovados**. Com `-W error`, 15 de 15 rodadas falharam em um caso: a thread de monitor travada vazava o descritor do `resources.jsonl` (`ResourceWarning`). Corrigido: a thread abandonada fecha o arquivo ao terminar, coordenada por lock e marca de término.
- REFACTOR: início parcial do monitor passou a fechar JSONL e nvidia-smi (com teste); mensagem de recuperação atualizada; versão 0.3.0. Sem linter disponível no ambiente; verificação de imports sem uso por AST.
- Final: **347 aprovados, 0 reprovados, 0 ignorados, ~2,0 s**; suíte completa 5 vezes com `-W error` sem falhas; arquivos novos 10 + 15 vezes com `-W error` sem falhas.

### Testes novos (88)

`tests/test_resources.py` (47) e `tests/test_monitoring_lifecycle.py` (41). Cobrem: limiar de espaço no preflight; planejamento de campos do nvidia-smi e motivos de indisponibilidade; conversão de valores (`[N/A]`, `[Not Supported]`, MiB → bytes, inválidos); várias GPUs, campos não suportados, dados desatualizados e fonte encerrada; ciclo limitado do nvidia-smi (TERM, KILL, não confirmado); denominadores de CPU, processo novo (`warming_up`) e encerrado (`process_gone`); escrita JSONL sem sobrescrita, sem seguir link e com falha persistente; agendamento sem deriva, ticks perdidos e cobertura; falhas de coletor como `null`; thread travada (`incomplete`, sem resumo, sem vazamento); guarda (normal, reserva, transitória, persistente, sem medição desde o início, pedido recusado, exceção, thread sem resposta); gravação monitorada v3; parada por reserva e por guarda indisponível; orçamento excedido; falha da telemetria sem efeito na gravação; spawn falho; Ctrl+C e SIGKILL não confirmado em v3; validação v3 contra sucesso falso (12 variações); v2 rejeitando campos v3; catálogo v1/v2/v3 sem migração; transições/imutabilidade v3; pendências A e B em v2 e v3; pedido protetivo único; códigos 0/1/3/130 e avisos da CLI. Barreiras autouse dos novos arquivos bloqueiam psutil, `shutil.disk_usage`, MSS e consultas de PATH reais; subprocessos e rede continuam bloqueados pelo `conftest.py`.

### Pendências A, B e C

- **A — corrigida:** `SignalDeferral` adia SIGINT/SIGTERM da primeira tentativa de parada até a escrita final; sinal durante inspeção ou escrita final não aborta nem deixa `stopping`. A CLI informa sinal adiado; a mensagem do código 130 não alega mais interrupção da finalização.
- **B — corrigida:** escritas de estado ocorrem com sinais adiados; sinal durante a escrita de `recording` vira parada `user`; `KeyboardInterrupt` fora da espera também é classificado como `user`.
- **C — corrigida no v3:** `shutdown_seconds` mede do primeiro pedido de parada até a saída observada e é `null` quando o FFmpeg terminou sozinho (`stop_requested=false`). O v2 mantém a semântica anterior. A medição real do CA-07 continua pendência experimental.
- **Recuperação explícita** de sessões presas (por exemplo SIGKILL do próprio NeuroPilot): não implementada; sub-incremento separado.

### Verificações

- SHA-256 inicial × final idêntico para `requirements.txt`, `.gitignore`, `pytest.ini`, `configs/i1.example.json`, `tests/output/test_nvenc.mp4`, os sete arquivos de teste anteriores (incluindo `tests/conftest.py` e `tests/test_recording.py`) e os dois relatórios de revisão.
- `git diff --check` → saída 0; arquivos novos sem espaços finais.

### Limitações e validação pendente

Validação exclusivamente sintética. Não se sabe ainda quais campos o `nvidia-smi` deste driver oferece (`utilization.encoder` e estatísticas do encoder podem não existir), nem o overhead real do monitor, a cobertura real de amostragem ou o tempo real de parada. `disk_usage` bloqueante numa montagem travada deixaria a guarda sem resposta. Métricas globais incluem o simulador; RSS somado pode contar memória compartilhada mais de uma vez; memória de GPU por processo não é coletada. A observação LOW sobre a barreira global do MSS permanece futura (os novos arquivos de teste têm barreira própria). Próximos passos dependem de autorização: auditoria independente do I3; consulta única ao `nvidia-smi --help-query-gpu`; gravação curta real monitorada; recuperação explícita como sub-incremento. I4 não iniciado; nenhum commit.

## 2026-12-10 — Encerramento formal de I2 e I2.1

### Parecer e autorização (fornecidos pelo usuário)

O usuário informou que a auditoria independente do Antigravity sobre o I2.1 emitiu parecer **`APPROVED`**, sem pendências bloqueadoras, e autorizou o encerramento formal de I2 e I2.1. Evidências relatadas da auditoria: 259 testes aprovados, zero falhas, zero ignorados, zero avisos de depreciação; seis achados originais (I2-01 a I2-06) resolvidos; 228 testes anteriores preservados; nenhuma dependência adicional; restrições permanentes preservadas. O texto integral do parecer não foi adicionado ao repositório; esses dados são evidência do usuário, distinta das verificações do agente abaixo.

Autorização desta etapa: somente documentação (AGENTS, README, ROADMAP, este registro e REQUIREMENTS para consistência), suíte completa e `git diff --check`. Código-fonte, testes, manifestos experimentais, vídeos e `docs/ARCHITECTURE.md` não foram alterados. O commit fica a cargo do operador humano.

### Estado após o encerramento

- **I2 e I2.1: concluídos.** O README, o ROADMAP, o AGENTS e o REQUIREMENTS refletem o parecer `APPROVED`.
- **Próximo incremento previsto: I3** (recursos e resistência). **Implementação não autorizada**; exige autorização específica.
- Restrições permanentes do MVP inalteradas.

### Pendências não bloqueadoras preservadas

- **A, B e C** do I2.1, descritas na entrada seguinte, continuam sem implementação: sinal repetido após `stop()` podendo deixar `stopping`; Ctrl+C na escrita do manifesto classificado como `error`; `shutdown_seconds` ≈ 0 no término por duração.
- **Observação LOW da auditoria — barreira sintética do MSS (melhoria futura, não implementada):** a substituição do módulo `mss` real é uma fixture autouse restrita a `tests/test_recording.py`; a barreira global de `tests/conftest.py` cobre subprocessos e sockets, mas não chamadas Xlib via ctypes. Uma consolidação futura dessa barreira exige autorização própria. O detalhamento textual da observação não foi fornecido ao agente; o registro se limita a esse contexto conhecido.
- **Revalidação experimental após I2.1:** a captura real de 30 s (evidência fornecida pelo usuário, não reproduzida pelo agente) antecede as correções I2.1, que alteraram o ciclo de gravação (transições, diagnóstico, parada e CLI). Recomenda-se nova captura curta autorizada antes de experimentos longos. A meta de 600 s, CA-01 a CA-09 e o tempo isolado de parada continuam não validados.

### Verificações do agente

- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning` → **259 aprovados, 0 reprovados, 0 ignorados, 1,24 s**.
- `git diff --check` → saída 0.
- SHA-256 antes/depois idêntico para `src/neuropilot_local/*.py`, `tests/*.py`, `docs/I1_REVIEW_FIXES.md`, `docs/I2_REVIEW_FIXES.md`, `configs/i1.example.json`, `requirements.txt`, `.gitignore`, `pytest.ini` e `tests/output/test_nvenc.mp4`.
- Nenhuma captura, instalação, adição ao índice ou commit.

## 2026-12-10 — I2.1: correções da auditoria independente do I2 (histórico)

### Autorização, responsável e base

A implementação passou temporariamente do Codex ao Claude Code; a auditoria independente continua com o Antigravity. O usuário aprovou o plano e autorizou exclusivamente o I2.1: achados I2-01 a I2-06 de `docs/I2_REVIEW_FIXES.md` (parecer `CHANGES REQUIRED`, 1 HIGH, 3 MEDIUM, 2 LOW), com RED → GREEN → REFACTOR, preservação dos 228 testes, registro das pendências A, B e C sem implementá-las e preservação do relatório. Não autorizados: capturas, acesso a vídeos privados/dispositivos, instalação, commits, I3.

Base: HEAD `dcb6795` com as alterações I2 do Codex não commitadas, preservadas. O relatório foi lido integralmente e permanece intacto e não rastreado. As linhas citadas para `session.py`/`recorder.py` coincidiam com o código; as de README/ROADMAP/LOG eram anteriores à consolidação da captura real, que já havia registrado parte do I2-04.

### Reprodução e etapas observadas pelo agente

Comando da suíte: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -p no:cacheprovider`.

- I2-01 reproduzido antes das alterações por script sintético fora do repositório (processo simulado, diretório temporário): falha ao persistir `recording` + SIGKILL não confirmado → `ValidationError: manifesto: transição de estado inválida`, manifesto em disco `created` e segunda gravação **não bloqueada**.
- Baseline: **228 aprovados, 0 reprovados, 0 ignorados, 0,74 s**.
- RED (31 casos novos ao final de `tests/test_recording.py`, sem alterar runtime): **21 reprovados, 238 aprovados, 1,23 s**. Os 21 cobrem I2-01 (4), I2-02 (2), I2-03 (12), I2-05 (1) e I2-06 (2: `--duration 86401` anunciava autorização; spawn falho referenciava vídeo inexistente). Os outros 10 novos já passavam: comportamento correto ainda sem cobertura (durações 0/-5/nan, códigos 130 e 1, liberação do lock, referência de vídeo após spawn, ausência de aviso sem divergência).
- GREEN inicial: **257 aprovados, 2 reprovados**. Os dois eram defeito do próprio teste novo: `monkeypatch.undo()` removeu também os fakes da fixture e a segunda chamada usou o MSS real, que tentou abrir o display sintético `:99`, inexistente; a conexão falhou sem captura de pixels. A barreira de sockets não cobre Xlib via ctypes. O `undo()` foi removido e uma fixture autouse em `tests/test_recording.py` passou a substituir o módulo `mss` por stub que falha, sem alterar `tests/conftest.py`.
- GREEN/REFACTOR final: **259 aprovados, 0 reprovados, 0 ignorados, 1,22 s**, também com `-W error::DeprecationWarning`. Refatoração limitada à revisão do diff; sem mudanças estruturais.

### Achados e correções

| ID | Gravidade | Correção | Regressões |
| --- | --- | --- | --- |
| I2-01 | HIGH | `storage.py`: `created → interrupted` permitido | Falha de escrita ou de `Thread.start()` pós-spawn × parada escalonada/SIGKILL não confirmado: `interrupted` persistido; não confirmado bloqueia o próximo `record()` (4) |
| I2-02 | MEDIUM | `recorder.py`: `threading.Lock` em `_drain()` e na cópia de `diagnostic()` | Drenagem e leitura aguardam o lock (2) |
| I2-03 | MEDIUM | `display_divergence()` com `:N` ≡ `:N.0`; erro MSS nomeia display consultado e divergência; CLI avisa em stderr antes da autorização; sem fallback | Tabela de equivalências (8), erro MSS sem consultar `$DISPLAY` (3), aviso CLI preservando display configurado (3) |
| I2-04 | MEDIUM | Rótulo "Evidência fornecida pelo usuário, não reproduzida pelo agente" em README, ROADMAP, REQUIREMENTS e neste registro; REQUIREMENTS "Estado de I2" e título em ARCHITECTURE atualizados | Revisão documental |
| I2-05 | LOW | `recorder.py`: erro de SIGKILL não confirmado memorizado e relançado | Segunda chamada sem novos sinais/esperas (1) |
| I2-06 | LOW | CLI valida limites antes da mensagem; `video` só referenciado após existir processo filho | Duração inválida (4), códigos 130/1 (2), lock liberado após exceção (2), spawn falho e filho criado (2) |

Os 31 casos novos são: I2-01 (4), I2-02 (2), I2-03 (14), I2-05 (1) e I2-06 (10). `manifest.py` e o contrato v2 não foram alterados.

### Evidência fornecida pelo usuário, não reproduzida pelo agente

A captura real de 30 s registrada na entrada seguinte permanece com proveniência do operador. O I2.1 não executou captura, não leu vídeos, manifestos experimentais ou `configs/local/record.json`, e não usou GPU/NVENC. Nenhum resultado de 600 s, recursos, timestamps, duplicações ou tempo isolado de parada é declarado.

### Pendências registradas sem implementação (observações do agente)

- **A — sinal repetido após `stop()`:** handlers restaurados após a parada; Ctrl+C/SIGTERM durante gravação do log, inspeção FFprobe (até 10 s), `recorder.close()` ou escrita final pode deixar o manifesto em `stopping`. O fallback é seguro (bloqueia a raiz, não permite concorrência), mas não há recuperação em I2, e a mensagem do código 130 ("cancelada antes da gravação ou durante finalização") é imprecisa.
- **B — classificação do motivo:** Ctrl+C durante a escrita do manifesto `recording`/`stopping` é registrado como `stop_reason=error`, não `user`.
- **C — semântica de `shutdown_seconds`:** quando o FFmpeg termina pela duração, `stop()` encontra o processo já encerrado e mede ≈ 0 s; o campo não representa o tempo de encerramento do CA-07.

### Verificações

- `git diff --exit-code dcb6795 -- requirements.txt .gitignore pytest.ini configs/i1.example.json tests/conftest.py tests/test_cli.py tests/test_config.py tests/test_storage.py tests/test_hardening.py tests/test_r01.py` → saída 0.
- SHA-256 inicial × final idêntico para esses arquivos, `tests/output/test_nvenc.mp4`, `docs/I1_REVIEW_FIXES.md`, `docs/I2_REVIEW_FIXES.md` e `src/neuropilot_local/manifest.py`. As 452 linhas originais de `tests/test_recording.py` permanecem byte a byte; os 31 casos foram acrescentados ao final. `src/controller/` e `src/dataset/` continuam vazios.
- `git diff --check` e `git diff --check dcb6795` → saída 0.

### Limitações

Validação exclusivamente sintética: X11, NVENC e o comportamento real das correções durante captura não foram reexercitados. O aviso de display compara texto normalizado e não prova qual servidor X11 está ativo. O lock do diagnóstico não altera o limite de 64 KiB nem o join de 0,25 s. Permanecem as limitações do I2 (lock por raiz, sem recuperação, TOCTOU/hard links, durabilidade) e as pendências A–C. Sem instalação, commit ou início de I3; aguardar a auditoria independente do Antigravity e a aprovação humana.

## 2026-12-10 — Consolidação da primeira captura real do I2 (histórico)

### Escopo, proveniência e preservação

O operador humano informou execução bem-sucedida da primeira captura real e autorizou somente consolidar evidências em README, ROADMAP e neste registro, executar a suíte completa e `git diff --check`. Nenhuma captura adicional, inspeção de vídeo, alteração de fonte/configuração/manifesto, instalação, commit ou avanço a I3 foi autorizado nesta etapa. As alterações de implementação I2 já presentes na árvore foram preservadas.

As informações experimentais abaixo foram fornecidas pelo operador e não reproduzidas pelo agente. O agente não acessou vídeos, manifesto experimental ou conteúdo da configuração local. A decodificação externa e as observações visuais são relatadas, não inspeções próprias. A contagem e o tamanho foram usados apenas em cálculos aritméticos explícitos, separados da interpretação.

### Ambiente e ajustes informados pelo operador

Data da captura: **10/12/2026**. Sessão **049240bd-42d3-4ec2-8378-1224f3e2d6b1**, manifesto schema v2, NeuroPilot 0.2.0, Python 3.12.3, MSS 10.2.0, FFmpeg/FFprobe 6.1.1, NVIDIA RTX 4060 8 GB. Monitor DP-2 e região global (1920,0,1920,1080). Encoder configurado `h264_nvenc`, preset p4, CQ 23, 60 FPS nominais; codec observado pelo operador: H.264.

O exemplo original apontava para display `:0`; testes explícitos do operador com MSS falharam em `:0` e tiveram sucesso em `:1`, display ativo naquela sessão X11. Foi criada configuração completa privada em `configs/local/record.json`, com `display=:1` e `sessions_root=../../data/sessions`. Esse caminho é relativo ao diretório do JSON (`configs/local/`) e chega a `data/sessions/` na raiz do projeto. O exemplo situado em `configs/` usa `../data/sessions`; a profundidade do arquivo explica a diferença. A captura funcionou após esses ajustes, sem alteração de código-fonte pelo operador.

Proteção relatada pelo operador e reconfirmada pelo agente: `git check-ignore -v configs/local/record.json` retornou `.gitignore:66:/configs/local/`. Essa consulta verifica a regra de versionamento, sem ler o conteúdo privado. A configuração local e o exemplo versionado não foram modificados nesta consolidação.

### Resultados quantitativos fornecidos

| Medida ou campo | Valor informado | Proveniência/observação |
| --- | --- | --- |
| Duração solicitada / vídeo | 30 s / 30 s | Relato do operador |
| Tempo total da operação | 30,382924 s | Não é tempo isolado de encerramento; `shutdown_seconds` não foi fornecido nesta consolidação |
| Resolução | 1920 × 1080 | Relato do operador |
| Frames contabilizados por FFprobe | 1785 | Método detalhado e PTS por frame não fornecidos; contagem não reinspecionada pelo agente |
| Tamanho | 74.586.272 bytes | Relato do operador |
| Estado / motivo | `completed` / `duration` | Relato do operador sobre manifesto v2 |
| Returncode / forced | 0 / false | Relato do operador |
| Diagnóstico FFmpeg | 0 bytes | Arquivo vazio segundo o operador; não foi lido pelo agente |
| Decode integral externo por CPU | Retorno 0, sem erros reportados | Validação externa realizada pelo operador |
| `decode_checked` no manifesto original | false | Inspeção interna continua básica; manifesto não foi corrigido retroativamente |
| Testes anteriores informados | 228 aprovados, zero falhas e ignorados | Resultado histórico fornecido, distinto da reexecução desta etapa |

### Métricas calculadas a partir desses valores

O agente conferiu aritmeticamente, sem acessar artefatos: contagem nominal = 30 × 60 = **1800 frames**; diferença nominal = 1800 − 1785 = **15 frames**; taxa média estimada = 1785 / 30 = **59,50 FPS**; desvio da contagem = 15 / 1800 × 100 = **0,833333…%** (0,8333% arredondado). Bitrate médio estimado do arquivo = 74.586.272 × 8 / 30 / 1.000.000 = **19,8896725… Mbps**, aproximadamente **19,89 Mbps**, incluindo overhead de contêiner.

Esses cálculos não demonstram perda de 15 observações nem ausência de frames duplicados. Sem examinar timestamps e mecanismos de contagem/captura, a causa da diferença permanece indeterminada. A proximidade com limites numéricos propostos não aprova integralmente CA-03. Tempo total não é convertido em latência de parada ou em garantia de CA-07.

### Avaliações qualitativas do operador

O monitor autorizado foi registrado corretamente. Os primeiros 5 a 10 s mostraram a tela de entrada do jogo; o restante apresentou qualidade visual satisfatória. A reprodução foi percebida como equivalente à experiência original e não houve queda perceptível de qualidade durante execução simultânea do simulador e gravador. São avaliações humanas, não medições de CPU/GPU/RAM, FPS do simulador ou latência. Não se afirma ausência de impacto computacional. A presença da tela de entrada limita também a interpretação do trecho como carga contínua de pilotagem.

### Situação de I2, melhorias futuras e limites

A evidência humana agora sustenta captura real de 30 s, região correta, H.264 com encoder NVENC configurado, finalização normal e decode externo bem-sucedido no ambiente relatado. Ela supera a pendência histórica de executar a primeira captura, sem transformar as integrações sintéticas anteriores em captura real do agente. **I2 aguarda aprovação humana para encerramento definitivo**; o limiar de parada isolada não foi medido nos dados fornecidos.

Melhorias futuras apenas documentadas: resolver display dinamicamente com origem/precedência explícita (avaliando `DISPLAY`, por exemplo) e tornar diagnósticos MSS mais informativos, distinguindo conexão de geometria e indicando o display solicitado. Não implementar ou trocar silenciosamente display/monitor nesta etapa.

Permanecem pendentes o experimento de 600 s, métricas instrumentais de recursos, caracterização temporal/duplicações, repetibilidade e os demais critérios completos CA-01 a CA-09. O decode externo não altera o escopo da inspeção interna nem justifica reescrever o manifesto. I3 não foi iniciado, e a consolidação não concede autorização para novas funcionalidades ou capturas.

### Verificações desta consolidação

- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -p no:cacheprovider` → **228 aprovados, 0 reprovados, 0 ignorados, 0,81 s** nesta etapa. Foram usados os testes sintéticos existentes, sem novas capturas ou acesso aos vídeos do operador.
- `git diff --check` → saída 0, sem apontamentos. Referências locais e ausência de espaços finais nos três documentos também foram conferidas diretamente.
- Comparação SHA-256 com snapshot do início da consolidação confirmou mudanças apenas em `README.md`, `ROADMAP.md` e `docs/DEVELOPMENT_LOG.md`; nenhum arquivo-fonte, teste, dependência, exemplo ou outro documento foi alterado nesta etapa. A configuração local e os artefatos experimentais não foram abertos. Nenhum arquivo foi adicionado ao índice e nenhum commit foi criado.

## 2026-12-10 — I2: gravação mínima (histórico anterior à captura do operador)

### Autorização, base e escopo

Após commit/push de I1.1/R-01 em `dcb6795` (`dcb67952fbfb91909b5affc132799da31fcb4132`), o usuário autorizou avançar ao I2. A árvore estava limpa e sincronizada na inspeção inicial. Consultados os seis documentos e código/testes existentes. Escopo: Video Recorder, Session Manager, CLI de gravação e inspeção básica por FFprobe; nenhuma instalação, mudança de sistema, serviço externo, captura de eventos de controle, atuação ou treinamento. I3 e posteriores não autorizados.

Foi solicitada confirmação para captura real de 30 s em DP-2/MSS 1, 1920 × 1080, origem global (1920,0), sem áudio. Não houve resposta até esta entrega. Por isso nenhuma captura real foi executada e não se declara conclusão experimental de I2. A implementação e as demais validações independentes foram concluídas enquanto se aguarda essa decisão.

### Decisões e entregas implementadas

- Aplicação local 0.2.0, sem novas dependências. Novos `recorder.py`, `session.py` e `tests/test_recording.py`; extensão de manifesto, storage, CLI e documentação.
- `create` e documentos v1 preservados. Novas gravações usam schema v2 com estado e objeto `recording`; sem migração implícita. Estados ativos sem resultados finais; `completed` exige saída normal, versões de ferramentas e inspeção básica válida; campos ausentes ficam nulos. Configuração/criação/início e registros finais v2 imutáveis.
- `record --config ... --duration 30 --confirm-capture` em primeiro plano. Ctrl+C/SIGTERM são solicitações de parada do subprocesso, não eventos coletados do simulador. Sem daemon/comando de sinalização por PID persistido.
- Preflight local: ferramentas/versões, presença de encoder listado e conferência de geometria do MSS já instalado, sem captura de pixels pelo MSS. Display restrito a X11 local; limites de integração documentados, sem alterar validação de configuração administrativa.
- FFmpeg recebe lista argv, sem shell/stdin interativo, origem global explícita, H.264 NVENC p4/CQ 23 inicial, sem áudio, cursor X11 desativado, `-n` e saída MKV preservada. Não há fallback para CPU no produto ou remux nesta fase. CPU/libx264 foi usado exclusivamente nas integrações sintéticas abaixo.
- Lock advisory Linux por raiz impede gravadores simultâneos nessa raiz. Catálogo ativo/incompleto ou encerramento não confirmado bloqueia nova gravação, sem reparo automático. Raízes distintas não compartilham lock.
- Subprocesso em sessão própria, diagnóstico stderr drenado por thread com cauda de 64 KiB. Encerramento idempotente INT→TERM→KILL com esperas 5/3/1,5 s. Repetição de sinais é ignorada no proprietário principal durante stop, restaurando handlers depois. Escalonamento/watchdog/erro não gera sucesso falso; falha de persistência não dispensa tentativa única de parar o filho.
- Tempos UTC e intervalos monotônicos separados; `shutdown_seconds` refere-se a término confirmado e fica nulo se ausente. `elapsed_seconds` mede intervalo observado da tentativa de gravação, sem afirmar duração exata dos frames ou término de filho não confirmado.
- Inspeção básica exige arquivo não vazio, stream H.264 único, dimensões corretas, duração positiva finita e FFprobe sem erros. `decode_checked=false` é explícito: decode completo, FPS efetivo e Quality Analyzer não foram incorporados antecipadamente. Manifesto de resultado sai em stdout; falhas retornam 1, cancelamento fora do ciclo de captura 130, sintaxe 2.

### Testes automatizados observados

Comando: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -p no:cacheprovider`.

- Baseline: **174 aprovados, 0 reprovados, 0 ignorados, 0,37 s**.
- Primeira rodada nova: 217 aprovados e uma falha na fixture de preflight, que simulava cabeçalho FFmpeg para FFprobe. A fixture foi corrigida para testar ausência de NVENC com versões válidas; nenhum teste anterior foi removido ou enfraquecido.
- Após correção da fixture: 218 aprovados; ampliações de falhas relevantes chegaram a 226 aprovados.
- Suíte final: **228 aprovados, 0 reprovados, 0 ignorados, 0,69 s**. Os 174 anteriores permanecem intactos e foram adicionados 54 casos.

Cobertura nova: argv/região/limites; ferramentas ausentes e erros/timeout; geometria divergente; compatibilidade v1/v2; transições inválidas e imutabilidade; sucesso e falha do filho; Ctrl+C, watchdog, sinais e stop idempotente; término não confirmado bloqueando novo gravador; falhas de spawn/thread/persistência inicial/final; diagnóstico limitado e Unicode inválido; exclusão por lock e rejeição de symlink; inspeção malformada, codec/dimensões/duração inválidos, arquivo ausente/vazio; CLI com confirmação obrigatória, duração e códigos de saída. Os testes usam diretórios temporários, subprocessos simulados e nenhuma tela/GPU/dispositivo/rede. A barreira autouse original contra processos/conexões reais foi preservada.

### Integrações locais reais, somente com dados sintéticos em CPU

1. `ffmpeg -hide_banner -version` e `ffprobe -hide_banner -version`: observado **6.1.1-3ubuntu5**. `preflight()` executado localmente confirmou cabeçalhos de versão e `h264_nvenc` listado. A listagem não prova disponibilidade da GPU ou captura real.
2. Script temporário via `PYTHONPATH=src neuropilot/bin/python`: FFmpeg gerou `lavfi testsrc2=size=1920x1080:rate=60`, duração 2 s, libx264/ultrafast, duas threads, MKV, sem áudio, em `TemporaryDirectory`. Comando retornou 0. `inspect_video` com FFprobe real retornou H.264/1920×1080/2,0 s; arquivo com **6.876.091 bytes**. FFmpeg com `-protocol_whitelist file -i <sintético> -map 0:v:0 -f null -` decodificou integralmente com saída 0. Nenhuma tela/GPU ou dado privado usado, e o diretório foi removido pelo contexto temporário.
3. Segunda integração usou `VideoRecorder` com a mesma fonte sintética, `-re`, libx264 e duração nominal 30 s, interrompida pelo script após espera de 0,5 s. `stop()` enviou SIGINT e retornou **255, forced=false, shutdown_seconds=0,03147943299700273**. FFprobe observou H.264/1080p/**0,984 s**; decode completo por CPU retornou 0. Uma segunda chamada a stop retornou o mesmo resultado. Isso valida processo/inspeção no ambiente, não captura X11, NVENC ou a meta temporal real.
4. `PYTHONPATH=src neuropilot/bin/python -m neuropilot_local record --help`: saída 0 e opções documentadas. O comando real de captura não foi executado. `git diff --exit-code HEAD -- requirements.txt .gitignore configs/i1.example.json tests/conftest.py tests/test_config.py tests/test_storage.py tests/test_cli.py tests/test_hardening.py tests/test_r01.py`: saída 0, confirmando preservação dos arquivos e testes anteriores.

### Critérios de saída e limitações reais

Atendidos no código e em simulação: gerenciamento de processo/estado, configuração explícita, seleção geométrica, finalização idempotente, falhas sem sucesso falso, catálogo compatível e inspeção básica. Integrações reais confirmaram inspeção e parada de fonte sintética em CPU, com decode completo desses arquivos. Não se reutilizaram gravações do usuário como fixtures.

Pendentes para aceitar integralmente I2: autorização e captura real de 30 s, confirmação visual da região, funcionamento de X11/NVENC no sandbox, decode do arquivo capturado e medição de encerramento nesse cenário. Também permanece futura a meta de 600 s com simulador; não há alegação de desempenho equivalente ao benchmark do usuário. RF-01/02/03/05/10 avançaram no recorte de I2, RF-07 somente na inspeção básica; requisitos/CA do MVP não foram declarados integralmente concluídos.

Limitações: Linux/X11, MSS e ferramentas já instaladas; encoder listado pode falhar na inicialização real; lock por raiz e não global; SIGKILL do proprietário, falha final de disco ou término não confirmado exigem revisão explícita futura. Esperas de stop são limitadas, mas não se garante reaping de processo irrecuperável no kernel; isso é marcado como interrupção, não sucesso. Mantêm-se limites de TOCTOU/hard links/durabilidade anteriores. Sem monitoramento de recursos/reserva dinâmica, recuperação, remux, relatórios completos, reprodução ou dashboard; pertencem a I3/I4/I5. Nenhum commit ou acesso externo ao sandbox nesta etapa.

## 2026-12-09 — I1.1 R-01: validação após normalização (histórico)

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

## Encerramento documental do I5b

**Decisão humana:** parecer independente **APPROVED** aceito, com 0 CRITICAL, 0 HIGH, 0 MEDIUM, 3 LOW e 2 INFORMATIONAL. I5b e CP-5H encerrados documentalmente na versão 0.5.0. O auditor reproduziu diretamente **1.530 testes**: Python **1.037/1.037**, frontend **480/480** e classificador **13/13**. O operador executou **32/32 Playwright** em Chrome, em 14,006 s, com artefatos inspecionados pelo auditor. O executável Chrome estava indisponível no sandbox da auditoria. **Total acumulado: 1.562 aprovações**, sem duplicação dos cenários axe-core. Typecheck, inspeção estática e reprodutibilidade de quatro artefatos foram verificados pelo auditor.

I5B-01 foi resolvido por reconciliação documental. I5B-02 e I5B-03 foram aceitos como dívidas técnicas e I5B-04/I5B-05 como limitações e premissas operacionais. Os históricos INCOMPLETE e FAILED permanecem preservados. O versionamento requer autorização específica e I6 permanece fora do escopo. [Decisão humana](I5B_AUTHORIZATION.md#decisão-humana--close-documental-do-i5b) · [Auditoria](I5B_AUDIT.md) · [Relatório de encerramento](I5B_IMPLEMENTATION_REPORT.md#estado-vigente--close-documental-do-i5b).

## Metadados finais 0.6.0 do I5b

Aprovada a atualização dos metadados Python e frontend de 0.5.0 para 0.6.0 e sua reconciliação documental. A evidência auditada de 1.562 aprovações continua atribuída à baseline 0.5.0. A versão 0.6.0 está aplicada na árvore de trabalho. Operações de versionamento em Git e I6 continuam fora da autorização.
