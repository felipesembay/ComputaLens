# Orientações para agentes — NeuroPilot

## Referência e autorização por fase

O prompt de reconciliação do MVP fornecido pelo usuário em 2026-12-09 é a referência funcional vigente, consolidada em [requisitos](docs/REQUIREMENTS.md). A ausência do prompt inicial deixou de ser uma pendência. Não recuperar propostas antigas de controle ou aprendizado como escopo do MVP.

A fase I1.1 e R-01 foi commitada e enviada em `dcb6795`. I2 (gravador FFmpeg X11/NVENC, gerenciamento de sessão, CLI e inspeção básica por FFprobe) e I2.1 (correções da [auditoria](docs/I2_REVIEW_FIXES.md)) estão concluídos: a auditoria independente emitiu parecer `APPROVED` e o usuário autorizou o encerramento formal em 2026-12-10. O encerramento foi commitado e enviado em `fe3f13b`. O usuário autorizou o **I3** (monitoramento de recursos, proteção de armazenamento e resiliência, decisões D1–D10 do [registro](docs/DEVELOPMENT_LOG.md)) e, após auditoria independente (`APPROVED WITH MINOR CHANGES`, [relatório](docs/I3_REVIEW_FIXES.md)), autorizou o **I3.1** exclusivamente para os achados `I3-01` a `I3-08`. A auditoria independente do I3/I3.1 emitiu parecer `APPROVED` (evidência fornecida pelo usuário; 372 testes sintéticos aprovados), consolidando a **aprovação técnica** do incremento; a **validação prática** em hardware real (gravação manual monitorada de 60 s e verificação real do `nvidia-smi`) permanece pendente de execução e aprovação humana. A recuperação explícita de sessões e as melhorias opcionais ficam registradas como dívida técnica, sem implementação. Não iniciar I4 ou posteriores, instalar dependências, acessar serviços externos ou criar commits sem autorização específica. Captura real depende de autorização da sessão/região; enquanto não houver confirmação, trabalhar com dados sintéticos. As pendências A, B e C foram tratadas no I3; a revalidação experimental após I2.1/I3/I3.1 continua registrada no [registro](docs/DEVELOPMENT_LOG.md).

A autorização de um incremento permite seu código e seus testes no escopo aprovado, sem autorizar automaticamente incrementos seguintes, instalações, commits, publicação ou mudanças no sistema. Trabalhar no sandbox; nesta fase, não solicitar acesso fora dele.

## Restrições permanentes do MVP

- Plataforma local para pesquisa, gravação, reprodução e análise de sessões manuais em simuladores esportivos civis.
- Não implementar controle autônomo, emissão ou injeção de comandos, aquisição de eventos de controle, integração com simuladores militares ou treinamento de modelos de pilotagem autônoma.
- Não usar sudo ou Conda; não alterar configurações do sistema operacional.
- Não instalar dependências nem criar commits sem autorização explícita.
- Não transmitir gravações para serviços externos. Não versionar vídeos, dados privados, logs, credenciais ou ambientes virtuais.
- Não inventar resultados experimentais. Não interpretar CUDA indicada pelo driver como toolkit instalado.

## Engenharia e documentação

Consultar [README.md](README.md), [ROADMAP.md](ROADMAP.md), [arquitetura](docs/ARCHITECTURE.md), [requisitos](docs/REQUIREMENTS.md) e [registro](docs/DEVELOPMENT_LOG.md). Manter as categorias: observado pelo agente, fornecido pelo usuário, aprovado, proposto e validação pendente.

Preferir módulos simples locais, FFmpeg/FFprobe, manifestos JSON versionados e catálogo baseado no sistema de arquivos. Não adicionar banco de dados, serviços distribuídos, hierarquias de plugins ou abstrações sem necessidade comprovada.

`neuropilot/` é o ambiente virtual, não o pacote Python da aplicação. `src/controller/` e `src/dataset/` são diretórios históricos vazios, sem papel funcional aprovado neste MVP; não preenchê-los nem removê-los nesta fase. Preservar `requirements.txt` e artefatos do usuário. Sua existência não define as dependências necessárias ao produto.

O pacote é `src/neuropilot_local/`, executado com `PYTHONPATH=src neuropilot/bin/python -m neuropilot_local`, sem instalação. Usar Python 3.12.3 e pytest do ambiente existente; fixtures, diretórios temporários e subprocessos simulados nos testes automatizados, preservando as barreiras contra tela, rede, sensores e dados privados. Integrações locais fora da suíte devem ser explicitamente identificadas e usar somente ferramentas já instaladas; vídeo sintético em CPU não comprova captura/NVENC.

Preservar leitura e criação administrativa do manifesto v1 e a leitura de gravações v2. A CLI `record` grava manifesto v3 (monitoramento, guarda de armazenamento e orçamento), sem migração automática; `SessionManager` sem `monitoring` mantém o contrato v2 apenas por compatibilidade. psutil (já fixado em `requirements.txt`) e `nvidia-smi` existentes são as únicas fontes de telemetria; testes injetam coletores falsos e bloqueiam psutil, disco e GPU reais. `record --confirm-capture` é operação explícita em primeiro plano; Ctrl+C/SIGTERM solicitam parada do processo FFmpeg, nunca eventos de controle do simulador. Não usar PID persistido para sinalizar processos antigos. Gravação produz MKV sem áudio; remux, recuperação automática, Quality Analyzer, relatórios e dashboard permanecem fora de I3.

Nunca imprimir ou copiar credenciais. Não inspecionar `.aws/` para obter contexto. Exemplos devem ser sintéticos e revisados. O `.gitignore` não substitui revisão de conteúdo nem remove arquivos já rastreados.

## Validação

Na fase documental, verificar referências, coerência dos IDs, espaços finais e elegibilidade ao Git com caminhos fictícios. Em incrementos autorizados, executar testes ligados aos critérios de aceitação, começando sem acesso à tela ou GPU. Captura real exige autorização compatível com a sessão e região a gravar; testes sintéticos não demonstram desempenho durante o simulador.

Relatar comandos executados, resultados, limitações e arquivos alterados. Manter evidências do usuário separadas das validações do agente, e registrar falhas ou recursos indisponíveis sem inventar valores.
