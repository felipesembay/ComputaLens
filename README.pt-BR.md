<div align="center">
  <p><a href="README.md" hreflang="en">English</a> · <strong>Português (Brasil)</strong></p>
  <img src="frontend/public/assets/favicon.svg" width="64" height="64" alt="Ícone de radar do NeuroPilot">
  <h1>NeuroPilot</h1>
  <p><strong>Local Observability Studio</strong></p>
  <p>Grave, verifique e revise sessões manuais em simuladores na sua máquina.</p>
  <p>
    <img src="docs/assets/brand/version.svg" alt="Versão vigente: 0.6.0">
    <a href="docs/I5B_AUDIT.md"><img src="docs/assets/brand/audit.svg" alt="Auditoria independente do I5b aprovada"></a>
    <a href="#qualidade-e-testes"><img src="docs/assets/brand/baseline.svg" alt="Baseline auditada 0.5.0: 1.562 testes aprovados"></a>
  </p>
  <p><a href="#início-rápido">Início rápido</a> · <a href="#arquitetura">Arquitetura</a> · <a href="#capturas-de-tela">Capturas de tela</a> · <a href="#documentação">Documentação</a> · <a href="#direção-futura">Direção futura</a></p>
  <img src="docs/assets/screenshots/catalog-dark.png" width="1000" alt="Dashboard do NeuroPilot em tema escuro, com filtros, catálogo paginado e links de integridade e recursos para sessões sintéticas">
  <p><sub>Tema escuro · catálogo administrativo com dados sintéticos da versão auditada 0.5.0.</sub></p>
</div>

## Da gravação às evidências

O NeuroPilot reúne vídeo, telemetria e relatórios técnicos de sessões manuais em simuladores esportivos civis. Os dados ficam na máquina, e o dashboard oferece uma visualização somente leitura em loopback.

| Etapa | O que você pode fazer |
| --- | --- |
| **Gravar** | Capture uma região X11 confirmada e acompanhe CPU, RAM, GPU e armazenamento. |
| **Verificar** | Confira a integridade e a completude do vídeo offline e consolide as evidências em relatórios JSON e Markdown. |
| **Consultar** | Filtre sessões, inspecione resultados de recursos e integridade e confira a disponibilidade de mídia pelo navegador. |

## Início rápido

Python **3.12.3** com `venv`, Node.js **22.18.0**, npm **10.9.3** e um navegador local. O dashboard funciona com um catálogo vazio e dispensa ferramentas de gravação e GPU.

Execute os comandos na raiz do repositório. Pule a criação do ambiente se `neuropilot/` já existir. Se as dependências e o build estiverem disponíveis, vá direto para **Execução**.

### Instalação

```bash
python3.12 -m venv neuropilot
neuropilot/bin/python -m pip install -r requirements-dashboard.txt
(
  cd frontend
  PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm ci --ignore-scripts --strict-peer-deps --engine-strict --no-audit --no-fund
)
```

### Compilação

```bash
npm --prefix frontend --offline --ignore-scripts run build
```

### Execução

```bash
sessions_dir="$(mktemp -d)"
PYTHONPATH=src neuropilot/bin/python -m neuropilot_local dashboard \
  --root "$sessions_dir" \
  --static-dir frontend/dist
```

Acesse **<http://127.0.0.1:8765>** e selecione **Sessões**. Encerre com **Ctrl+C**. Mantenha `--static-dir` separado da raiz de sessões e restrito aos arquivos públicos do build, sem dados privados ou vínculos com eles.

Para consultar os outros comandos da CLI, execute `PYTHONPATH=src neuropilot/bin/python -m neuropilot_local --help`.

## Capturas de tela

<div align="center">
  <img src="docs/assets/screenshots/catalog-light.png" width="690" alt="Catálogo de sessões em tema claro com filtros e registros sintéticos">
  <img src="docs/assets/screenshots/mobile-navigation.png" width="170" alt="Dashboard móvel em tema escuro com o menu de navegação aberto e Sessões selecionado">
</div>

Catálogo em tema claro e navegação responsiva, capturados na mesma execução sintética do Playwright que a imagem principal. [Inventário de capturas](docs/assets/README.md)

## Arquitetura

```mermaid
flowchart LR
    CLI["CLI em Python"] --> Capture["Gravação e amostragem de recursos"]
    CLI --> Analyze["Verificações de integridade offline"]
    CLI --> Reports["Gerador de relatórios"]
    Capture --> Files[("Pastas locais das sessões")]
    Analyze -->|Lê vídeo e grava evidências de qualidade| Files
    Reports -->|Lê evidências e grava relatórios| Files
    Files -->|Dados das sessões em modo somente leitura| API["FastAPI em loopback"]
    Build["Frontend compilado"] -->|Diretório estático explícito| API
    API -->|Interface e API na mesma origem| UI["Dashboard no navegador"]
```

**Backend:** Python, FastAPI, Pydantic e Uvicorn. **Frontend:** React, TypeScript, Vite e Tailwind CSS. As pastas de sessão guardam mídia MKV, JSON e JSONL versionados e relatórios Markdown. FFmpeg, FFprobe, psutil e `nvidia-smi` dão suporte à gravação, à inspeção e à telemetria. O servidor verifica a origem e aplica CSP restritiva e `Cache-Control: no-store`. [Referência de arquitetura](docs/ARCHITECTURE.md)

## Qualidade e testes

**1.562 testes aprovados na baseline auditada 0.5.0**, anterior à atualização para 0.6.0. O auditor reproduziu **1.530** (1.037 Python, 480 de frontend e 13 do classificador) e inspecionou **32 testes Playwright** executados pelo operador no Chrome.

Os testes Python usam pytest. As verificações do frontend usam Vitest, React Testing Library, axe-core e Playwright. A auditoria do I5b recebeu parecer **APPROVED**, com **0 achados críticos, 0 altos, 0 médios, 3 baixos e 2 informativos**. [Escopo e limitações da auditoria](docs/I5B_AUDIT.md)

## Metodologia de engenharia

```mermaid
flowchart LR
    A["Autorização humana"] --> B["Arquitetura"]
    B --> C["Implementação"]
    C --> D["Testes"]
    D --> E["Auditoria independente"]
    E --> F["Aprovação humana"]
```

No fluxo de *Harness Engineering*, o desenvolvedor define o escopo e aprova a entrega. O ChatGPT apoia o planejamento, Claude Code e Codex cuidam de tarefas delimitadas, e o Gemini já atuou como revisor independente. [Registro de desenvolvimento](docs/DEVELOPMENT_LOG.md)

## Direção futura

**Direção proposta: Local Machine Learning Observability & Experimentation Platform.** O modelo de sessões e evidências pode se estender a previsão, regressão, classificação, recomendação, avaliação de LLMs e experimentação estatística. A integração com MLflow permanece como proposta. [Roadmap](ROADMAP.md)

## Documentação

| Documento | O que cobre |
| --- | --- |
| [Roadmap](ROADMAP.md) | Incrementos entregues e direção do projeto |
| [Arquitetura](docs/ARCHITECTURE.md) | Componentes, contratos de armazenamento e limites de segurança |
| [Requisitos](docs/REQUIREMENTS.md) | Escopo aprovado do MVP e critérios de aceitação |
| [Registro de desenvolvimento](docs/DEVELOPMENT_LOG.md) | Decisões, evidências e histórico dos incrementos |
| [Plano do I5b](docs/I5B_PLAN.md) · [Decisões e autorizações](docs/I5B_AUTHORIZATION.md) | Checkpoints do dashboard e aprovações do operador |
| [Implementação](docs/I5B_IMPLEMENTATION_REPORT.md) · [Hardening](docs/I5B_HARDENING_REPORT.md) · [Auditoria](docs/I5B_AUDIT.md) | Entrega do dashboard, validação e achados aceitos |

## Limitações

- A gravação tem como alvo Linux/X11 com FFmpeg e NVENC. A reprodução no navegador depende do suporte ao contêiner e ao codec. A reprodução efetiva de mídia ficou fora da validação auditada em navegador.
- O dashboard exibe evidências técnicas. A avaliação experimental permanece `not_evaluated`.
- O uso de leitores de tela, o zoom nativo do navegador e a conformidade integral com WCAG seguem sem verificação. As observações de rede abrangem o contexto instrumentado do navegador.

## Autoria

**Felipe Gustavo Sembay**
