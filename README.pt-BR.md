<div align="center">
  <p><a href="README.md" hreflang="en">English</a> · <strong>Português (Brasil)</strong></p>
  <img src="frontend/public/assets/favicon.svg" width="64" height="64" alt="Ícone de radar do NeuroPilot">
  <h1>NeuroPilot</h1>
  <p><strong>Local Observability Studio</strong></p>
  <p>Grave sessões manuais em simuladores, monitore o uso de recursos e revise evidências técnicas na sua máquina.</p>
  <p>
    <code>Versão 0.6.0</code>
    <code>Operação local</code>
    <a href="docs/I5B_AUDIT.md"><code>Auditoria independente aprovada</code></a>
    <a href="#qualidade-e-testes"><code>Baseline auditada de 1.562 testes</code></a>
  </p>
  <p><a href="#início-rápido">Início rápido</a> · <a href="#arquitetura">Arquitetura</a> · <a href="#documentação">Documentação</a> · <a href="#direção-futura">Direção futura</a></p>
  <img src="docs/assets/screenshots/catalog-dark.png" width="1000" alt="Dashboard do NeuroPilot em tema escuro, com filtros, catálogo paginado e links de integridade e recursos para sessões sintéticas">
  <p><sub>Tema escuro · catálogo administrativo com dados sintéticos da versão auditada 0.5.0.</sub></p>
</div>

## Visão geral

Um vídeo registra o que apareceu na tela. Para entender uma sessão, também é preciso saber como ela terminou, se o arquivo pode ser decodificado e como a máquina se comportou durante a gravação. O NeuroPilot reúne esses registros para que você possa inspecionar a sessão e rastrear as evidências do relatório.

A aplicação atende sessões manuais em simuladores esportivos civis. Ela armazena manifestos versionados e artefatos localmente e oferece uma interface somente leitura para consultá-los.

## Principais funcionalidades

| Recurso | O que você pode fazer |
| --- | --- |
| Gerenciamento de sessões | Criar registros administrativos, gravar uma região X11 explicitamente confirmada e consultar sessões por estado, situação do relatório ou identificador. |
| Monitoramento de recursos | Inspecionar amostras de CPU, RAM, GPU e armazenamento, inclusive amostras ausentes e decisões da proteção de armazenamento. |
| Integridade técnica de arquivos | Analisar vídeos salvos offline para verificar contêiner, fluxos, decodificação e completude. Ausência de evidência gera um resultado inconclusivo. |
| Relatórios offline | Consolidar evidências do manifesto, da análise de qualidade e dos recursos em JSON canônico e Markdown derivado. |
| Dashboard local | Consultar o catálogo, detalhes da sessão, integridade, recursos e disponibilidade de reprodução em uma interface web somente leitura. |
| Segurança e privacidade | Servir o dashboard em loopback, com requisições de mesma origem, política de segurança de conteúdo restritiva e um diretório público de build indicado explicitamente. |
| Reprodutibilidade | Rastrear achados técnicos por meio de manifestos versionados, configurações registradas, checksums dos artefatos e dados sintéticos de regressão. |
| Revisão independente | Consultar as evidências da auditoria do I5b e as limitações aceitas. [Relatório de auditoria](docs/I5B_AUDIT.md) |

## Capturas de tela

<div align="center">
  <img src="docs/assets/screenshots/catalog-light.png" width="690" alt="Catálogo de sessões em tema claro com filtros e registros sintéticos">
  <img src="docs/assets/screenshots/mobile-navigation.png" width="170" alt="Dashboard móvel em tema escuro com o menu de navegação aberto e Sessões selecionado">
</div>

As capturas de desktop e celular vêm da mesma execução sintética do Playwright que a imagem principal. As capturas de Visão geral, Integridade, Recursos e Sobre estão listadas no [inventário de imagens](docs/assets/README.md).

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

A CLI grava e processa os artefatos das sessões. O dashboard consulta esses artefatos pelo mesmo servidor local que entrega a interface compilada. A [referência de arquitetura](docs/ARCHITECTURE.md) detalha os contratos de armazenamento, o roteamento e os limites de segurança.

### Tecnologias

| Camada | Tecnologias |
| --- | --- |
| Backend | Python 3.12, FastAPI, Pydantic v2, Uvicorn |
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Armazenamento | Diretórios locais, JSON e JSONL versionados, Markdown e mídia MKV |
| Observabilidade | FFmpeg e FFprobe, psutil e telemetria NVIDIA via `nvidia-smi`, quando disponível |
| Testes | pytest, Vitest, React Testing Library, axe-core, Playwright |
| Segurança | Bind em loopback, métodos `GET` e `HEAD` somente leitura, verificações de origem, CSP e `Cache-Control: no-store` |

## Metodologia de engenharia

O projeto adota um fluxo de *Harness Engineering*. O desenvolvedor define o que cada incremento pode alterar, e cada checkpoint registra os testes, as evidências e a revisão necessários para aprová-lo.

```mermaid
flowchart LR
    A["Autorização humana"] --> B["Arquitetura"]
    B --> C["Implementação"]
    C --> D["Testes"]
    D --> E["Auditoria independente"]
    E --> F["Aprovação humana"]
```

O ChatGPT apoia a definição de requisitos e o planejamento arquitetural. Claude Code e Codex assumem tarefas delimitadas de implementação, testes ou documentação. O Gemini já atuou como revisor independente. Os papéis variam por incremento, e a auditoria é atribuída separadamente da implementação. O desenvolvedor responde pela autorização, validação no ambiente nativo e aprovação. O [registro de desenvolvimento](docs/DEVELOPMENT_LOG.md) reúne as atribuições e evidências.

## Qualidade e testes

A auditoria independente do I5b emitiu parecer **APPROVED** para a **baseline 0.5.0**, anterior à atualização pontual para 0.6.0.

| Suíte | Aprovações | Evidência |
| --- | ---: | --- |
| Python | 1.037 | Reproduzidos pelo auditor |
| Frontend | 480 | Reproduzidos pelo auditor |
| Classificador do bundle | 13 | Reproduzidos pelo auditor |
| Playwright | 32 | Executados pelo operador no Chrome e inspecionados pelo auditor |
| **Total** | **1.562** | **1.530** reproduzidos diretamente e **32** inspecionados a partir da execução nativa |

A auditoria registrou **0 achados críticos, 0 altos, 0 médios, 3 baixos e 2 informativos**. O auditor não pôde reproduzir o Playwright no sandbox porque o executável do Chrome estava indisponível. [Auditoria independente e escopo](docs/I5B_AUDIT.md)

## Início rápido

Abra o dashboard somente leitura com um catálogo vazio. Este procedimento dispensa ferramentas de gravação e GPU.

### Pré-requisitos

- Python **3.12.3** com `venv` disponível.
- Node.js **22.18.0** e npm **10.9.3** para compilar o frontend.
- Um navegador local. Com as dependências instaladas e o frontend já compilado, pule a instalação e a compilação.

### Instalação

Execute os comandos a partir da raiz do repositório. Se `neuropilot/` já contiver o ambiente virtual do projeto, pule a primeira linha. A instalação do frontend usa o lockfile e desabilita scripts de instalação e downloads de navegadores.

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

Acesse **<http://127.0.0.1:8765>** e selecione **Sessões**. O catálogo começa vazio. Use **Ctrl+C** para encerrar o servidor. Mantenha `--static-dir` separado da raiz de sessões e restrito aos arquivos públicos do build, sem dados privados ou vínculos com eles.

A CLI também oferece `validate-config`, `create`, `list`, `show`, `record`, `analyze` e `report`. Execute `PYTHONPATH=src neuropilot/bin/python -m neuropilot_local --help` para consultar a descrição dos comandos.

## Direção futura

**Visão de produto proposta: Local Machine Learning Observability & Experimentation Platform.** O modelo de sessões e evidências pode ser generalizado para previsão, regressão, classificação, sistemas de recomendação, avaliação de LLMs e experimentação estatística. Uma integração futura com MLflow poderia complementar o fluxo local de evidências. Esses fluxos e a integração são propostas. [Roadmap](ROADMAP.md)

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
