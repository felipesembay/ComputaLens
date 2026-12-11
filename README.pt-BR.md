<div align="center">
  <p><a href="README.md" hreflang="en">English</a> · <strong>Português (Brasil)</strong></p>
  <img src="docs/assets/brand/hero.svg" width="1000" alt="ComputaLens — Measure what performance costs. Computational Observability &amp; ML Efficiency.">
  <p>
    <img src="docs/assets/brand/version.svg" alt="Versão atual 0.6.0">
    <a href="docs/I5B_AUDIT.md"><img src="docs/assets/brand/audit.svg" alt="Auditoria independente do I5b aprovada"></a>
    <img src="docs/assets/brand/baseline.svg" alt="1.562 testes aprovados na versão 0.5.0">
  </p>
  <p><a href="#início-rápido">Início rápido</a> · <a href="#arquitetura">Arquitetura</a> · <a href="#direção-de-pesquisa">Direção de pesquisa</a></p>
</div>

## Quanto custou esse resultado?

Dois modelos podem atingir a mesma acurácia e consumir quantidades diferentes de memória e tempo de processamento. Para quem precisa escolher entre experimentos, o custo de obter o resultado e a capacidade de reproduzi-lo importam tanto quanto a pontuação.

**ComputaLens 0.6.0** já aplica a parte de medição dessa visão a sessões manuais em simuladores esportivos civis. Cada sessão mantém um registro local da execução, do consumo da máquina e das verificações técnicas dos arquivos. As evidências podem ser consultadas em um dashboard somente leitura.

![Dashboard histórico com filtros de sessão, links de integridade e disponibilidade de relatórios](docs/assets/screenshots/catalog-dark.png)

*Referência visual da versão auditada 0.5.0. A captura mostra a marca anterior NeuroPilot e registros sintéticos.*

## O que você pode usar hoje

- **Gravar uma sessão.** Selecione e confirme uma região X11. O gravador gera vídeo MKV, um manifesto versionado e amostras de CPU, memória, GPU e armazenamento.
- **Inspecionar as evidências.** A análise offline verifica contêiner, fluxos, decodificação e completude. A falta de evidência mantém o resultado inconclusivo.
- **Consultar a execução.** Filtre o catálogo, consulte a integridade e o consumo de recursos e confira a disponibilidade da mídia. Relatórios JSON e Markdown consolidam as evidências.

## Arquitetura

![Arquitetura implementada: pastas de sessões alimentam o serviço de consulta, a API FastAPI e o dashboard no navegador](docs/assets/diagrams/architecture.svg)

O servidor Python entrega o frontend React/TypeScript e a API somente leitura na mesma origem de loopback. O navegador consulta projeções administrativas. Os arquivos permanecem na pasta da sessão.

![Amostragem durante a gravação, análise offline do vídeo e consolidação de relatórios a partir dos registros salvos](docs/assets/diagrams/evidence.svg)

FFmpeg e FFprobe cuidam do vídeo. O psutil e a telemetria NVIDIA disponível fornecem as medições de recursos. O gerador de relatórios consolida as evidências JSON e JSONL sem reprocessar o vídeo.

## Engenharia e revisão independente

![Autorização humana, arquitetura, implementação, testes, auditoria independente e aprovação humana](docs/assets/diagrams/method.svg)

A baseline administrativa histórica **0.5.0** recebeu parecer **APPROVED** antes da atualização dos metadados para **0.6.0**. O auditor reproduziu **1.530** testes (1.037 Python, 480 frontend e 13 do classificador do bundle) e inspecionou **32** testes Playwright executados pelo operador. Foram **1.562 aprovações**, com **0 achados críticos, 0 altos, 0 médios, 3 baixos e 2 informativos**. [Auditoria independente](docs/I5B_AUDIT.md)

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

Os nomes existentes do módulo `neuropilot_local` e do ambiente `neuropilot/` foram preservados por compatibilidade.

## Galeria

Tema claro e navegação móvel da mesma execução sintética histórica. As capturas com a marca atual aguardam execução nativa.

<div align="center">
  <img src="docs/assets/screenshots/catalog-light.png" width="690" alt="Catálogo de sessões em tema claro com filtros e registros sintéticos">
  <img src="docs/assets/screenshots/mobile-navigation.png" width="170" alt="Dashboard móvel em tema escuro com o menu de navegação aberto e Sessões selecionado">
</div>

## Direção de pesquisa

![Fluxo de ML proposto para relacionar configurações, resultados e custos, com integração opcional ao MLflow](docs/assets/diagrams/future.svg)

**Escopo de pesquisa proposto.** O acompanhamento genérico de experimentos e a comparação de modelos poderiam relacionar orçamentos computacionais a resultados de previsão, regressão, classificação, recomendação, avaliação de LLMs e experimentação estatística. MLflow é uma possibilidade de integração futura.

## Documentação

| Documento | O que cobre |
| --- | --- |
| [Roadmap](ROADMAP.md) | Incrementos entregues e direção do projeto |
| [Arquitetura](docs/ARCHITECTURE.md) | Componentes, contratos de armazenamento e limites de segurança |
| [Requisitos](docs/REQUIREMENTS.md) | Escopo aprovado do MVP e critérios de aceitação |
| [Registro de desenvolvimento](docs/DEVELOPMENT_LOG.md) | Decisões, evidências e histórico dos incrementos |
| [Plano do I5b](docs/I5B_PLAN.md) · [Decisões e autorizações](docs/I5B_AUTHORIZATION.md) | Checkpoints do dashboard e aprovações do operador |
| [Implementação](docs/I5B_IMPLEMENTATION_REPORT.md) · [Hardening](docs/I5B_HARDENING_REPORT.md) · [Auditoria](docs/I5B_AUDIT.md) | Entrega do dashboard, validação e achados aceitos |

[Identidade pública e validação](docs/REBRANDING_REPORT.md)

## Limitações atuais

- A gravação tem como alvo Linux/X11 com FFmpeg e NVENC. A reprodução no navegador depende do suporte ao contêiner e ao codec. A reprodução efetiva de mídia ficou fora da validação auditada em navegador.
- O dashboard exibe evidências técnicas. A avaliação experimental permanece `not_evaluated`.
- O uso de leitores de tela, o zoom nativo do navegador e a conformidade integral com WCAG seguem sem verificação. As observações de rede abrangem o contexto instrumentado do navegador.

**Autor:** Felipe Gustavo Sembay
