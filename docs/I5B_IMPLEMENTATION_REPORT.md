# NeuroPilot — Registro persistente do I5b: CP-0

**Veredito final do CP-0: INCOMPLETE — aguardar decisão humana; CP-1A não iniciado.**

- **Data de abertura:** 2026-12-11.
- **Agente executor:** Codex.
- **Autorização vigente:** exclusivamente [CP-0](I5B_AUTHORIZATION.md), conforme [plano definitivo](I5B_PLAN.md), seção 12.
- **Estado inicial:** verificações pendentes; nenhum resultado da baseline histórica é promovido a evidência desta execução.
- **Gate:** CP-1A e posteriores não autorizados; versão permanece `0.5.0`; `experimental_evaluation = not_evaluated`.

## Proveniência e fontes consultadas

Consultados [AGENTS.md](../AGENTS.md), as seções pertinentes de [I5B_PLAN.md](I5B_PLAN.md) (baseline, CP-0, interrupção e proteção de arquivos) e [I5A_FINAL_AUDIT.md](I5A_FINAL_AUDIT.md) (parecer, testes e limitações). Aplicado Progressive Disclosure, sem necessidade de abrir outros documentos de contexto.

**Fornecido pelo operador / histórico:** branch `main`, HEAD `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`, aplicação `0.5.0`, 921 testes anteriores aprovados, I5a/I5a.1 versionado, Node.js `v22.18.0`, npm `10.9.3`. São esperados os dois novos planos documentais do I5b. A auditoria anterior registra 921 testes reproduzidos pelo auditor; não se trata de execução do CP-0.

**Limitação histórica:** Codex anteriormente interrompido após 57 aprovações, em `test_health`; causa raiz não confirmada. Essa execução permanece `INCOMPLETE`.

**Observado nesta execução até a abertura:** somente leitura das fontes indicadas e criação dos dois documentos autorizados. As verificações começam nas seções seguintes; evidências serão persistidas progressivamente antes de avançar.

## CP-0 — Git observado antes das verificações de ambiente

### `pwd`

Código: **0**; duração: `0.002 s`.

```text
/home/felipe/Projeto/NeuroPilot
```

### `git status --short`

Código: **0**; duração: `0.003 s`.

```text
?? docs/I5B_AUTHORIZATION.md
?? docs/I5B_IMPLEMENTATION_REPORT.md
?? docs/I5B_PLAN.md
?? docs/I5B_PLAN_draft.md
```

### `git branch --show-current`

Código: **0**; duração: `0.002 s`.

```text
main
```

### `git log -1 --oneline`

Código: **0**; duração: `0.002 s`.

```text
c641e56 feat(dashboard): implement local backend and security hardening
```

### `git rev-parse HEAD`

Código: **0**; duração: `0.002 s`.

```text
c641e562f3e42ca2d0ca48f87420d1d9e6f5e274
```

### `git rev-list --left-right --count main...origin/main`

Código: **0**; duração: `0.002 s`.

```text
0	0
```

### `git diff --check HEAD`

Código: **0**; duração: `0.002 s`.

```text

```

### `git status --short --untracked-files=all`

Código: **0**; duração: `0.003 s`.

```text
?? docs/I5B_AUTHORIZATION.md
?? docs/I5B_IMPLEMENTATION_REPORT.md
?? docs/I5B_PLAN.md
?? docs/I5B_PLAN_draft.md
```

### `git diff --check`

Código: **0**; duração: `0.002 s`.

```text

```

### `git diff --cached --name-only`

Código: **0**; duração: `0.002 s`.

```text

```

**Conclusão Git observada:** baseline corresponde; somente quatro documentos não rastreados esperados (dois planos preexistentes e dois registros autorizados). Stage vazio. A contagem `main...origin/main` refere-se exclusivamente à referência remota **local**, sem consulta ao servidor remoto; nenhum fetch/pull/push executado. As menções pré-commit de versionamento pendente em AGENTS são históricas e ficam preservadas: reconciliação reservada ao CLOSE autorizado, conforme o plano.

## CP-0 — Snapshot SHA-256 inicial dos arquivos protegidos

Inclui todos os arquivos públicos versionáveis existentes fora dos dois documentos criados neste CP-0. A captura é somente leitura; não abrange ambientes virtuais, arquivos privados, vídeos ou diretórios de sessões. No CP-0, inclusive os módulos que seriam modificáveis em checkpoints futuros permanecem protegidos.

| Arquivo | SHA-256 inicial | Bytes |
| --- | --- | ---: |
| `.gitignore` | `719d0fedd9ce64ef456fe0333e678237b9f831d01d49af6be3954ead3fb696bc` | 985 |
| `AGENTS.md` | `11e6bbac19b16a75b7ea407b3f3f0dd5545acc21626496220f477cbd76126ada` | 14395 |
| `README.md` | `d7823184995f807be844d285076e8aca4f0539d4dc3e2ef5b54316f96e439f88` | 41074 |
| `ROADMAP.md` | `5ba7844363cec340c081db1ba4d5a88f56d2cf93462f184a9834b1aacba9bea0` | 32262 |
| `configs/i1.example.json` | `7937954af55aff6a0593f9515055b9bc8babbd8736c025accf3cb1a6190fbcca` | 525 |
| `docs/ARCHITECTURE.md` | `9d7b47a8edb73ecb78f359d5747394a4c4c8ce63f9ac4c3fce7bad7177e7d8f5` | 38325 |
| `docs/DEVELOPMENT_LOG.md` | `9d3894d10ba36c0fafcc2f8132773534d757f7371b35ae37eb32b5bb18f30355` | 145430 |
| `docs/I1_REVIEW_FIXES.md` | `ee2b9211a97824ffd6eeb3ad9a7d1c83959cac896e50cf93a735c1a1a46143f8` | 10550 |
| `docs/I2_REVIEW_FIXES.md` | `633ada0fd390f434f0a81ed73cd1d6e744a728423efe9f25b73da4b4bf6485e0` | 9607 |
| `docs/I3_REVIEW_FIXES.md` | `0bb7743a5ee7c58a77c145990e1e273629dbe86bfb1491f356f00274077f1f56` | 7149 |
| `docs/I4A_AUDIT.md` | `a5a05a5f36db8acf16ba1ec855a24506adbf4eb5b154b9e8a17f949dd0ddda31` | 19935 |
| `docs/I4A_FINAL_AUDIT.md` | `a40c989b2e5e243dc97a94ef59a5b84b321fe1f9a8adaa0bb64716357891f994` | 14607 |
| `docs/I4A_REVIEW_FIXES.md` | `d8053003f1589acb12983f645764e564a5e79ac110298a61184c6dea91251745` | 21903 |
| `docs/I4B_AUDIT.md` | `23041a6942c9ffcaad54c94f9af671e6e32251e15ae446ace75ba3396488c0ed` | 44115 |
| `docs/I4B_AUTHORIZATION.md` | `fc9329dc8dd74d405e9d791ee14991180063029fb537266379ff0c64b23ac060` | 13124 |
| `docs/I4B_FINAL_AUDIT.md` | `8db294a1248b3ba5469beda6fb367b586ff0be4e8aaff8abb5644db515132a0c` | 24519 |
| `docs/I4B_IMPLEMENTATION_REPORT.md` | `b6b26aa26c7d2963ddbbed31d6e0c282d4efebf13546f0c1d39d628ca9eb45b2` | 12625 |
| `docs/I4B_PLAN.md` | `817ae9937a379fccf431250a54b9135c83d381528af44dfb01b7e9dda85674c9` | 15184 |
| `docs/I4B_PLAN_draft.md` | `3f2f0c718ee9b07868e71f12663aa5d416d857aedc9636b925e6c5db03c735fd` | 31584 |
| `docs/I4B_REVIEW_FIXES.md` | `af358e5fcadd0329e2fd4424d47e257bb6ee5cb8568a73ff94f2338f26c68a02` | 16991 |
| `docs/I5A_AUDIT.md` | `dc39195c080b70c550b63b185246ee28fee8fe5681b49f18c435d1ada5c038a1` | 63420 |
| `docs/I5A_FINAL_AUDIT.md` | `12938d0cedaecc5f9f6086af9ea8dcafdbbf4e0ddaf56cb43a689678fbc1fbb5` | 26125 |
| `docs/I5A_HARDENING_AUTHORIZATION.md` | `7daa9675c4337d44dcf5e7c524e969030f825970aab3df17d220feae01d48e68` | 15779 |
| `docs/I5A_IMPLEMENTATION_REPORT.md` | `dcebc0d999f5620fae8ed8479ea87777aa5bc1ae28fddf9965c6976691018843` | 25449 |
| `docs/I5A_REVIEW_FIXES.md` | `b138a54f3adaecdd6fee6398ce12b34b0baeea7d967cc755e4c644e143056dae` | 15617 |
| `docs/I5B_PLAN.md` | `d37ed0f72d99e6dab91f95bca04386e345483591cd5c7d6578de5adc5e0712df` | 70219 |
| `docs/I5B_PLAN_draft.md` | `7784911b562f31a8d9ccf73e4ddffa697dabab016f5b436a9b8bab3f8b7247c8` | 48503 |
| `docs/I5_AUTHORIZATION.md` | `ae846108b45cffc77f19e6101c18d86476521a38a31323c63ecd83e5c4fa3519` | 17956 |
| `docs/I5_PLAN.md` | `b0cc6807b7860f902becc0d7d4e5a7992972c215f1bfa805b2926053b3498c03` | 41995 |
| `docs/I5_PLAN_draft.md` | `5feda02b574fe2b23c2522e336db8191ef0020fec1299150409e06ba92f055f6` | 51208 |
| `docs/REQUIREMENTS.md` | `d5caab2c74ded2813b5e48d6ff2284cc4952b2d206d667749d1381c315429023` | 24230 |
| `pytest.ini` | `881ca64cdd6e0b0506824123f6a40f760705a7deb77df4c455253dfab25ccb71` | 58 |
| `requirements-dashboard.txt` | `562538142fa0c4a79f64cd42568a1a6aa0dc8c3cb2f6bf3217ffa9de66812329` | 735 |
| `requirements.txt` | `e80abf64f95c89a7c2835209d5f009ccf752aed5eca9d8d8a6573e14c4bd0688` | 2019 |
| `scripts/i4a_synthetic_validation.py` | `411ae3768422bd57b5e0bd4c670727e0b1582eebf9cee80838c6413b940dd047` | 12541 |
| `src/neuropilot_local/__init__.py` | `be38ad2e9783a1aa6802917e998866f0055996e1517f4e96584b9d943ad0baad` | 112 |
| `src/neuropilot_local/__main__.py` | `11bb7ba347b5205feee038321cacf4c06b35a05127cf4ebd766f290b4d4a9706` | 107 |
| `src/neuropilot_local/cli.py` | `40e70b919b5e472a0e97b1dd6895706c1feff6a914b5883b1c8c4a53da446209` | 13915 |
| `src/neuropilot_local/config.py` | `1b30570cc9956d641fdaf80d32b5f74a80e533125ffb247fd86faecdaa899818` | 5141 |
| `src/neuropilot_local/dashboard_api.py` | `6cc3f9669e25bec6b19676b3e368758937f44e62b24a21ae1c20cf0b130df762` | 13330 |
| `src/neuropilot_local/dashboard_schemas.py` | `1fb199a5949138c65c47379246b015dd3cfcbed416911f9f32fc32367e10e5b5` | 5890 |
| `src/neuropilot_local/dashboard_server.py` | `dc4a204ad3dc6bbdbf34b750c48f1c360aea64c44c2d00e5d76f27f5b4a914c2` | 4596 |
| `src/neuropilot_local/dashboard_service.py` | `ad197c218d49bbdfbc72c21402b47303a7501fed583d9fbf31b982641cbd9e78` | 36489 |
| `src/neuropilot_local/errors.py` | `d73e37674ed2a8503f13eb0fa2aadc2efdc900310cf31f77a3f9eae5a5ed0584` | 254 |
| `src/neuropilot_local/json_io.py` | `77d14313db43da73378d4a1be640a911f5b248f461ccb7d4d72c6e263e3e9b5e` | 965 |
| `src/neuropilot_local/manifest.py` | `1f567fbd833ac9bb79c18b3aa61b7874d679755e118c2189cb1900fa9b7dd094` | 19995 |
| `src/neuropilot_local/paths.py` | `8a59ecf8e7aaa579a36a8781e4426551a2de6d99db08ed5bdc018ddce38d6954` | 1947 |
| `src/neuropilot_local/quality.py` | `e0bb32254bb5e8d396c38732fd2a69cc6bed7fd6a76e007f3a357b508ef364ed` | 55134 |
| `src/neuropilot_local/recorder.py` | `1e6486443e8f6a7afbeff21724f11cd4be929a0faa41ca9de169aa035d6e1c12` | 13032 |
| `src/neuropilot_local/report.py` | `0b58b5b385030a1366735bd1576096ceb7148263610c22b2760db82426679599` | 67060 |
| `src/neuropilot_local/resources.py` | `321a1ba5726d32d0770149e0d19049be2efe7702ea7e0c9d769d5c9df466505a` | 35107 |
| `src/neuropilot_local/session.py` | `6cf34661ace1088b64f47d34fbcd2fe8237f4f14c22d8fe908c6d29df5ad7be3` | 14045 |
| `src/neuropilot_local/storage.py` | `8f6cf8bf0776a08c5758c802a53b5abb5ae73421ae07f0f6de59611576ffa675` | 7348 |
| `tests/conftest.py` | `900f77e427daf93d7ff40fef844d7bd6cc6413440fd8535fb6e4480bbc34545f` | 1676 |
| `tests/test_cli.py` | `cff1905f3b8ea91584ba362897ca4423d30d8450ca2772f2080348f7dee41916` | 4215 |
| `tests/test_config.py` | `063f5f31da9824bf590813c3d905d1e178ea243d0fa853937302080f19397ad4` | 4754 |
| `tests/test_dashboard_api.py` | `ca4b78b39f0366313abacbf34f9e0cfe533abb24bf5cef3959d1ad9378f0fd4b` | 14694 |
| `tests/test_dashboard_cli.py` | `7f2ece8722fa10390ab9eee670940d3547e09e971ede48f8316d329563939625` | 11493 |
| `tests/test_dashboard_hardening.py` | `0b241258fb63006c2aeae25244ec37d8d6953b4ec8e1673335e11d04d7886301` | 10839 |
| `tests/test_dashboard_service.py` | `7534cbcf485eb88d165c4f9a41e2fc68f71b89d40e2333094888a2019406ac91` | 29683 |
| `tests/test_hardening.py` | `b751b7bd6798da45cad304d87f0afa719765781c8bba4d109565ab151c24916f` | 16300 |
| `tests/test_monitoring_lifecycle.py` | `3890ca665ddc4e043b36cafe170b78d8a43d86b552315ed8806d8748f28134b9` | 34699 |
| `tests/test_quality.py` | `5e87bee5c0dcb143920db7e86a7ebd7963fe506c95dcde19895dae1976d26902` | 41636 |
| `tests/test_quality_hardening.py` | `fa42c446e764d49574527e895289c69cdffca02139f9121753aef2d43398dbb9` | 37916 |
| `tests/test_r01.py` | `3320dc3f4d4a300f5e7f25c311249f54b49504a17dabd5656197cf0c7b8c7856` | 1251 |
| `tests/test_recording.py` | `538e9d971f590d07e1ac16ad756f599e5924898b201b89a9f73e7366d9fcf29f` | 32868 |
| `tests/test_report.py` | `04257e4d0d72ca8ba607c0d7eb369fb8f7d34043c496f3c90d6e94ce6a9420bf` | 63637 |
| `tests/test_report_hardening.py` | `ff4e2227c1aec9062ab53e8ed97d0b687d7852c4b494321832cf15191d8c2679` | 20747 |
| `tests/test_resources.py` | `4b59ff02f488ac87c555497961d8a2960f5840c5c763f4c0497278d3ecaff0f3` | 38323 |
| `tests/test_storage.py` | `8a5d5dd9340cceede06dd2b465ec33579576e9ea98f247cee7e3c4a46445e0ff` | 9534 |

**Snapshot persistido:** 70 arquivos; 17 arquivos Python de testes (incluindo conftest). Esta tabela é a referência para comparação nos checkpoints posteriores.

`src/controller/`: vazio; preservado.

`src/dataset/`: vazio; preservado.

### Integridade dos requisitos em relação ao HEAD

`requirements.txt`: bytes idênticos ao HEAD; SHA-256 `e80abf64f95c89a7c2835209d5f009ccf752aed5eca9d8d8a6573e14c4bd0688`.

`requirements-dashboard.txt`: bytes idênticos ao HEAD; SHA-256 `562538142fa0c4a79f64cd42568a1a6aa0dc8c3cb2f6bf3217ffa9de66812329`.

## CP-0 — Ambiente Python observado

### `neuropilot/bin/python --version`

Código: **0**; duração: `0.001 s`.

```text
Python 3.12.3
```

### `neuropilot/bin/python -m pip --version`

Código: **0**; duração: `0.095 s`.

```text
pip 26.3 from /home/felipe/Projeto/NeuroPilot/neuropilot/lib/python3.12/site-packages/pip (python 3.12)
```

### `neuropilot/bin/python -m pip check`

Código: **0**; duração: `0.287 s`.

```text
No broken requirements found.
```

Stderr:

```text
WARNING: The directory '/home/felipe/.cache/pip' or its parent directory is not owned or is not writable by the current user. The cache has been disabled. Check the permissions and owner of that directory. If executing pip with sudo, you should use sudo's -H flag.
```

### `neuropilot/bin/python -m pip list --format=json`

Código: **0**; duração: `0.218 s`.

```text
[{"name": "annotated-doc", "version": "0.0.7"}, {"name": "annotated-types", "version": "0.8.0"}, {"name": "anyio", "version": "4.16.0"}, {"name": "argon2-cffi", "version": "25.1.0"}, {"name": "argon2-cffi-bindings", "version": "26.2.0"}, {"name": "arrow", "version": "1.4.0"}, {"name": "asttokens", "version": "3.0.2"}, {"name": "async-lru", "version": "2.4.0"}, {"name": "attrs", "version": "26.1.0"}, {"name": "babel", "version": "2.19.0"}, {"name": "beautifulsoup4", "version": "4.15.0"}, {"name": "bleach", "version": "6.4.0"}, {"name": "certifi", "version": "2026.11.20"}, {"name": "cffi", "version": "2.1.1"}, {"name": "charset-normalizer", "version": "3.5.3"}, {"name": "click", "version": "8.5.1"}, {"name": "comm", "version": "0.2.3"}, {"name": "contourpy", "version": "1.4.0"}, {"name": "cycler", "version": "0.12.1"}, {"name": "debugpy", "version": "1.8.22"}, {"name": "defusedxml", "version": "0.7.1"}, {"name": "evdev", "version": "2.0.0"}, {"name": "executing", "version": "2.3.0"}, {"name": "fastapi", "version": "0.167.0"}, {"name": "fastjsonschema", "version": "2.22.3"}, {"name": "fonttools", "version": "4.69.1"}, {"name": "fqdn", "version": "1.6.0"}, {"name": "h11", "version": "0.16.0"}, {"name": "httpcore", "version": "1.0.9"}, {"name": "httpx", "version": "0.29.0"}, {"name": "idna", "version": "3.21"}, {"name": "iniconfig", "version": "2.3.1"}, {"name": "ipykernel", "version": "7.4.0"}, {"name": "ipython", "version": "9.19.1"}, {"name": "ipython_pygments_lexers", "version": "1.2.0"}, {"name": "isoduration", "version": "20.11.0"}, {"name": "jedi", "version": "0.20.2"}, {"name": "Jinja2", "version": "3.1.6"}, {"name": "json5", "version": "0.17.3"}, {"name": "jsonpointer", "version": "3.12"}, {"name": "jsonschema", "version": "4.26.0"}, {"name": "jsonschema-specifications", "version": "2025.9.1"}, {"name": "jupyter_builder", "version": "1.3.1"}, {"name": "jupyter_client", "version": "8.10.0"}, {"name": "jupyter_core", "version": "5.9.1"}, {"name": "jupyter-events", "version": "0.12.1"}, {"name": "jupyter-lsp", "version": "2.3.1"}, {"name": "jupyter_server", "version": "2.21.2"}, {"name": "jupyter_server_terminals", "version": "0.5.4"}, {"name": "jupyterlab", "version": "4.6.7"}, {"name": "jupyterlab_pygments", "version": "0.3.0"}, {"name": "jupyterlab_server", "version": "2.29.0"}, {"name": "kiwisolver", "version": "1.5.1"}, {"name": "lark", "version": "1.3.1"}, {"name": "loguru", "version": "0.8.0"}, {"name": "MarkupSafe", "version": "3.0.4"}, {"name": "matplotlib", "version": "3.11.2"}, {"name": "matplotlib-inline", "version": "0.2.2"}, {"name": "mistune", "version": "3.4.0"}, {"name": "mss", "version": "10.2.0"}, {"name": "nbclient", "version": "0.11.0"}, {"name": "nbconvert", "version": "7.17.2"}, {"name": "nbformat", "version": "5.11.1"}, {"name": "nest-asyncio2", "version": "1.7.4"}, {"name": "notebook_shim", "version": "0.2.4"}, {"name": "numpy", "version": "2.5.5"}, {"name": "opencv-python", "version": "5.1.0.95"}, {"name": "opentelemetry-api", "version": "1.46.1"}, {"name": "packaging", "version": "26.4"}, {"name": "pandas", "version": "3.1.2"}, {"name": "pandocfilters", "version": "1.5.1"}, {"name": "parso", "version": "0.8.8"}, {"name": "pexpect", "version": "4.9.0"}, {"name": "pillow", "version": "13.0.0"}, {"name": "pip", "version": "26.3"}, {"name": "platformdirs", "version": "4.14.10"}, {"name": "pluggy", "version": "1.7.0"}, {"name": "prometheus_client", "version": "0.26.0"}, {"name": "prompt_toolkit", "version": "3.0.53"}, {"name": "psutil", "version": "7.2.2"}, {"name": "ptyprocess", "version": "0.7.0"}, {"name": "pure_eval", "version": "0.2.4"}, {"name": "pyarrow", "version": "26.0.1"}, {"name": "pycparser", "version": "3.12"}, {"name": "pydantic", "version": "2.14.4"}, {"name": "pydantic_core", "version": "2.50.5"}, {"name": "pygame", "version": "2.6.1"}, {"name": "Pygments", "version": "2.21.0"}, {"name": "pyparsing", "version": "3.3.3"}, {"name": "pytest", "version": "9.2.0"}, {"name": "python-dateutil", "version": "4.0.0"}, {"name": "python-json-logger", "version": "4.2.0"}, {"name": "PyYAML", "version": "6.0.4"}, {"name": "pyzmq", "version": "27.3.0"}, {"name": "referencing", "version": "0.37.0"}, {"name": "requests", "version": "2.34.2"}, {"name": "rfc3339-validator", "version": "0.1.4"}, {"name": "rfc3986-validator", "version": "0.1.1"}, {"name": "rfc3987-syntax", "version": "1.1.0"}, {"name": "rpds-py", "version": "2026.9.1"}, {"name": "Send2Trash", "version": "2.2.0"}, {"name": "setuptools", "version": "84.2.1"}, {"name": "six", "version": "1.17.0"}, {"name": "soupsieve", "version": "4.1.4"}, {"name": "stack-data", "version": "0.6.3"}, {"name": "starlette", "version": "1.10.0"}, {"name": "terminado", "version": "0.19.0"}, {"name": "tinycss2", "version": "1.5.1"}, {"name": "tornado", "version": "6.6.2"}, {"name": "tqdm", "version": "4.70.1"}, {"name": "traitlets", "version": "5.16.1"}, {"name": "typing_extensions", "version": "4.16.0"}, {"name": "typing-inspection", "version": "0.4.5"}, {"name": "tzdata", "version": "2026.6"}, {"name": "uri-template", "version": "1.3.0"}, {"name": "urllib3", "version": "2.8.0"}, {"name": "uvicorn", "version": "0.56.0"}, {"name": "wcwidth", "version": "0.9.6"}, {"name": "webcolors", "version": "25.10.0"}, {"name": "webencodings", "version": "0.6.1"}, {"name": "websocket-client", "version": "1.9.2"}, {"name": "wheel", "version": "0.48.0"}]
```

Stderr:

```text
WARNING: The directory '/home/felipe/.cache/pip' or its parent directory is not owned or is not writable by the current user. The cache has been disabled. Check the permissions and owner of that directory. If executing pip with sudo, you should use sudo's -H flag.
```

Inventário inicial persistido integralmente acima: **122 pacotes**. Será comparado ao final; não é inventário histórico pré-instalação.

**Versão da aplicação observada por leitura, sem importar ou modificar o pacote:** `0.5.0`.

**Contrato observado no schema existente:**

```python
``experimental_evaluation`` is the constant ``"not_evaluated"``. This module imports Pydantic and is therefore
experimental_evaluation: Literal["not_evaluated"] = NOT_EVALUATED
experimental_evaluation: Literal["not_evaluated"] = NOT_EVALUATED
experimental_evaluation: Literal["not_evaluated"] = NOT_EVALUATED
experimental_evaluation: Literal["not_evaluated"] = NOT_EVALUATED
experimental_evaluation: Literal["not_evaluated"] = NOT_EVALUATED
experimental_evaluation: Literal["not_evaluated"] = NOT_EVALUATED
```

Nenhuma avaliação experimental foi executada.

## CP-0 — Ambiente frontend e navegadores observados

Comandos exclusivamente de identificação; nenhum registro npm consultado, pacote resolvido/instalado ou navegador aberto para navegação.

### `command -v node`

Código: **0**; duração: `0.002 s`.

```text
/home/felipe/.nvm/versions/node/v22.18.0/bin/node
```

### `node --version`

Código: **0**; duração: `0.006 s`.

```text
v22.18.0
```

### `command -v npm`

Código: **0**; duração: `0.001 s`.

```text
/home/felipe/.nvm/versions/node/v22.18.0/bin/npm
```

### `npm --version`

Código: **0**; duração: `0.097 s`.

```text
10.9.3
```

### `command -v google-chrome`

Código: **0**; duração: `0.002 s`.

```text
/usr/bin/google-chrome
```

### `google-chrome --version`

Código: **0**; duração: `0.116 s`.

```text
Google Chrome 150.0.7871.186
```

### `command -v firefox`

Código: **0**; duração: `0.002 s`.

```text
/usr/bin/firefox
```

### `firefox --version`

Código: **46**; duração: `1.339 s`.

```text

```

Stderr:

```text
internal error, please report: running "firefox" failed: cannot create XDG_RUNTIME_DIR folder "/run/user/1000/snap.firefox": mkdir /run/user/1000/snap.firefox: read-only file system
```

## CP-0 — Suíte Python

**Comando executado:**

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider
```

Execução sintética; nenhum teste desabilitado ou modificado. Monitoramento preventivo: interromper após 30 s sem nova saída ou 60 s totais. Esses limites não mudam os critérios dos testes; interrupção resulta em `INCOMPLETE`, nunca em aprovação. A ausência de saída, isoladamente, não confirma a causa da espera nem identifica o teste em execução.

**Saída observada, persistida progressivamente:**

```text
.........................................................
```

**Duração observada:** `35.880 s`. **Código de retorno:** `-9`.

**Classificação: INCOMPLETE.** Interrupção preventiva por 30 s sem nova saída; ação: SIGINT, depois kill do próprio subprocesso após 5 s sem término. A saída acima registra o estágio alcançado. A causa raiz não foi confirmada; não se atribui conclusivamente ao sandbox, asyncio ou AnyIO. Não houve reexecução, correção ou exclusão de testes. Aguardar decisão humana antes de qualquer avanço.

## CP-0 — Verificações finais de preservação (observado pelo agente)

### `git status --short`

Código: **0**; duração: `0.003 s`.

```text
?? docs/I5B_AUTHORIZATION.md
?? docs/I5B_IMPLEMENTATION_REPORT.md
?? docs/I5B_PLAN.md
?? docs/I5B_PLAN_draft.md
```

### `git status --short --untracked-files=all`

Código: **0**; duração: `0.003 s`.

```text
?? docs/I5B_AUTHORIZATION.md
?? docs/I5B_IMPLEMENTATION_REPORT.md
?? docs/I5B_PLAN.md
?? docs/I5B_PLAN_draft.md
```

### `git rev-parse HEAD`

Código: **0**; duração: `0.002 s`.

```text
c641e562f3e42ca2d0ca48f87420d1d9e6f5e274
```

### `git diff --check HEAD`

Código: **0**; duração: `0.003 s`.

```text

```

### `git diff --check`

Código: **0**; duração: `0.002 s`.

```text

```

### `git diff --cached --name-only`

Código: **0**; duração: `0.002 s`.

```text

```

### `neuropilot/bin/python -m pip check`

Código: **0**; duração: `0.297 s`.

```text
No broken requirements found.
```

Stderr:

```text
WARNING: The directory '/home/felipe/.cache/pip' or its parent directory is not owned or is not writable by the current user. The cache has been disabled. Check the permissions and owner of that directory. If executing pip with sudo, you should use sudo's -H flag.
```

### `neuropilot/bin/python -m pip list --format=json`

Código: **0**; duração: `0.206 s`.

```text
[{"name": "annotated-doc", "version": "0.0.7"}, {"name": "annotated-types", "version": "0.8.0"}, {"name": "anyio", "version": "4.16.0"}, {"name": "argon2-cffi", "version": "25.1.0"}, {"name": "argon2-cffi-bindings", "version": "26.2.0"}, {"name": "arrow", "version": "1.4.0"}, {"name": "asttokens", "version": "3.0.2"}, {"name": "async-lru", "version": "2.4.0"}, {"name": "attrs", "version": "26.1.0"}, {"name": "babel", "version": "2.19.0"}, {"name": "beautifulsoup4", "version": "4.15.0"}, {"name": "bleach", "version": "6.4.0"}, {"name": "certifi", "version": "2026.11.20"}, {"name": "cffi", "version": "2.1.1"}, {"name": "charset-normalizer", "version": "3.5.3"}, {"name": "click", "version": "8.5.1"}, {"name": "comm", "version": "0.2.3"}, {"name": "contourpy", "version": "1.4.0"}, {"name": "cycler", "version": "0.12.1"}, {"name": "debugpy", "version": "1.8.22"}, {"name": "defusedxml", "version": "0.7.1"}, {"name": "evdev", "version": "2.0.0"}, {"name": "executing", "version": "2.3.0"}, {"name": "fastapi", "version": "0.167.0"}, {"name": "fastjsonschema", "version": "2.22.3"}, {"name": "fonttools", "version": "4.69.1"}, {"name": "fqdn", "version": "1.6.0"}, {"name": "h11", "version": "0.16.0"}, {"name": "httpcore", "version": "1.0.9"}, {"name": "httpx", "version": "0.29.0"}, {"name": "idna", "version": "3.21"}, {"name": "iniconfig", "version": "2.3.1"}, {"name": "ipykernel", "version": "7.4.0"}, {"name": "ipython", "version": "9.19.1"}, {"name": "ipython_pygments_lexers", "version": "1.2.0"}, {"name": "isoduration", "version": "20.11.0"}, {"name": "jedi", "version": "0.20.2"}, {"name": "Jinja2", "version": "3.1.6"}, {"name": "json5", "version": "0.17.3"}, {"name": "jsonpointer", "version": "3.12"}, {"name": "jsonschema", "version": "4.26.0"}, {"name": "jsonschema-specifications", "version": "2025.9.1"}, {"name": "jupyter_builder", "version": "1.3.1"}, {"name": "jupyter_client", "version": "8.10.0"}, {"name": "jupyter_core", "version": "5.9.1"}, {"name": "jupyter-events", "version": "0.12.1"}, {"name": "jupyter-lsp", "version": "2.3.1"}, {"name": "jupyter_server", "version": "2.21.2"}, {"name": "jupyter_server_terminals", "version": "0.5.4"}, {"name": "jupyterlab", "version": "4.6.7"}, {"name": "jupyterlab_pygments", "version": "0.3.0"}, {"name": "jupyterlab_server", "version": "2.29.0"}, {"name": "kiwisolver", "version": "1.5.1"}, {"name": "lark", "version": "1.3.1"}, {"name": "loguru", "version": "0.8.0"}, {"name": "MarkupSafe", "version": "3.0.4"}, {"name": "matplotlib", "version": "3.11.2"}, {"name": "matplotlib-inline", "version": "0.2.2"}, {"name": "mistune", "version": "3.4.0"}, {"name": "mss", "version": "10.2.0"}, {"name": "nbclient", "version": "0.11.0"}, {"name": "nbconvert", "version": "7.17.2"}, {"name": "nbformat", "version": "5.11.1"}, {"name": "nest-asyncio2", "version": "1.7.4"}, {"name": "notebook_shim", "version": "0.2.4"}, {"name": "numpy", "version": "2.5.5"}, {"name": "opencv-python", "version": "5.1.0.95"}, {"name": "opentelemetry-api", "version": "1.46.1"}, {"name": "packaging", "version": "26.4"}, {"name": "pandas", "version": "3.1.2"}, {"name": "pandocfilters", "version": "1.5.1"}, {"name": "parso", "version": "0.8.8"}, {"name": "pexpect", "version": "4.9.0"}, {"name": "pillow", "version": "13.0.0"}, {"name": "pip", "version": "26.3"}, {"name": "platformdirs", "version": "4.14.10"}, {"name": "pluggy", "version": "1.7.0"}, {"name": "prometheus_client", "version": "0.26.0"}, {"name": "prompt_toolkit", "version": "3.0.53"}, {"name": "psutil", "version": "7.2.2"}, {"name": "ptyprocess", "version": "0.7.0"}, {"name": "pure_eval", "version": "0.2.4"}, {"name": "pyarrow", "version": "26.0.1"}, {"name": "pycparser", "version": "3.12"}, {"name": "pydantic", "version": "2.14.4"}, {"name": "pydantic_core", "version": "2.50.5"}, {"name": "pygame", "version": "2.6.1"}, {"name": "Pygments", "version": "2.21.0"}, {"name": "pyparsing", "version": "3.3.3"}, {"name": "pytest", "version": "9.2.0"}, {"name": "python-dateutil", "version": "4.0.0"}, {"name": "python-json-logger", "version": "4.2.0"}, {"name": "PyYAML", "version": "6.0.4"}, {"name": "pyzmq", "version": "27.3.0"}, {"name": "referencing", "version": "0.37.0"}, {"name": "requests", "version": "2.34.2"}, {"name": "rfc3339-validator", "version": "0.1.4"}, {"name": "rfc3986-validator", "version": "0.1.1"}, {"name": "rfc3987-syntax", "version": "1.1.0"}, {"name": "rpds-py", "version": "2026.9.1"}, {"name": "Send2Trash", "version": "2.2.0"}, {"name": "setuptools", "version": "84.2.1"}, {"name": "six", "version": "1.17.0"}, {"name": "soupsieve", "version": "4.1.4"}, {"name": "stack-data", "version": "0.6.3"}, {"name": "starlette", "version": "1.10.0"}, {"name": "terminado", "version": "0.19.0"}, {"name": "tinycss2", "version": "1.5.1"}, {"name": "tornado", "version": "6.6.2"}, {"name": "tqdm", "version": "4.70.1"}, {"name": "traitlets", "version": "5.16.1"}, {"name": "typing_extensions", "version": "4.16.0"}, {"name": "typing-inspection", "version": "0.4.5"}, {"name": "tzdata", "version": "2026.6"}, {"name": "uri-template", "version": "1.3.0"}, {"name": "urllib3", "version": "2.8.0"}, {"name": "uvicorn", "version": "0.56.0"}, {"name": "wcwidth", "version": "0.9.6"}, {"name": "webcolors", "version": "25.10.0"}, {"name": "webencodings", "version": "0.6.1"}, {"name": "websocket-client", "version": "1.9.2"}, {"name": "wheel", "version": "0.48.0"}]
```

Stderr:

```text
WARNING: The directory '/home/felipe/.cache/pip' or its parent directory is not owned or is not writable by the current user. The cache has been disabled. Check the permissions and owner of that directory. If executing pip with sudo, you should use sudo's -H flag.
```

**Comparação final:** **70/70 hashes SHA-256 e tamanhos idênticos** ao snapshot inicial, incluindo os planos original e definitivo do I5b, auditorias históricas, código e todos os testes Python. Os dois arquivos de requisitos continuam idênticos ao HEAD. Inventário Python final idêntico ao inicial: **122 pacotes**. Versão `0.5.0`, HEAD, stage e diretórios históricos vazios preservados. Somente os dois novos documentos autorizados foram criados nesta execução; os dois planos já existiam.

## Veredito do CP-0 e gate humano

**CP-0: INCOMPLETE.** A baseline Git e a integridade dos arquivos/dependências foram confirmadas, mas a exigência de reprodução de **921 testes aprovados** não foi satisfeita nesta execução.

- **Suíte observada:** comando prescrito executado uma única vez; saída com **57 pontos de aprovação**, antes do primeiro marcador percentual. Não houve resumo final de testes. O modo `-q` não identificou o teste ativo; portanto, não se afirma como fato desta execução que o teste em andamento era `test_health`. O estágio é compatível com o histórico informado, sem confirmar teste ativo ou causa.
- **Interrupção:** 30 s sem nova saída; SIGINT ao próprio subprocesso, seguido de encerramento com kill após 5 s sem término; duração total observada **35.880 s**, retorno do subprocesso **-9**. O wrapper de coleta retornou 0 por ter persistido as evidências e finalizado normalmente; esse 0 não é o retorno do pytest nem aprovação da suíte.
- **Classificação:** `INCOMPLETE`, sem atribuição conclusiva ao sandbox, asyncio ou AnyIO. Não foram modificados testes/código, enfraquecidas asserções, desabilitados testes ou realizadas tentativas adicionais.
- **Firefox:** `/usr/bin/firefox` localizado; `firefox --version` retornou **46** por não conseguir criar o diretório de runtime do pacote Snap em filesystem somente leitura. A versão efetiva não pôde ser confirmada. Não foram alteradas permissões/configurações, iniciado navegador para navegação ou solicitado acesso fora do sandbox.
- **Demais ambientes observados:** Python **3.12.3**, pip **26.3**, `pip check` sem conflitos; Node.js **v22.18.0**, npm **10.9.3**, Google Chrome **150.0.7871.186**. Disponibilidade do executável e versão não demonstram compatibilidade futura com Playwright.
- **Pip:** avisou cache não gravável e o desativou; comandos de consulta e `pip check` retornaram 0. Nenhuma instalação, atualização ou remoção de pacote.
- **Git:** `main`, HEAD `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`; `main...origin/main` **0 / 0** apenas contra a referência remota local, sem confirmação do servidor remoto. Nenhum rastreado modificado; quatro documentos não rastreados esperados; zero no stage; nenhum commit/fetch/pull/push.
- **Estado documental histórico:** AGENTS ainda descreve versionamento pendente do I5a e a restrição da consolidação anterior. A autorização atual prevalece exclusivamente para CP-0; o plano reconhece essas referências pré-commit e reserva sua reconciliação a CLOSE. Nenhum documento vigente foi alterado.

**Recomendação:** não abrir **CP-1A** enquanto o CP-0 estiver `INCOMPLETE`. Aguardar decisão humana específica sobre a validação pendente e, posteriormente, autorização expressa para CP-1A. Nenhuma resolução npm, instalação, criação de frontend/package.json, captura, sensor, FFmpeg/FFprobe, dado privado, treinamento, controle, navegação ou I6 foi iniciado. `experimental_evaluation = not_evaluated` permanece preservado.

**Evidências persistidas:** autorização exclusiva em `docs/I5B_AUTHORIZATION.md`; neste relatório, saídas literais dos comandos, códigos e tempos, inventário Python inicial/final completo, tabela de 70 hashes protegidos, saída parcial da suíte, interrupção e limitações. Resultados históricos de 921 testes não foram apresentados como resultados deste CP-0.


**Higiene dos dois novos documentos:** 9 destinos de links relativos existentes; sem espaços/tabs finais, CRLF ou ausência de quebra de linha final. Conferência de 70 hashes e do Git sem alterações fora do escopo.


## CP-0 — Evidências complementares do operador e encerramento consolidado

**Data da consolidação:** 2026-12-11. **Autorização humana desta etapa:** exclusivamente acrescentar ao presente relatório as evidências complementares fornecidas pelo operador e encerrar documentalmente o CP-0. Nenhum pytest deve ser executado pelo agente nesta etapa; nenhum outro arquivo pode ser modificado.

### Proveniência das evidências complementares

**Fornecido pelo operador humano, em terminal nativo do Ubuntu; não executado nem reproduzido pelo Codex nesta consolidação:** todas as execuções pytest abaixo utilizaram `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, `-W error` e `-p no:cacheprovider`.

| Verificação do operador | Resultado fornecido | Retorno fornecido |
| --- | --- | ---: |
| `tests/test_dashboard_api.py::test_health` | **1 passed in 0.39s** | 0 |
| `tests/test_dashboard_api.py` | **72 passed in 1.38s** | 0 |
| Suíte Python completa | **921 passed in 9.04s** | 0 |
| Firefox | **Mozilla Firefox 157.0.1**, com avisos de namespace de montagem do Snap | 0 |
| `git diff --check HEAD` | Sem saída | Não informado separadamente |
| HEAD | `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274` | Não informado separadamente |

O operador informou que `git status --short` apresentou exclusivamente:

```text
?? docs/I5B_AUTHORIZATION.md
?? docs/I5B_IMPLEMENTATION_REPORT.md
?? docs/I5B_PLAN.md
?? docs/I5B_PLAN_draft.md
```

Os avisos de namespace do Snap foram relatados juntamente com o retorno 0 da consulta de versão do Firefox no terminal nativo. Não são apresentados como diagnóstico confirmado da falha anterior do Codex.

### Decisão humana e veredito consolidado

| Categoria | Veredito | Origem / alcance |
| --- | --- | --- |
| Execução original do Codex | **INCOMPLETE** | Evidências originais acima preservadas integralmente: 57 marcações de aprovação, sem resumo final, interrupção preventiva e retorno -9 |
| Validação complementar do operador | **PASSED** | Resultados fornecidos pelo operador no terminal nativo, incluindo 921 testes aprovados e versão do Firefox confirmada |
| **CP-0 consolidado** | **PASSED** | Decisão arquitetural expressa do operador, combinando as verificações originais de baseline/integridade com as evidências complementares fornecidas |

**CP-0 encerrado documentalmente como PASSED por decisão humana.** A classificação original do Codex não foi convertida em execução aprovada; os resultados do operador não são comandos executados pelo agente. As seções anteriores, inclusive o cabeçalho que registrava o veredito então vigente e a recomendação de aguardar decisão, permanecem como histórico integral da execução incompleta. Esta seção registra a decisão posterior que estabelece o veredito consolidado atual.

**Causa raiz da interrupção no Codex: não confirmada.** Não se atribui conclusivamente a causa ao sandbox, asyncio, AnyIO ou outro componente. **Nenhuma correção de código ou alteração ambiental foi necessária para encerrar este checkpoint**, conforme decisão do operador; nenhuma foi realizada pelo agente. A falha original da consulta ao Firefox também permanece documentada como evidência daquela execução, separada do resultado posterior fornecido.

### Limites e gate do próximo checkpoint

Nenhuma suíte pytest foi reexecutada nesta consolidação. Código, testes, dependências, configurações, planejamentos, autorização e demais documentos históricos permanecem preservados; versão `0.5.0`, HEAD `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274` e `experimental_evaluation = not_evaluated` mantidos. Nenhuma avaliação experimental foi concluída.

**CP-1A continua não autorizado.** O encerramento PASSED do CP-0 não autoriza resolução de dependências, consulta ao registro npm, instalação ou implementação. A abertura de CP-1A depende de autorização humana específica posterior. Não houve acesso a dados privados/gravações, stage, commit, fetch, pull ou push.

### Conferência documental desta consolidação (observado diretamente pelo Codex)

- Acréscimo exclusivo a `docs/I5B_IMPLEMENTATION_REPORT.md`; todos os bytes do relatório anterior permanecem como prefixo integral, sem reescrita.
- 70/70 arquivos protegidos mantêm os hashes do snapshot original e os hashes conferidos antes deste acréscimo; `docs/I5B_AUTHORIZATION.md` também permaneceu byte a byte intacto.
- `git diff --check HEAD` retornou 0, sem saída; HEAD preservado; stage vazio; `git status --short` mantém exclusivamente os quatro documentos não rastreados esperados listados acima.
- Nenhum teste foi executado; as evidências pytest e Firefox desta seção são exclusivamente fornecidas pelo operador humano.

## CP-1A — Abertura e persistência prévia às consultas (2026-12-11)

**Estado inicial: em execução; proposta ainda não avaliada.** Autorização exclusiva de CP-1A acrescentada a `docs/I5B_AUTHORIZATION.md` antes de consultar o registro. Aplicado Progressive Disclosure: AGENTS, seção 7 e CP-1A do plano definitivo, autorização histórica CP-0 e registro CP-0 (incluindo fechamento complementar PASSED) consultados. Outros documentos não foram necessários nesta abertura.

**Observado antes das consultas:** `main`, HEAD `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`, stage vazio e **70/70 hashes protegidos idênticos ao CP-0**. Baseline de runtime/navegadores/testes aceita conforme CP-0; nenhum pytest executado no CP-1A. Os 921 testes aprovados são evidência fornecida pelo operador, não reexecutada pelo agente.

**Preservação dos históricos neste checkpoint:** prefixo original da autorização: 5212 bytes, SHA-256 `033620adcd52b0b89398a29b096e2c8275baf60dbd76a17b62be4ee8123e0259`; prefixo original do relatório: 37814 bytes, SHA-256 `2175ad1cfcbc1ac4a190cf77a0db9683fb111876bcb117f91c174b2a64f64741`. Esses prefixos devem permanecer integrais após os acréscimos.

**Escopo:** avaliar metadados públicos e produzir proposta para aprovação humana; nenhuma instalação, script de terceiro, criação de frontend/package.json/lockfile ou avanço ao CP-1B. Resultados de consultas e decisões serão persistidos abaixo progressivamente. Inferências por metadados não substituem resolução transitiva, instalação, testes ou build.

### Primeira tentativa de consulta — erro de configuração npm local

Comando (nenhum metadado de pacote recebido):

```bash
npm view react@latest version engines peerDependencies peerDependenciesMeta dependencies license deprecated dist-tags --json --registry=https://registry.npmjs.org --fetch-retries=0 --fetch-timeout=15000 --logs-max=0 --cache=/tmp/neuropilot-cp1a-npm-cache --userconfig=/dev/null --globalconfig=/dev/null
```

Retorno 1, antes da consulta ao registro:

```text
Exit prior to config file resolving
cause
double-loading config "/dev/null" as "global", previously loaded as "user"
```

A combinação apontava dois papéis de configuração para o mesmo arquivo. Correção do comando de consulta: manter `--userconfig=/dev/null` e apontar `--globalconfig` para um caminho temporário inexistente (sem criá-lo), evitando ler configurações privadas. Nenhuma configuração npm, pacote ou arquivo de aplicação foi alterado. O cache de consulta, se necessário, usa somente diretório temporário fora do repositório; logs npm desativados. Este erro local não comprova bloqueio do registro nem incompatibilidade de pacote.

### Acesso ao registro e autorização de rede

A primeira consulta corrigida, no ambiente restrito, retornou `EAI_AGAIN`: `getaddrinfo EAI_AGAIN registry.npmjs.org`, antes de receber metadados de React. Foi solicitada autorização apropriada para repetir exclusivamente `npm view` com acesso de rede; a repetição autorizada retornou código 0 em 0,658 s. Não se usou outro canal para contornar o bloqueio.

React observado nessa primeira consulta bem-sucedida: `latest = 19.3.1`, `engines.node = >=0.10.0`, licença MIT; tags beta/rc/canary/experimental presentes não são candidatas estáveis desta proposta. Os lotes abaixo persistem os documentos JSON completos dos campos solicitados, com versões efetivamente consultadas e metadados de cada candidato. Ausência de um campo no JSON do npm significa campo não declarado nessa consulta, não garantia de compatibilidade.

### Protocolo dos lotes de metadados públicos

Para cada especificador `PACOTE` abaixo, comando `npm view PACOTE version engines peerDependencies peerDependenciesMeta dependencies license deprecated --json --registry=https://registry.npmjs.org --fetch-retries=0 --fetch-timeout=15000 --logs-max=0 --cache=/tmp/neuropilot-cp1a-npm-cache --userconfig=/dev/null --globalconfig=/tmp/neuropilot-cp1a-no-global-npmrc`, com a autorização de acesso de rede de leitura. `@latest` identifica a tag estável consultada; o campo `version` registra a versão concreta recebida. Licença declarada não substitui revisão jurídica; a consulta não instala pacotes nem resolve uma árvore transitiva. Campos de engines/peers opcionais ausentes permanecem não declarados.


### Lote 1 — núcleo, build e CSS

**`react@latest`**, retorno 0, 0.341450377 s:

```json
{
  "version": "19.3.1",
  "engines": {
    "node": ">=0.10.0"
  },
  "license": "MIT"
}
```

**`react-dom@latest`**, retorno 0, 3.440310793 s:

```json
{
  "version": "19.3.1",
  "peerDependencies": {
    "react": "^19.3.1"
  },
  "dependencies": {
    "scheduler": "^0.28.0"
  },
  "license": "MIT"
}
```

**`react-router-dom@latest`**, retorno 0, 0.503066712 s:

```json
{
  "version": "7.18.7",
  "engines": {
    "node": ">=20.0.0"
  },
  "peerDependencies": {
    "react": ">=18",
    "react-dom": ">=18"
  },
  "dependencies": {
    "react-router": "7.18.7"
  },
  "license": "MIT"
}
```

**`typescript@latest`**, retorno 0, 1.418838739 s:

```json
{
  "version": "7.0.2",
  "engines": {
    "node": ">=16.20.0"
  },
  "dependencies": {
    "@typescript/typescript-aix-ppc64": "7.0.2",
    "@typescript/typescript-linux-arm": "7.0.2",
    "@typescript/typescript-linux-x64": "7.0.2",
    "@typescript/typescript-sunos-x64": "7.0.2",
    "@typescript/typescript-win32-x64": "7.0.2",
    "@typescript/typescript-darwin-x64": "7.0.2",
    "@typescript/typescript-netbsd-x64": "7.0.2",
    "@typescript/typescript-freebsd-x64": "7.0.2",
    "@typescript/typescript-linux-arm64": "7.0.2",
    "@typescript/typescript-linux-ppc64": "7.0.2",
    "@typescript/typescript-linux-s390x": "7.0.2",
    "@typescript/typescript-openbsd-x64": "7.0.2",
    "@typescript/typescript-win32-arm64": "7.0.2",
    "@typescript/typescript-darwin-arm64": "7.0.2",
    "@typescript/typescript-netbsd-arm64": "7.0.2",
    "@typescript/typescript-freebsd-arm64": "7.0.2",
    "@typescript/typescript-linux-loong64": "7.0.2",
    "@typescript/typescript-linux-riscv64": "7.0.2",
    "@typescript/typescript-openbsd-arm64": "7.0.2",
    "@typescript/typescript-linux-mips64el": "7.0.2"
  },
  "license": "Apache-2.0"
}
```

**`vite@latest`**, retorno 0, 1.478903826 s:

```json
{
  "version": "8.4.2",
  "engines": {
    "node": "^20.19.0 || >=22.12.0"
  },
  "peerDependencies": {
    "tsx": "^4.8.1",
    "jiti": ">=1.21.0",
    "less": "^4.0.0",
    "sass": "^1.70.0",
    "yaml": "^2.4.2",
    "stylus": ">=0.54.8",
    "terser": "^5.16.0",
    "esbuild": "^0.27.0 || ^0.28.0",
    "sugarss": "^5.0.0",
    "@types/node": "^20.19.0 || >=22.12.0",
    "sass-embedded": "^1.70.0",
    "@vitejs/devtools": "^0.7.1 || ^0.8.0 || ^0.9.0"
  },
  "peerDependenciesMeta": {
    "tsx": {
      "optional": true
    },
    "jiti": {
      "optional": true
    },
    "less": {
      "optional": true
    },
    "sass": {
      "optional": true
    },
    "yaml": {
      "optional": true
    },
    "stylus": {
      "optional": true
    },
    "terser": {
      "optional": true
    },
    "esbuild": {
      "optional": true
    },
    "sugarss": {
      "optional": true
    },
    "@types/node": {
      "optional": true
    },
    "sass-embedded": {
      "optional": true
    },
    "@vitejs/devtools": {
      "optional": true
    }
  },
  "dependencies": {
    "postcss": "^8.5.34",
    "rolldown": "~1.4.0",
    "picomatch": "^4.0.7",
    "tinyglobby": "^0.2.17",
    "lightningcss": "^1.33.0"
  },
  "license": "MIT"
}
```

**`@vitejs/plugin-react@latest`**, retorno 0, 2.970306094 s:

```json
{
  "version": "6.3.1",
  "engines": {
    "node": "^20.19.0 || >=22.12.0"
  },
  "peerDependencies": {
    "vite": "^8.0.0",
    "oxc-transform-react": ">=0.152.0 <0.157.0",
    "@rolldown/plugin-babel": "^0.1.7 || ^0.2.0 || ^0.3.0",
    "babel-plugin-react-compiler": "^1.0.0"
  },
  "peerDependenciesMeta": {
    "oxc-transform-react": {
      "optional": true
    },
    "@rolldown/plugin-babel": {
      "optional": true
    },
    "babel-plugin-react-compiler": {
      "optional": true
    }
  },
  "dependencies": {
    "@rolldown/pluginutils": "^1.1.1"
  },
  "license": "MIT"
}
```

**`vitest@latest`**, retorno 0, 2.521595806 s:

```json
{
  "version": "5.1.2",
  "engines": {
    "node": "^22.12.0 || ^24.0.0 || >=26.0.0"
  },
  "peerDependencies": {
    "vite": "^6.4.0 || ^7.0.0 || ^8.0.0",
    "jsdom": "*",
    "happy-dom": "*",
    "@vitest/ui": "5.1.2",
    "@types/node": "^22.0.0 || >=24.0.0",
    "@edge-runtime/vm": "*",
    "@opentelemetry/api": "^1.9.0",
    "@vitest/coverage-v8": "5.1.2",
    "@vitest/browser-preview": "5.1.2",
    "@vitest/coverage-istanbul": "5.1.2",
    "@vitest/browser-playwright": "5.1.2",
    "@vitest/browser-webdriverio": "^5.0.0-beta.5 || >=5.0.0"
  },
  "peerDependenciesMeta": {
    "vite": {
      "optional": false
    },
    "jsdom": {
      "optional": true
    },
    "happy-dom": {
      "optional": true
    },
    "@vitest/ui": {
      "optional": true
    },
    "@types/node": {
      "optional": true
    },
    "@edge-runtime/vm": {
      "optional": true
    },
    "@opentelemetry/api": {
      "optional": true
    },
    "@vitest/coverage-v8": {
      "optional": true
    },
    "@vitest/browser-preview": {
      "optional": true
    },
    "@vitest/coverage-istanbul": {
      "optional": true
    },
    "@vitest/browser-playwright": {
      "optional": true
    },
    "@vitest/browser-webdriverio": {
      "optional": true
    }
  },
  "dependencies": {
    "chai": "^6.3.0",
    "obug": "^3.0.0",
    "std-env": "^4.3.0",
    "tinyexec": "^1.3.1",
    "picomatch": "^4.0.7",
    "tinybench": "^6.2.3",
    "tinyglobby": "^0.2.17",
    "@types/chai": "^5.2.2",
    "expect-type": "^1.4.0",
    "magic-string": "^1.4.5",
    "@vitest/mocker": "5.1.2",
    "es-module-lexer": "^2.3.2",
    "why-is-node-running": "3.2.1"
  },
  "license": "MIT"
}
```

**`tailwindcss@latest`**, retorno 0, 4.258305753 s:

```json
{
  "version": "4.3.5",
  "license": "MIT"
}
```


### Lote 2 — CSS, primitivos acessíveis e utilitários

**`@tailwindcss/vite@latest`**, retorno 0:

```json
{
  "version": "4.3.5",
  "peerDependencies": {
    "vite": "^5.2.0 || ^6 || ^7 || ^8"
  },
  "dependencies": {
    "tailwindcss": "4.3.5",
    "@tailwindcss/node": "4.3.5",
    "@tailwindcss/oxide": "4.3.5"
  },
  "license": "MIT"
}
```

**`@radix-ui/react-tabs@latest`**, retorno 0:

```json
{
  "version": "1.2.4",
  "peerDependencies": {
    "react": "^16.8 || ^17.0 || ^18.0 || ^19.0 || ^19.0.0-rc",
    "react-dom": "^16.8 || ^17.0 || ^18.0 || ^19.0 || ^19.0.0-rc",
    "@types/react": "*",
    "@types/react-dom": "*"
  },
  "peerDependenciesMeta": {
    "@types/react": {
      "optional": true
    },
    "@types/react-dom": {
      "optional": true
    }
  },
  "dependencies": {
    "@radix-ui/utils": "0.0.5",
    "@radix-ui/react-id": "1.1.6",
    "@radix-ui/react-context": "1.3.2",
    "@radix-ui/react-presence": "1.1.13",
    "@radix-ui/react-direction": "1.2.2",
    "@radix-ui/react-primitive": "2.2.3",
    "@radix-ui/react-roving-focus": "1.2.4",
    "@radix-ui/react-use-controllable-state": "1.3.3"
  },
  "license": "MIT"
}
```

**`@radix-ui/react-select@latest`**, retorno 0:

```json
{
  "version": "2.4.4",
  "peerDependencies": {
    "react": "^16.8 || ^17.0 || ^18.0 || ^19.0 || ^19.0.0-rc",
    "react-dom": "^16.8 || ^17.0 || ^18.0 || ^19.0 || ^19.0.0-rc",
    "@types/react": "*",
    "@types/react-dom": "*"
  },
  "peerDependenciesMeta": {
    "@types/react": {
      "optional": true
    },
    "@types/react-dom": {
      "optional": true
    }
  },
  "dependencies": {
    "@radix-ui/utils": "0.0.5",
    "@radix-ui/react-id": "1.1.6",
    "react-remove-scroll": "^2.7.2",
    "@radix-ui/react-slot": "1.5.3",
    "@radix-ui/react-popper": "1.4.3",
    "@radix-ui/react-portal": "1.2.3",
    "@radix-ui/react-context": "1.3.2",
    "@radix-ui/react-presence": "1.1.13",
    "@radix-ui/react-direction": "1.2.2",
    "@radix-ui/react-primitive": "2.2.3",
    "@radix-ui/react-collection": "1.2.3",
    "@radix-ui/react-focus-scope": "1.3.4",
    "@radix-ui/react-compose-refs": "1.1.7",
    "@radix-ui/react-focus-guards": "1.2.2",
    "@radix-ui/react-visually-hidden": "1.2.16",
    "@radix-ui/react-use-callback-ref": "1.1.7",
    "@radix-ui/react-dismissable-layer": "1.2.4",
    "@radix-ui/react-use-layout-effect": "1.1.6",
    "@radix-ui/react-use-controllable-state": "1.3.3"
  },
  "license": "MIT"
}
```

**`@radix-ui/react-tooltip@latest`**, retorno 0:

```json
{
  "version": "1.4.4",
  "peerDependencies": {
    "react": "^16.8 || ^17.0 || ^18.0 || ^19.0 || ^19.0.0-rc",
    "react-dom": "^16.8 || ^17.0 || ^18.0 || ^19.0 || ^19.0.0-rc",
    "@types/react": "*",
    "@types/react-dom": "*"
  },
  "peerDependenciesMeta": {
    "@types/react": {
      "optional": true
    },
    "@types/react-dom": {
      "optional": true
    }
  },
  "dependencies": {
    "@radix-ui/utils": "0.0.5",
    "@radix-ui/react-id": "1.1.6",
    "@radix-ui/react-slot": "1.5.3",
    "@radix-ui/react-popper": "1.4.3",
    "@radix-ui/react-portal": "1.2.3",
    "@radix-ui/react-context": "1.3.2",
    "@radix-ui/react-presence": "1.1.13",
    "@radix-ui/react-primitive": "2.2.3",
    "@radix-ui/react-focus-scope": "1.3.4",
    "@radix-ui/react-compose-refs": "1.1.7",
    "@radix-ui/react-visually-hidden": "1.2.16",
    "@radix-ui/react-dismissable-layer": "1.2.4",
    "@radix-ui/react-use-layout-effect": "1.1.6",
    "@radix-ui/react-use-controllable-state": "1.3.3"
  },
  "license": "MIT"
}
```

**`@radix-ui/react-dialog@latest`**, retorno 0:

```json
{
  "version": "1.3.4",
  "peerDependencies": {
    "react": "^16.8 || ^17.0 || ^18.0 || ^19.0 || ^19.0.0-rc",
    "react-dom": "^16.8 || ^17.0 || ^18.0 || ^19.0 || ^19.0.0-rc",
    "@types/react": "*",
    "@types/react-dom": "*"
  },
  "peerDependenciesMeta": {
    "@types/react": {
      "optional": true
    },
    "@types/react-dom": {
      "optional": true
    }
  },
  "dependencies": {
    "@radix-ui/utils": "0.0.5",
    "@radix-ui/react-id": "1.1.6",
    "react-remove-scroll": "^2.7.2",
    "@radix-ui/react-slot": "1.5.3",
    "@radix-ui/react-portal": "1.2.3",
    "@radix-ui/react-context": "1.3.2",
    "@radix-ui/react-presence": "1.1.13",
    "@radix-ui/react-primitive": "2.2.3",
    "@radix-ui/react-focus-scope": "1.3.4",
    "@radix-ui/react-compose-refs": "1.1.7",
    "@radix-ui/react-focus-guards": "1.2.2",
    "@radix-ui/react-dismissable-layer": "1.2.4",
    "@radix-ui/react-use-layout-effect": "1.1.6",
    "@radix-ui/react-use-controllable-state": "1.3.3"
  },
  "license": "MIT"
}
```

**`lucide-react@latest`**, retorno 0:

```json
{
  "version": "1.89.0",
  "peerDependencies": {
    "react": "^16.5.1 || ^17.0.0 || ^18.0.0 || ^19.0.0",
    "@types/react": "*"
  },
  "peerDependenciesMeta": {
    "@types/react": {
      "optional": true
    }
  },
  "license": "ISC"
}
```

**`clsx@latest`**, retorno 0:

```json
{
  "version": "2.1.1",
  "engines": {
    "node": ">=6"
  },
  "license": "MIT"
}
```

**`tailwind-merge@latest`**, retorno 0:

```json
{
  "version": "3.7.3",
  "license": "MIT"
}
```

**`class-variance-authority@latest`**, retorno 0:

```json
{
  "version": "0.7.1",
  "dependencies": {
    "clsx": "^2.1.1"
  },
  "license": "Apache-2.0"
}
```


### Lote 3 — testes, DOM e acessibilidade

**`@testing-library/react@latest`**, retorno 0:

```json
{
  "version": "16.3.3",
  "engines": {
    "node": ">=18"
  },
  "peerDependencies": {
    "react": "^18.0.0 || ^19.0.0",
    "react-dom": "^18.0.0 || ^19.0.0",
    "@types/react": "^18.0.0 || ^19.0.0",
    "@types/react-dom": "^18.0.0 || ^19.0.0",
    "@testing-library/dom": "^10.0.0"
  },
  "peerDependenciesMeta": {
    "@types/react": {
      "optional": true
    },
    "@types/react-dom": {
      "optional": true
    }
  },
  "dependencies": {
    "@babel/runtime": "^7.12.5"
  },
  "license": "MIT"
}
```

**`@testing-library/dom@latest`**, retorno 0:

```json
{
  "version": "10.4.2",
  "engines": {
    "node": ">=18"
  },
  "dependencies": {
    "lz-string": "^1.5.0",
    "aria-query": "5.3.0",
    "picocolors": "1.1.1",
    "pretty-format": "^27.0.2",
    "@babel/runtime": "^7.12.5",
    "@babel/code-frame": "^7.10.4",
    "@types/aria-query": "^5.0.1",
    "dom-accessibility-api": "^0.5.9"
  },
  "license": "MIT"
}
```

**`@testing-library/jest-dom@latest`**, retorno 0:

```json
{
  "version": "8.0.0",
  "engines": {
    "npm": ">=6",
    "node": ">=22",
    "yarn": ">=1"
  },
  "peerDependencies": {
    "vitest": ">=5 <6",
    "@testing-library/dom": ">=10 <11"
  },
  "peerDependenciesMeta": {
    "vitest": {
      "optional": true
    }
  },
  "dependencies": {
    "redent": "^3.0.0",
    "aria-query": "^5.0.0",
    "css.escape": "^1.5.1",
    "picocolors": "^1.1.1",
    "@adobe/css-tools": "^4.4.0",
    "dom-accessibility-api": "^0.6.3"
  },
  "license": "MIT"
}
```

**`@testing-library/user-event@latest`**, retorno 0:

```json
{
  "version": "14.6.15",
  "engines": {
    "npm": ">=6",
    "node": ">=12"
  },
  "peerDependencies": {
    "@testing-library/dom": ">=7.21.4"
  },
  "dependencies": {},
  "license": "MIT"
}
```

**`jsdom@latest`**, retorno 0:

```json
{
  "version": "31.2.0",
  "engines": {
    "node": "^22.22.2 || ^24.15.0 || >=26.0.0"
  },
  "peerDependencies": {
    "@napi-rs/canvas": "^1.0.13"
  },
  "peerDependenciesMeta": {
    "@napi-rs/canvas": {
      "optional": true
    }
  },
  "dependencies": {
    "saxes": "^6.0.0",
    "bcp-47": "^3.0.1",
    "parse5": "^8.1.1",
    "undici": "^8.14.1",
    "data-urls": "^8.0.0",
    "lru-cache": "^11.6.0",
    "decimal.js": "^10.6.0",
    "whatwg-url": "^17.3.1",
    "bcp-47-match": "^3.0.0",
    "tough-cookie": "^6.1.0",
    "@exodus/bytes": "^1.16.0",
    "whatwg-mimetype": "^5.0.0",
    "w3c-xmlserializer": "^6.0.0",
    "webidl-conversions": "^8.0.1",
    "xml-name-validator": "^5.0.0",
    "parse5-parser-stream": "^8.1.1",
    "html-encoding-sniffer": "^7.0.0",
    "is-potential-custom-element-name": "^1.0.1"
  },
  "license": "MIT"
}
```

**`happy-dom@latest`**, retorno 0:

```json
{
  "version": "21.0.4",
  "engines": {
    "node": ">=20.0.0"
  },
  "dependencies": {
    "ws": "^8.21.0",
    "entities": "^7.0.1",
    "@types/ws": "^8.18.1",
    "@types/node": ">=20.0.0",
    "whatwg-mimetype": "^3.0.0",
    "buffer-image-size": "^0.6.4",
    "@types/whatwg-mimetype": "^3.0.2"
  },
  "license": "MIT"
}
```

**`vitest-axe@latest`**, retorno 0:

```json
{
  "version": "0.1.0",
  "peerDependencies": {
    "vitest": ">=0.16.0"
  },
  "dependencies": {
    "chalk": "^5.0.1",
    "redent": "^3.0.0",
    "axe-core": "^4.4.2",
    "lodash-es": "^4.17.21",
    "aria-query": "^5.0.0",
    "dom-accessibility-api": "^0.5.14"
  },
  "license": "MIT"
}
```

**`axe-core@latest`**, retorno 0:

```json
{
  "version": "4.14.1",
  "engines": {
    "node": ">=4"
  },
  "license": "MPL-2.0"
}
```

**`@playwright/test@latest`**, retorno 0:

```json
{
  "version": "1.66.0",
  "engines": {
    "node": ">=20"
  },
  "dependencies": {
    "playwright": "1.66.0"
  },
  "license": "Apache-2.0"
}
```

### Nota de coleta do lote 4

A consulta ampla de @types/node na major 22 com todos os campos devolveu várias versões e ultrapassou o limite de saída da ferramenta. O parser local recusou o texto truncado; isso não é erro do pacote nem conflito de engines. A coleta será refeita consultando primeiro apenas as versões e depois uma versão exata, sem tratar JSON parcial como evidência. Nenhum script de pacote foi executado.


### Lote 4 — versões exatas, alternativas estáveis e peers dos gráficos

A consulta de versões de @types/node@22 (retorno 0) identificou 22.20.8 como última versão listada da major; avalia-se 22.18.13 para alinhar os tipos à minor 22.18 do runtime aprovado.

**`recharts@latest`**, retorno 0:

```json
{
  "version": "3.11.3",
  "engines": {
    "node": ">=18"
  },
  "peerDependencies": {
    "react": "^16.8.0 || ^17.0.0 || ^18.0.0 || ^19.0.0",
    "react-is": "^16.8.0 || ^17.0.0 || ^18.0.0 || ^19.0.0",
    "react-dom": "^16.0.0 || ^17.0.0 || ^18.0.0 || ^19.0.0",
    "@types/react": "*"
  },
  "peerDependenciesMeta": {
    "@types/react": {
      "optional": true
    }
  },
  "dependencies": {
    "immer": "^11.1.8",
    "reselect": "5.2.0",
    "es-toolkit": "^1.39.3",
    "react-redux": "8.x.x || 9.x.x",
    "eventemitter3": "^5.0.1",
    "tiny-invariant": "^1.3.3",
    "victory-vendor": "^38.1.1",
    "@reduxjs/toolkit": "^1.9.0 || 2.x.x",
    "decimal.js-light": "^2.5.1",
    "use-sync-external-store": "^1.2.2"
  },
  "license": "MIT"
}
```

**`shadcn@latest`**, retorno 0:

```json
{
  "version": "4.24.1",
  "engines": {
    "node": ">=20.18.1"
  },
  "dependencies": {
    "cn": "^0.2.4",
    "ora": "^8.2.0",
    "zod": "^4.2.0",
    "diff": "^8.0.2",
    "open": "^11.0.4",
    "execa": "^9.6.0",
    "kleur": "^4.1.5",
    "socks": "^2.8.8",
    "dedent": "^1.6.0",
    "recast": "^0.23.11",
    "undici": "^7.30.1",
    "postcss": "^8.5.23",
    "prompts": "^2.4.2",
    "fs-extra": "^11.3.1",
    "ts-morph": "^28.0.0",
    "commander": "^14.0.0",
    "deepmerge": "^4.3.1",
    "fast-glob": "^3.3.3",
    "fuzzysort": "^3.1.0",
    "@babel/core": "^7.28.0",
    "browserslist": "^4.29.3",
    "@babel/parser": "^7.28.0",
    "tsconfig-paths": "^4.2.0",
    "@dotenvx/dotenvx": "^1.48.4",
    "@shadcn/registry": "0.3.1",
    "stringify-object": "^5.0.0",
    "postcss-selector-parser": "^7.1.6",
    "@babel/preset-typescript": "^7.27.1",
    "validate-npm-package-name": "^7.0.1",
    "@modelcontextprotocol/server": "^2.3.1",
    "@types/validate-npm-package-name": "^4.0.2",
    "@babel/plugin-transform-typescript": "^7.28.0"
  },
  "license": "MIT"
}
```

**`@types/react@latest`**, retorno 0:

```json
{
  "version": "19.3.3",
  "peerDependencies": {},
  "dependencies": {
    "csstype": "^3.2.2"
  },
  "license": "MIT"
}
```

**`@types/react-dom@latest`**, retorno 0:

```json
{
  "version": "19.3.0",
  "peerDependencies": {
    "@types/react": "^19.3.0"
  },
  "dependencies": {},
  "license": "MIT"
}
```

**`@types/node@22.18.13`**, retorno 0:

```json
{
  "version": "22.18.13",
  "peerDependencies": {},
  "dependencies": {
    "undici-types": "~6.21.0"
  },
  "license": "MIT"
}
```

**`typescript@5.9.3`**, retorno 0:

```json
{
  "version": "5.9.3",
  "engines": {
    "node": ">=14.17"
  },
  "license": "Apache-2.0"
}
```

**`react@18.3.1`**, retorno 0:

```json
{
  "version": "18.3.1",
  "engines": {
    "node": ">=0.10.0"
  },
  "dependencies": {
    "loose-envify": "^1.1.0"
  },
  "license": "MIT"
}
```

**`tailwindcss@3.4.19`**, retorno 0:

```json
{
  "version": "3.4.19",
  "engines": {
    "node": ">=14.0.0"
  },
  "dependencies": {
    "arg": "^5.0.2",
    "dlv": "^1.1.3",
    "jiti": "^1.21.7",
    "is-glob": "^4.0.3",
    "postcss": "^8.4.47",
    "resolve": "^1.22.8",
    "sucrase": "^3.35.0",
    "chokidar": "^3.6.0",
    "fast-glob": "^3.3.2",
    "lilconfig": "^3.1.3",
    "didyoumean": "^1.2.2",
    "micromatch": "^4.0.8",
    "picocolors": "^1.1.1",
    "postcss-js": "^4.0.1",
    "glob-parent": "^6.0.2",
    "object-hash": "^3.0.0",
    "normalize-path": "^3.0.0",
    "postcss-import": "^15.1.0",
    "postcss-nested": "^6.2.0",
    "@alloc/quick-lru": "^5.2.0",
    "postcss-load-config": "^4.0.2 || ^5.0 || ^6.0",
    "postcss-selector-parser": "^6.1.2"
  },
  "license": "MIT"
}
```

**`jsdom@27.2.0`**, retorno 0:

```json
{
  "version": "27.2.0",
  "engines": {
    "node": "^20.19.0 || ^22.12.0 || >=24.0.0"
  },
  "peerDependencies": {
    "canvas": "^3.0.0"
  },
  "peerDependenciesMeta": {
    "canvas": {
      "optional": true
    }
  },
  "dependencies": {
    "ws": "^8.18.3",
    "saxes": "^6.0.0",
    "parse5": "^8.0.0",
    "cssstyle": "^5.3.3",
    "data-urls": "^6.0.0",
    "decimal.js": "^10.6.0",
    "whatwg-url": "^15.1.0",
    "symbol-tree": "^3.2.4",
    "tough-cookie": "^6.0.0",
    "@acemir/cssom": "^0.9.23",
    "whatwg-encoding": "^3.1.1",
    "whatwg-mimetype": "^4.0.0",
    "http-proxy-agent": "^7.0.2",
    "https-proxy-agent": "^7.0.6",
    "w3c-xmlserializer": "^5.0.0",
    "webidl-conversions": "^8.0.0",
    "xml-name-validator": "^5.0.0",
    "html-encoding-sniffer": "^4.0.0",
    "@asamuzakjp/dom-selector": "^6.7.4",
    "is-potential-custom-element-name": "^1.0.1"
  },
  "license": "MIT"
}
```

**`react-is@latest`**, retorno 0:

```json
{
  "version": "19.3.1",
  "license": "MIT"
}
```


### Lote 5 — verificações focadas em tipos, roteamento, tooling e navegador

Neste lote o campo typeScriptVersion foi solicitado adicionalmente. São verificações pontuais, não resolução completa da árvore transitiva.

**`react-router@7.18.7`**, retorno 0:

```json
{
  "version": "7.18.7",
  "engines": {
    "node": ">=20.0.0"
  },
  "peerDependencies": {
    "react": ">=18",
    "react-dom": ">=18",
    "@types/react": ">=18"
  },
  "peerDependenciesMeta": {
    "react-dom": {
      "optional": true
    },
    "@types/react": {
      "optional": true
    }
  },
  "dependencies": {
    "cookie": "^1.0.1",
    "set-cookie-parser": "^2.6.0"
  },
  "license": "MIT"
}
```

**`playwright@1.66.0`**, retorno 0:

```json
{
  "version": "1.66.0",
  "engines": {
    "node": ">=20"
  },
  "dependencies": {
    "playwright-core": "1.66.0"
  },
  "license": "Apache-2.0"
}
```

**`playwright-core@1.66.0`**, retorno 0:

```json
{
  "version": "1.66.0",
  "engines": {
    "node": ">=20"
  },
  "license": "Apache-2.0"
}
```

**`@tailwindcss/node@4.3.5`**, retorno 0:

```json
{
  "version": "4.3.5",
  "dependencies": {
    "jiti": "^2.7.0",
    "tailwindcss": "4.3.5",
    "lightningcss": "1.33.0",
    "magic-string": "^1.1.0",
    "source-map-js": "^1.2.1",
    "enhanced-resolve": "^5.24.5",
    "@jridgewell/remapping": "^2.3.5"
  },
  "license": "MIT"
}
```

**`@tailwindcss/oxide@4.3.5`**, retorno 0:

```json
{
  "version": "4.3.5",
  "engines": {
    "node": ">= 20"
  },
  "license": "MIT"
}
```

**`rolldown@1.4.0`**, retorno 0:

```json
{
  "version": "1.4.0",
  "engines": {
    "node": "^20.19.0 || >=22.12.0"
  },
  "dependencies": {
    "@oxc-project/types": "=0.161.0",
    "@rolldown/pluginutils": "^1.0.0"
  },
  "license": "MIT"
}
```

**`@types/react@19.3.3`**, retorno 0:

```json
{
  "version": "19.3.3",
  "peerDependencies": {},
  "dependencies": {
    "csstype": "^3.2.2"
  },
  "license": "MIT",
  "typeScriptVersion": "5.6"
}
```

**`@types/node@22.18.13`**, retorno 0:

```json
{
  "version": "22.18.13",
  "peerDependencies": {},
  "dependencies": {
    "undici-types": "~6.21.0"
  },
  "license": "MIT",
  "typeScriptVersion": "5.2"
}
```

### Consulta complementar de documentação

A consulta npm view tailwind-merge@3.7.3 readme --json retornou 0, mas sem conteúdo JSON utilizável; o campo não foi tratado como evidência de suporte a classes CSS. Documentação web oficial consultada somente em leitura: [instalação manual shadcn/ui](https://ui.shadcn.com/docs/installation/manual), [navegadores Playwright](https://playwright.dev/docs/browsers), [compatibilidade Tailwind](https://tailwindcss.com/docs/compatibility) e [tailwind-merge](https://github.com/dcastil/tailwind-merge). Nenhum comando de instalação ou script mostrado por essas páginas foi executado. As fontes complementam os metadados, sem comprovar funcionamento no ambiente local.


### Conferência explícita de engines e peers da seleção direta

Comparação própria de faixas semver dos metadados consultados, sem instalar pacote semver nem executar código de candidatos. Escopo: somente engines Node/npm declaradas e peers entre os pacotes diretos selecionados; não é npm Arborist nem resolução transitiva. Todas as versões escolhidas são numéricas estáveis, sem campo deprecated declarado. Campo engines ausente não equivale a engine testada.

| Tipo | Pacote | Requisito | Faixa declarada | Versão proposta/alvo | Resultado |
| --- | --- | --- | --- | --- | --- |
| engine | `react` | `node` | `>=0.10.0` | `22.18.0` | compatível por metadados |
| peer | `react-dom` | `react` | `^19.3.1` | `19.3.1` | compatível por metadados |
| engine | `react-router-dom` | `node` | `>=20.0.0` | `22.18.0` | compatível por metadados |
| peer | `react-router-dom` | `react` | `>=18` | `19.3.1` | compatível por metadados |
| peer | `react-router-dom` | `react-dom` | `>=18` | `19.3.1` | compatível por metadados |
| engine | `recharts` | `node` | `>=18` | `22.18.0` | compatível por metadados |
| peer | `recharts` | `react` | `^16.8.0 || ^17.0.0 || ^18.0.0 || ^19.0.0` | `19.3.1` | compatível por metadados |
| peer | `recharts` | `react-is` | `^16.8.0 || ^17.0.0 || ^18.0.0 || ^19.0.0` | `19.3.1` | compatível por metadados |
| peer | `recharts` | `react-dom` | `^16.0.0 || ^17.0.0 || ^18.0.0 || ^19.0.0` | `19.3.1` | compatível por metadados |
| peer | `recharts` | `@types/react` | `*` | `19.3.3` | compatível por metadados |
| peer | `@radix-ui/react-dialog` | `react` | `^16.8 || ^17.0 || ^18.0 || ^19.0 || ^19.0.0-rc` | `19.3.1` | compatível por metadados |
| peer | `@radix-ui/react-dialog` | `react-dom` | `^16.8 || ^17.0 || ^18.0 || ^19.0 || ^19.0.0-rc` | `19.3.1` | compatível por metadados |
| peer | `@radix-ui/react-dialog` | `@types/react` | `*` | `19.3.3` | compatível por metadados |
| peer | `@radix-ui/react-dialog` | `@types/react-dom` | `*` | `19.3.0` | compatível por metadados |
| peer | `@radix-ui/react-select` | `react` | `^16.8 || ^17.0 || ^18.0 || ^19.0 || ^19.0.0-rc` | `19.3.1` | compatível por metadados |
| peer | `@radix-ui/react-select` | `react-dom` | `^16.8 || ^17.0 || ^18.0 || ^19.0 || ^19.0.0-rc` | `19.3.1` | compatível por metadados |
| peer | `@radix-ui/react-select` | `@types/react` | `*` | `19.3.3` | compatível por metadados |
| peer | `@radix-ui/react-select` | `@types/react-dom` | `*` | `19.3.0` | compatível por metadados |
| peer | `@radix-ui/react-tooltip` | `react` | `^16.8 || ^17.0 || ^18.0 || ^19.0 || ^19.0.0-rc` | `19.3.1` | compatível por metadados |
| peer | `@radix-ui/react-tooltip` | `react-dom` | `^16.8 || ^17.0 || ^18.0 || ^19.0 || ^19.0.0-rc` | `19.3.1` | compatível por metadados |
| peer | `@radix-ui/react-tooltip` | `@types/react` | `*` | `19.3.3` | compatível por metadados |
| peer | `@radix-ui/react-tooltip` | `@types/react-dom` | `*` | `19.3.0` | compatível por metadados |
| peer | `lucide-react` | `react` | `^16.5.1 || ^17.0.0 || ^18.0.0 || ^19.0.0` | `19.3.1` | compatível por metadados |
| peer | `lucide-react` | `@types/react` | `*` | `19.3.3` | compatível por metadados |
| engine | `clsx` | `node` | `>=6` | `22.18.0` | compatível por metadados |
| engine | `typescript` | `node` | `>=14.17` | `22.18.0` | compatível por metadados |
| engine | `vite` | `node` | `^20.19.0 || >=22.12.0` | `22.18.0` | compatível por metadados |
| peer | `vite` | `@types/node` | `^20.19.0 || >=22.12.0` | `22.18.13` | compatível por metadados |
| engine | `@vitejs/plugin-react` | `node` | `^20.19.0 || >=22.12.0` | `22.18.0` | compatível por metadados |
| peer | `@vitejs/plugin-react` | `vite` | `^8.0.0` | `8.4.2` | compatível por metadados |
| peer | `@tailwindcss/vite` | `vite` | `^5.2.0 || ^6 || ^7 || ^8` | `8.4.2` | compatível por metadados |
| peer | `@types/react-dom` | `@types/react` | `^19.3.0` | `19.3.3` | compatível por metadados |
| engine | `vitest` | `node` | `^22.12.0 || ^24.0.0 || >=26.0.0` | `22.18.0` | compatível por metadados |
| peer | `vitest` | `vite` | `^6.4.0 || ^7.0.0 || ^8.0.0` | `8.4.2` | compatível por metadados |
| peer | `vitest` | `jsdom` | `*` | `27.2.0` | compatível por metadados |
| peer | `vitest` | `@types/node` | `^22.0.0 || >=24.0.0` | `22.18.13` | compatível por metadados |
| engine | `jsdom` | `node` | `^20.19.0 || ^22.12.0 || >=24.0.0` | `22.18.0` | compatível por metadados |
| engine | `@testing-library/react` | `node` | `>=18` | `22.18.0` | compatível por metadados |
| peer | `@testing-library/react` | `react` | `^18.0.0 || ^19.0.0` | `19.3.1` | compatível por metadados |
| peer | `@testing-library/react` | `react-dom` | `^18.0.0 || ^19.0.0` | `19.3.1` | compatível por metadados |
| peer | `@testing-library/react` | `@types/react` | `^18.0.0 || ^19.0.0` | `19.3.3` | compatível por metadados |
| peer | `@testing-library/react` | `@types/react-dom` | `^18.0.0 || ^19.0.0` | `19.3.0` | compatível por metadados |
| peer | `@testing-library/react` | `@testing-library/dom` | `^10.0.0` | `10.4.2` | compatível por metadados |
| engine | `@testing-library/dom` | `node` | `>=18` | `22.18.0` | compatível por metadados |
| engine | `@testing-library/jest-dom` | `node` | `>=22` | `22.18.0` | compatível por metadados |
| engine | `@testing-library/jest-dom` | `npm` | `>=6` | `10.9.3` | compatível por metadados |
| peer | `@testing-library/jest-dom` | `vitest` | `>=5 <6` | `5.1.2` | compatível por metadados |
| peer | `@testing-library/jest-dom` | `@testing-library/dom` | `>=10 <11` | `10.4.2` | compatível por metadados |
| engine | `@testing-library/user-event` | `node` | `>=12` | `22.18.0` | compatível por metadados |
| engine | `@testing-library/user-event` | `npm` | `>=6` | `10.9.3` | compatível por metadados |
| peer | `@testing-library/user-event` | `@testing-library/dom` | `>=7.21.4` | `10.4.2` | compatível por metadados |
| engine | `axe-core` | `node` | `>=4` | `22.18.0` | compatível por metadados |
| engine | `@playwright/test` | `node` | `>=20` | `22.18.0` | compatível por metadados |

53 relações declaradas conferidas; zero incompatibilidades encontradas e zero peers obrigatórios diretos sem fornecedor na seleção. Peers opcionais não usados foram omitidos. Isso não valida peers, engines, licenças ou vulnerabilidades de toda a árvore transitiva.


## CP-1A — Proposta fechada para avaliação humana

**Veredito do CP-1A: PASSED — proposta pronta para avaliação humana.** Esse veredito significa somente que a seleção e suas justificativas foram documentadas a partir dos metadados públicos disponíveis. **Não significa instalação, resolução transitiva completa, build, testes frontend ou compatibilidade operacional aprovados.**

### Matriz de dependências diretas propostas

São **28 pacotes diretos**: **12 de produção** (código necessário ao bundle da SPA) e **16 de desenvolvimento** (tipos, compilação, CSS, testes e E2E condicional). Todas as versões serão exatas, sem ^/~ no package.json proposto. Engines, peers e opcionais não declarados foram registrados como ausentes nos JSONs, sem inferir suporte testado; nenhum pacote selecionado declarou deprecated nas respostas consultadas. Licenças abaixo são as declaradas pelos publicadores, sem auditoria das licenças transitivas.

| Pacote | Versão proposta | Categoria | Finalidade | Compatibilidade por metadados/documentação | Licença |
| --- | --- | --- | --- | --- | --- |
| `react` | `19.3.1` | produção | Base de componentes da SPA | Node >=0.10; atende aos peers React 19 | MIT |
| `react-dom` | `19.3.1` | produção | Renderização e testes de componentes | Peer React ^19.3.1 atendido exatamente | MIT |
| `react-router-dom` | `7.18.7` | produção | Rotas e parâmetros administrativos | Node >=20; peers React/DOM >=18 | MIT |
| `recharts` | `3.11.3` | produção | Gráficos de estatísticas já consolidadas | Node >=18; React/DOM/react-is 19 admitidos | MIT |
| `react-is` | `19.3.1` | produção | Peer obrigatório do Recharts | Mesmo patch de React 19.3.1 | MIT |
| `@radix-ui/react-dialog` | `1.3.4` | produção | Sheet acessível para navegação móvel | Peers React/DOM 19 e tipos opcionais atendidos | MIT |
| `@radix-ui/react-select` | `2.4.4` | produção | Filtros Select acessíveis | Peers React/DOM 19 e tipos opcionais atendidos | MIT |
| `@radix-ui/react-tooltip` | `1.4.4` | produção | Tooltips para ações/indicadores | Peers React/DOM 19 e tipos opcionais atendidos | MIT |
| `lucide-react` | `1.89.0` | produção | Ícones SVG locais selecionados | Peer React 19 admitido; tipos opcionais presentes | ISC |
| `clsx` | `2.1.1` | produção | Compor classes condicionais no helper cn local | Node >=6; importado diretamente pelo helper | MIT |
| `tailwind-merge` | `3.7.3` | produção | Resolver conflitos de classes no helper cn | Suporte documental a Tailwind 4.0–4.3 | MIT |
| `class-variance-authority` | `0.7.1` | produção | Variantes de Button/Badge, sem lógica de estado global | Depende de clsx ^2.1.1; pin direto atende | Apache-2.0 |
| `typescript` | `5.9.3` | desenvolvimento | Typecheck estrito, sem migrar para compilador 7 | Node >=14.17; atende mínimos TS 5.6/5.2 dos tipos | Apache-2.0 |
| `vite` | `8.4.2` | desenvolvimento | Dev server local e bundle estático | Node ^20.19 ou >=22.12; Node 22.18 atende | MIT |
| `@vitejs/plugin-react` | `6.3.1` | desenvolvimento | Integração React no Vite | Vite ^8 e Node >=22.12 atendidos | MIT |
| `tailwindcss` | `4.3.5` | desenvolvimento | CSS compilado local e tokens | Pareado exatamente com @tailwindcss/vite 4.3.5 | MIT |
| `@tailwindcss/vite` | `4.3.5` | desenvolvimento | Integração CSS sem PostCSS/autoprefixer diretos | Peer Vite ^8 admitido; Tailwind exato 4.3.5 | MIT |
| `@types/react` | `19.3.3` | desenvolvimento | Tipos React 19 | TS mínimo declarado 5.6; selecionado 5.9.3 | MIT |
| `@types/react-dom` | `19.3.0` | desenvolvimento | Tipos React DOM 19 | Peer @types/react ^19.3.0 atendido | MIT |
| `@types/node` | `22.18.13` | desenvolvimento | Tipos do runtime/build Node 22.18 | TS mínimo 5.2; minor alinhada ao runtime aprovado | MIT |
| `vitest` | `5.1.2` | desenvolvimento | Testes de unidade/componentes em ambiente local | Node ^22.12; peer Vite ^8 atendido | MIT |
| `jsdom` | `27.2.0` | desenvolvimento | DOM dos testes RTL/axe | Node ^22.12 admitido; canvas opcional omitido | MIT |
| `@testing-library/react` | `16.3.3` | desenvolvimento | Testes de componentes e interação React | React/DOM/tipos 19; peer DOM ^10 | MIT |
| `@testing-library/dom` | `10.4.2` | desenvolvimento | Peer compartilhado RTL e User Event | Node >=18; satisfaz peers diretos | MIT |
| `@testing-library/jest-dom` | `8.0.0` | desenvolvimento | Matchers DOM, importação /vitest | Node >=22, npm >=6; Vitest >=5 <6 e DOM >=10 <11 | MIT |
| `@testing-library/user-event` | `14.6.15` | desenvolvimento | Interações de teclado/ponteiro em testes | Node >=12, npm >=6; peer DOM >=7.21.4 | MIT |
| `axe-core` | `4.14.1` | desenvolvimento | Verificações a11y diretas, sem adaptador vitest-axe | Node >=4; integração própria a validar nos testes | MPL-2.0 |
| `@playwright/test` | `1.66.0` | desenvolvimento | E2E futuro somente com Chrome existente | Node >=20; operação real com Chrome 150 ainda não comprovada | Apache-2.0 |

**Resultado das verificações declaradas:** 53 relações de engines Node/npm e peers diretos conferidas na seção anterior, todas satisfeitas, sem peers obrigatórios diretos sem fornecedor. Node **22.18.0** satisfaz as engines Node selecionadas; npm **10.9.3** satisfaz os requisitos npm explicitamente declarados (>=6). Ausência de engines.npm não comprova funcionamento com npm 10: a resolução real permanece pendente. Nenhuma versão beta/RC/canary/experimental foi selecionada.

### Escolhas principais, alternativas e redundâncias eliminadas

1. **React 19.3.1 + React DOM 19.3.1**, com `react-is` no mesmo patch e tipos 19.3.x. É a versão estável observada e satisfaz os peers declarados de Recharts, Radix, Router e RTL. React **18.3.1** foi consultado e também cabe em muitas dessas faixas, mas não oferece vantagem concreta nesta SPA nova; exigiria outro conjunto de tipos e peer react-is alinhado. Isso não afirma que React 18 seja incompatível nem constitui certificação de segurança do React 19.
2. **Tailwind CSS 4.3.5 + @tailwindcss/vite 4.3.5**, com `tailwind-merge 3.7.3`. O plugin admite Vite 8 e traz Tailwind exato; não adicionar PostCSS/autoprefixer/@tailwindcss/postcss como dependências diretas, pois seriam redundantes para essa integração. A [documentação Tailwind](https://tailwindcss.com/docs/compatibility) estabelece uma base de navegadores modernos que os Chrome 150/Firefox 157 do CP-0 excedem; isso é comparação de versões, não validação visual. O [projeto tailwind-merge](https://github.com/dcastil/tailwind-merge) documenta suporte a Tailwind 4.0–4.3. Tailwind **3.4.19** é uma alternativa estável consultada, mas adicionaria configuração PostCSS e exigiria trocar a estratégia/major do merge; foi descartado para evitar essa duplicação num projeto novo. CSS sem CDN, fontes externas ou plugin de animação; efeitos simples poderão usar CSS local e reduced-motion.
3. **Vite 8.4.2 + plugin-react 6.3.1 + Vitest 5.1.2**. Plugin exige Vite ^8; Vitest admite ^8; Tailwind/Vite admite ^8. Os três conjuntos de engines aceitam Node 22.18.0. Peers opcionais do plugin (compilador React e plugins Babel) e de Vitest (UI, cobertura, browser mode, OpenTelemetry) não serão instalados diretamente: não há necessidade demonstrada. O pipeline básico sem esses opcionais exige validação no CP-3, não executada aqui. Vitest precisa excluir os testes Playwright de sua descoberta para não misturar runners.
4. **TypeScript 5.9.3**, em vez do latest **7.0.2** observado. A seleção satisfaz os mínimos declarados dos tipos e evita introduzir, sem necessidade funcional, a mudança de compilador e os pacotes de plataformas declarados pelo TS 7. O TS 7 é estável no registro consultado, não foi rejeitado por ser beta nem por engines. Não há peer TS explícito em Vite que prove equivalência entre compiladores; typecheck real continua pendente. `@types/node 22.18.13` acompanha a minor aprovada, em vez de assumir APIs da 22.20.8 (última listada na major 22).
5. **jsdom 27.2.0** é a alternativa estável com engines compatíveis consultada. O latest **31.2.0** exige Node ^22.22.2 ou superior em outras linhas, incompatível com 22.18.0. **happy-dom 21.0.4** admite Node >=20, mas não elimina as diferenças de DOM/CSS e exigiria validar outro ambiente; preferiu-se jsdom para a integração RTL/axe planejada. Não instalar o peer opcional `canvas`: os testes não precisam rasterizar imagens. APIs ausentes como ResizeObserver/media/layout poderão exigir fixtures locais nos checkpoints de testes, sem simular aprovação de comportamento real; versão antiga e transitivas por faixas são risco a revisar na resolução do lockfile.
6. **RTL 16.3.3, DOM 10.4.2, Jest DOM 8.0.0 e User Event 14.6.15**. DOM não é redundância: é peer direto de RTL/User Event e Jest DOM; será fixado explicitamente para compartilhar a mesma major. Jest DOM 8 declara Vitest >=5 <6, atendido pela seleção; importar seu adaptador `/vitest`, sem instalar Jest.
7. **axe-core 4.14.1 direto**, licença MPL-2.0 declarada, apenas em desenvolvimento. **vitest-axe 0.1.0** foi consultado; seu peer muito amplo >=0.16 não é comprovação de adaptação ao Vitest 5. O uso direto evita esse adaptador e suas dependências adicionais. Futuramente chamar axe em DOM de fixtures e comparar violações sem usar matchers de um adaptador omitido. JSDOM não comprova contraste/layout/CSP; essas verificações continuam dependentes do navegador real nos checkpoints apropriados.
8. **Recharts 3.11.3 + react-is 19.3.1**, exclusivamente para apresentar estatísticas/histogramas genéricos já consolidados em report.json. `react-is` é peer obrigatório e foi incluído explicitamente. Recharts declara internamente Redux Toolkit/react-redux/Immer/reselect: a escolha aprovada de Recharts implica esse custo transitivo a revisar na resolução e no bundle. Não serão dependências diretas nem usadas para estado global da aplicação. Fetch nativo, React state/context e Router bastam; não adicionar Axios, TanStack Query, Zustand, Redux de aplicação ou outra biblioteca de cache/estado sem necessidade e nova aprovação.

### Subconjunto shadcn/ui e Radix

Proposta de componentes locais selecionados: **Button, Card, Badge, Table, Input, Alert, Skeleton, Select, Tooltip e Sheet**. Sheet usa Dialog para navegação móvel com foco e fechamento por teclado; Select atende filtros; Tooltip complementa rótulos acessíveis. Buttons e links usam elementos nativos explícitos, sem asChild, evitando adicionar Slot diretamente. **Tabs fica adiado**: rotas e seções administrativas já cobrem a navegação; se houver requisito concreto de tabs, revisar a lista antes de adicioná-lo. Não adicionar menus, toast, forms, command palette ou datatable engine sem necessidade.

A [instalação manual shadcn/ui](https://ui.shadcn.com/docs/installation/manual) foi consultada como referência, sem executar seus comandos. A proposta usa incorporação manual e revisão do subconjunto Radix, preservando atribuição MIT e registrando origem/revisão dos componentes no CP-3 autorizado. Não implica copiar automaticamente o template atual inteiro: adaptações locais usarão o helper cn com clsx/tailwind-merge e variantes CVA. A CLI **shadcn 4.24.1** foi avaliada e omitida, pois traria ferramentas de geração não necessárias ao runtime; nenhum shadcn init/add será executado. Não adicionar o pacote cn, tw-animate-css, radix-ui monolítico ou Base UI. Os três Radix diretos bastam para o subconjunto proposto; dependências internas desses primitivos não foram removidas nem consideradas já resolvidas.

### Estratégia Playwright condicionada ao Chrome existente

Propor **@playwright/test 1.66.0** em desenvolvimento, com playwright/playwright-core exatos 1.66.0 declarados transitivamente. As engines >=20 são compatíveis com Node 22.18.0. Usar somente **Google Chrome 150.0.7871.186 já instalado**, preferindo `channel: 'chrome'`; se necessário, explicitar `/usr/bin/google-chrome` no launchOptions. A [documentação oficial](https://playwright.dev/docs/browsers) contempla o canal Chrome instalado, mas não prova a combinação exata 1.66.0 × Chrome 150 nesta máquina. Essa compatibilidade permanece **condicional e não comprovada**, para teste no CP-5; nenhum navegador foi lançado neste checkpoint.

Não baixar Chromium/WebKit/Firefox, não executar playwright install e não usar o Firefox Snap existente como substituto automático (Playwright documenta que seu Firefox depende de patches). Desativar downloads de navegador durante a futura instalação e parar caso o Chrome existente não funcione. Qualquer download ou troca de estratégia depende de autorização humana adicional.

### Conflitos encontrados e opcionais/adiados

- **Conflito direto evitado:** jsdom latest requer Node superior à baseline; substituir pela versão estável 27.2.0, sem atualizar Node.
- **Peer obrigatório atendido:** react-is do Recharts incluído no mesmo patch do React; nenhum override/force/legacy-peer-deps proposto.
- **Peers opcionais omitidos:** canvas; plugins Babel/React Compiler; preprocessadores Sass/Less/Stylus, minificadores e devtools não requeridos; Vitest UI/cobertura/browser providers; OpenTelemetry npm. Ausência de optional peer é permitida pelos metadados, não licença para omitir dependência normal obrigatória.
- **Alternativas não selecionadas:** React 18.3.1, Tailwind 3.4.19, TS 7.0.2, happy-dom 21.0.4, vitest-axe 0.1.0 e Radix Tabs 1.2.4; motivos específicos acima. Não se afirma que todas sejam incompatíveis.
- **Riscos pendentes:** peers/engines de transitivas, resolução de opcionais/binários nativos de Rolldown/Tailwind, avisos/vulnerabilidades do lockfile futuro, diferenças de CSS/DOM, carregamento React e CSP com estilos inline de Radix/Recharts. Nenhum npm audit, instalação, build, typecheck, Vitest ou Playwright foi executado; não existe árvore transitiva resolvida ou certificação de segurança. Preservar a CSP e validar em navegador no checkpoint apropriado, sem flexibilizar scripts nem reescrever cabeçalhos para mascarar falhas.

### Proposta textual de package.json — não criada no filesystem

Scripts apresentados abaixo são apenas proposta para uso nos checkpoints futuros autorizados. Sua presença no documento não autoriza executá-los no CP-1B: implementação/configuração e testes/build são governados por CP-3/CP-4/CP-5. Não há postinstall/prepare nem comando de download de navegador.

```json
{
  "name": "neuropilot-dashboard",
  "private": true,
  "version": "0.5.0",
  "type": "module",
  "packageManager": "npm@10.9.3",
  "engines": {
    "node": "22.18.0",
    "npm": "10.9.3"
  },
  "scripts": {
    "dev": "vite --host 127.0.0.1 --port 5173 --strictPort",
    "typecheck": "tsc --noEmit",
    "build": "tsc --noEmit && vite build",
    "test": "vitest run",
    "test:watch": "vitest",
    "test:e2e": "playwright test"
  },
  "dependencies": {
    "react": "19.3.1",
    "react-dom": "19.3.1",
    "react-router-dom": "7.18.7",
    "recharts": "3.11.3",
    "react-is": "19.3.1",
    "@radix-ui/react-dialog": "1.3.4",
    "@radix-ui/react-select": "2.4.4",
    "@radix-ui/react-tooltip": "1.4.4",
    "lucide-react": "1.89.0",
    "clsx": "2.1.1",
    "tailwind-merge": "3.7.3",
    "class-variance-authority": "0.7.1"
  },
  "devDependencies": {
    "typescript": "5.9.3",
    "vite": "8.4.2",
    "@vitejs/plugin-react": "6.3.1",
    "tailwindcss": "4.3.5",
    "@tailwindcss/vite": "4.3.5",
    "@types/react": "19.3.3",
    "@types/react-dom": "19.3.0",
    "@types/node": "22.18.13",
    "vitest": "5.1.2",
    "jsdom": "27.2.0",
    "@testing-library/react": "16.3.3",
    "@testing-library/dom": "10.4.2",
    "@testing-library/jest-dom": "8.0.0",
    "@testing-library/user-event": "14.6.15",
    "axe-core": "4.14.1",
    "@playwright/test": "1.66.0"
  }
}
```

### Política de versões, lockfile e build reproduzível

- Versões diretas exatas e runtime/package manager fixados; packageManager documenta a ferramenta, mas não a instala nem força sozinho a versão. Verificar Node/npm antes de instalar. Engines rígidas exigem revisão humana se a baseline mudar.
- Gerar package-lock v3 com npm 10.9.3 somente no CP-1B autorizado; ele fixa as transitivas e integrities da resolução real. Versionar package.json/lockfile posteriormente pelo operador, mantendo node_modules/dist/caches fora do Git. Não usar overrides para esconder conflitos nem adicionar pacotes silenciosamente.
- Não existe garantia de reprodução apenas pelas versões diretas: após o lockfile, usar npm ci com as mesmas versões Node/npm e conferir o diff do lock. Manter opcionais nativos necessários para o sistema; não compilar dependências ou habilitar scripts automaticamente se binário faltar. Nesse caso, parar para avaliar a causa/autorização.
- Build local com CSS e ícones no bundle, sem CDN ou fontes externas. Typecheck separado e build estático com alvo dos navegadores aprovados; configurar Vite/Tailwind/TypeScript somente nos checkpoints de implementação. Vite dev server é ferramenta local de desenvolvimento e não substitui as verificações de segurança do DashboardServer; integração e E2E devem usar same-origin no backend aprovado, sem reescrever Origin/Sec-Fetch-Site.
- Reprodutibilidade de instalação/build é uma meta de validação futura, não resultado observado no CP-1A. Inspeção de URLs do bundle e detecção de requisições externas em runtime são verificações distintas, a executar posteriormente.

### Comandos propostos para CP-1B — NÃO executados

Pré-condição: autorização humana específica de CP-1B aprovando exatamente esta matriz (inclusive react-is/axe-core e a dependência transitiva de estado do Recharts). Primeiro acrescentar as regras frontend ao .gitignore e gravar o package.json textual aprovado, somente nos caminhos autorizados para CP-1B. Confirmar hashes protegidos e Node/npm antes de começar.

```bash
# SOMENTE APÓS AUTORIZAÇÃO CP-1B: preparar frontend e gravar a proposta aprovada.
mkdir -p frontend
node --version
npm --version

# Resolver e gerar lockfile sem instalar pacotes nem executar lifecycle scripts.
PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm_config_engine_strict=true npm --prefix frontend install --package-lock-only --ignore-scripts --no-audit --no-fund

# Inspecionar a resolução efetiva antes de instalar.
npm --prefix frontend ls --package-lock-only --all

# Após resolver eventuais divergências com o operador: instalar pelo lockfile.
PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm_config_engine_strict=true npm --prefix frontend ci --ignore-scripts --no-audit --no-fund
npm --prefix frontend ls --all

# Verificações previstas pelo plano no CP-1B, mediante sua autorização.
neuropilot/bin/python -m pip check
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider
git diff --check HEAD
git status --short
```

Se resolução/ls identificar conflito de peers, engine incompatível ou necessidade de pacote fora da matriz, interromper e submeter a mudança à aprovação humana. Não usar --force, --legacy-peer-deps, npm rebuild, npx ou execução de CLI shadcn. --ignore-scripts impede lifecycle scripts; eventuais consequências nos binários de build serão tratadas explicitamente, sem reativar scripts por conta própria. Testes/build frontend não serão executados antes dos checkpoints de implementação; CP-2/I6 não são autorizados por esta proposta. Se pytest no CP-1B voltar a não concluir, preservar INCOMPLETE e aguardar decisão, sem modificar a suíte.

### Recomendação para decisão humana

**Proposta pronta para avaliação (CP-1A PASSED).** Aprovar ou revisar a matriz exata de 28 dependências, o subconjunto manual shadcn/Radix, TypeScript 5.9.3 e jsdom 27.2.0, a inclusão de react-is e axe-core, a seleção condicional de Playwright com Chrome existente e os gates de resolução/lockfile. **Aguardar autorização específica para CP-1B.** Instalação e funcionamento continuam não validados; não existe frontend/, package.json ou package-lock.json criado pelo agente neste checkpoint. Nenhuma suíte pytest foi reexecutada.


### CP-1A — Verificações finais observadas e encerramento

- **70/70 hashes e tamanhos protegidos** idênticos ao snapshot CP-0; código, testes, planejamentos e auditorias intactos. Os prefixos históricos da autorização e do relatório conferem byte a byte com os tamanhos/hashes registrados na abertura de CP-1A.
- **122 pacotes Python** com inventário de nomes/versões idêntico ao CP-0; pip check: `No broken requirements found.`, retorno 0. Nenhum pytest executado neste checkpoint.
- `main`, HEAD `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`, stage vazio; git diff --check HEAD sem saída, retorno 0. Git mantém apenas quatro documentos não rastreados esperados: dois planos preexistentes e os dois registros de trabalho. Somente `docs/I5B_AUTHORIZATION.md` e `docs/I5B_IMPLEMENTATION_REPORT.md` receberam acréscimos no CP-1A.
- `frontend/`, package.json e package-lock.json não existem no filesystem do projeto. A proposta JSON no relatório foi parseada como dados: **12 dependências de produção + 16 de desenvolvimento**, todas com versões numéricas exatas. Nenhum código de pacote foi executado para essa validação.
- Formatação dos dois documentos sem espaços/tabs finais, CRLF ou falta de quebra final; **9 destinos de links relativos existentes**. URLs externas foram consultadas somente como fontes públicas de metadados/documentação, sem consulta a dados privados.
- Consulta npm inicialmente bloqueada por EAI_AGAIN registrada; autorização apropriada de rede solicitada e a repetição permitida teve sucesso. Nenhum outro canal foi usado para contornar o bloqueio. As demais limitações de metadados e da árvore não resolvida permanecem explícitas.

**Encerramento: CP-1A PASSED como proposta pronta para avaliação humana. Aguardar aprovação da matriz e autorização específica de CP-1B.** Nenhuma instalação, build, teste frontend, navegador, pytest, stage, commit, fetch, pull, push, CP-2 ou I6 foi executado. NeuroPilot permanece em 0.5.0 e `experimental_evaluation = not_evaluated`.

## CP-1B — Abertura antes de qualquer instalação (2026-12-11)

**Autorização vigente:** execução exclusiva de CP-1B, acrescentada à autorização antes desta abertura. **Estado: em execução; nenhuma instalação executada até este registro.** CP-2 e posteriores permanecem não autorizados.

**D01–D05 aprovadas pelo operador:** 12 diretas de produção + 16 de desenvolvimento; package.json textual CP-1A preservado sem mudanças; Node 22.18.0/npm 10.9.3; Playwright somente com Chrome existente, sem download de navegador. **B01–B05 obrigatórios:** inspecionar transitivas/opcionais/plataformas/engines/peers/depreciações/scripts; conferir origens/integrity/lock; auditar explicitamente e interromper antes de instalar em alta/crítica ou indisponibilidade; bloquear lifecycle scripts e pedir autorização específica se necessários; preservar e validar Python, classificando interrupção conhecida como INCOMPLETE e solicitando validação nativa.

Fontes consultadas por Progressive Disclosure: instruções pertinentes de AGENTS, CP-1B e arquivos autorizáveis do plano definitivo, autorização histórica e matriz/package.json CP-1A do relatório. Nenhuma nova decisão arquitetural foi tomada. Os 921 testes aprovados no CP-0 são evidência fornecida pelo operador, não resultado desta execução.

**Prefixos históricos anteriores ao CP-1B:** autorização 8665 bytes, SHA-256 `cad5c61ef2247061a08296c67af5272d0429a8b42587d599c2e6d9577ef847b2`; relatório 93987 bytes, SHA-256 `d3e4b47ece27cb8e7e966794895e239f18c73abac37e4068cdd604621321ef75`. Preservação integral obrigatória em todos os acréscimos.

Subetapas serão registradas progressivamente; instalação fica bloqueada até os gates de resolução, inspeção e auditoria.

### CP-1B.0 — Snapshot pré-instalação observado

**Comando:** `git branch --show-current`; retorno **0**; duração `0.002 s`.

```text
main
```

**Comando:** `git rev-parse HEAD`; retorno **0**; duração `0.002 s`.

```text
c641e562f3e42ca2d0ca48f87420d1d9e6f5e274
```

**Comando:** `git status --short --untracked-files=all`; retorno **0**; duração `0.002 s`.

```text
?? docs/I5B_AUTHORIZATION.md
?? docs/I5B_IMPLEMENTATION_REPORT.md
?? docs/I5B_PLAN.md
?? docs/I5B_PLAN_draft.md
```

**Comando:** `git diff --cached --name-only`; retorno **0**; duração `0.002 s`.

```text

```

**Comando:** `node --version`; retorno **0**; duração `0.004 s`.

```text
v22.18.0
```

**Comando:** `npm --version`; retorno **0**; duração `0.065 s`.

```text
10.9.3
```

**Comando:** `neuropilot/bin/python --version`; retorno **0**; duração `0.001 s`.

```text
Python 3.12.3
```

**Comando:** `neuropilot/bin/python -m pip check`; retorno **0**; duração `0.299 s`.

```text
No broken requirements found.
```

Stderr:

```text
WARNING: The directory '/home/felipe/.cache/pip' or its parent directory is not owned or is not writable by the current user. The cache has been disabled. Check the permissions and owner of that directory. If executing pip with sudo, you should use sudo's -H flag.
```

**Comando:** `neuropilot/bin/python -m pip list --format=json`; retorno **0**; duração `0.210 s`.

```text
[{"name": "annotated-doc", "version": "0.0.7"}, {"name": "annotated-types", "version": "0.8.0"}, {"name": "anyio", "version": "4.16.0"}, {"name": "argon2-cffi", "version": "25.1.0"}, {"name": "argon2-cffi-bindings", "version": "26.2.0"}, {"name": "arrow", "version": "1.4.0"}, {"name": "asttokens", "version": "3.0.2"}, {"name": "async-lru", "version": "2.4.0"}, {"name": "attrs", "version": "26.1.0"}, {"name": "babel", "version": "2.19.0"}, {"name": "beautifulsoup4", "version": "4.15.0"}, {"name": "bleach", "version": "6.4.0"}, {"name": "certifi", "version": "2026.11.20"}, {"name": "cffi", "version": "2.1.1"}, {"name": "charset-normalizer", "version": "3.5.3"}, {"name": "click", "version": "8.5.1"}, {"name": "comm", "version": "0.2.3"}, {"name": "contourpy", "version": "1.4.0"}, {"name": "cycler", "version": "0.12.1"}, {"name": "debugpy", "version": "1.8.22"}, {"name": "defusedxml", "version": "0.7.1"}, {"name": "evdev", "version": "2.0.0"}, {"name": "executing", "version": "2.3.0"}, {"name": "fastapi", "version": "0.167.0"}, {"name": "fastjsonschema", "version": "2.22.3"}, {"name": "fonttools", "version": "4.69.1"}, {"name": "fqdn", "version": "1.6.0"}, {"name": "h11", "version": "0.16.0"}, {"name": "httpcore", "version": "1.0.9"}, {"name": "httpx", "version": "0.29.0"}, {"name": "idna", "version": "3.21"}, {"name": "iniconfig", "version": "2.3.1"}, {"name": "ipykernel", "version": "7.4.0"}, {"name": "ipython", "version": "9.19.1"}, {"name": "ipython_pygments_lexers", "version": "1.2.0"}, {"name": "isoduration", "version": "20.11.0"}, {"name": "jedi", "version": "0.20.2"}, {"name": "Jinja2", "version": "3.1.6"}, {"name": "json5", "version": "0.17.3"}, {"name": "jsonpointer", "version": "3.12"}, {"name": "jsonschema", "version": "4.26.0"}, {"name": "jsonschema-specifications", "version": "2025.9.1"}, {"name": "jupyter_builder", "version": "1.3.1"}, {"name": "jupyter_client", "version": "8.10.0"}, {"name": "jupyter_core", "version": "5.9.1"}, {"name": "jupyter-events", "version": "0.12.1"}, {"name": "jupyter-lsp", "version": "2.3.1"}, {"name": "jupyter_server", "version": "2.21.2"}, {"name": "jupyter_server_terminals", "version": "0.5.4"}, {"name": "jupyterlab", "version": "4.6.7"}, {"name": "jupyterlab_pygments", "version": "0.3.0"}, {"name": "jupyterlab_server", "version": "2.29.0"}, {"name": "kiwisolver", "version": "1.5.1"}, {"name": "lark", "version": "1.3.1"}, {"name": "loguru", "version": "0.8.0"}, {"name": "MarkupSafe", "version": "3.0.4"}, {"name": "matplotlib", "version": "3.11.2"}, {"name": "matplotlib-inline", "version": "0.2.2"}, {"name": "mistune", "version": "3.4.0"}, {"name": "mss", "version": "10.2.0"}, {"name": "nbclient", "version": "0.11.0"}, {"name": "nbconvert", "version": "7.17.2"}, {"name": "nbformat", "version": "5.11.1"}, {"name": "nest-asyncio2", "version": "1.7.4"}, {"name": "notebook_shim", "version": "0.2.4"}, {"name": "numpy", "version": "2.5.5"}, {"name": "opencv-python", "version": "5.1.0.95"}, {"name": "opentelemetry-api", "version": "1.46.1"}, {"name": "packaging", "version": "26.4"}, {"name": "pandas", "version": "3.1.2"}, {"name": "pandocfilters", "version": "1.5.1"}, {"name": "parso", "version": "0.8.8"}, {"name": "pexpect", "version": "4.9.0"}, {"name": "pillow", "version": "13.0.0"}, {"name": "pip", "version": "26.3"}, {"name": "platformdirs", "version": "4.14.10"}, {"name": "pluggy", "version": "1.7.0"}, {"name": "prometheus_client", "version": "0.26.0"}, {"name": "prompt_toolkit", "version": "3.0.53"}, {"name": "psutil", "version": "7.2.2"}, {"name": "ptyprocess", "version": "0.7.0"}, {"name": "pure_eval", "version": "0.2.4"}, {"name": "pyarrow", "version": "26.0.1"}, {"name": "pycparser", "version": "3.12"}, {"name": "pydantic", "version": "2.14.4"}, {"name": "pydantic_core", "version": "2.50.5"}, {"name": "pygame", "version": "2.6.1"}, {"name": "Pygments", "version": "2.21.0"}, {"name": "pyparsing", "version": "3.3.3"}, {"name": "pytest", "version": "9.2.0"}, {"name": "python-dateutil", "version": "4.0.0"}, {"name": "python-json-logger", "version": "4.2.0"}, {"name": "PyYAML", "version": "6.0.4"}, {"name": "pyzmq", "version": "27.3.0"}, {"name": "referencing", "version": "0.37.0"}, {"name": "requests", "version": "2.34.2"}, {"name": "rfc3339-validator", "version": "0.1.4"}, {"name": "rfc3986-validator", "version": "0.1.1"}, {"name": "rfc3987-syntax", "version": "1.1.0"}, {"name": "rpds-py", "version": "2026.9.1"}, {"name": "Send2Trash", "version": "2.2.0"}, {"name": "setuptools", "version": "84.2.1"}, {"name": "six", "version": "1.17.0"}, {"name": "soupsieve", "version": "4.1.4"}, {"name": "stack-data", "version": "0.6.3"}, {"name": "starlette", "version": "1.10.0"}, {"name": "terminado", "version": "0.19.0"}, {"name": "tinycss2", "version": "1.5.1"}, {"name": "tornado", "version": "6.6.2"}, {"name": "tqdm", "version": "4.70.1"}, {"name": "traitlets", "version": "5.16.1"}, {"name": "typing_extensions", "version": "4.16.0"}, {"name": "typing-inspection", "version": "0.4.5"}, {"name": "tzdata", "version": "2026.6"}, {"name": "uri-template", "version": "1.3.0"}, {"name": "urllib3", "version": "2.8.0"}, {"name": "uvicorn", "version": "0.56.0"}, {"name": "wcwidth", "version": "0.9.6"}, {"name": "webcolors", "version": "25.10.0"}, {"name": "webencodings", "version": "0.6.1"}, {"name": "websocket-client", "version": "1.9.2"}, {"name": "wheel", "version": "0.48.0"}]
```

Stderr:

```text
WARNING: The directory '/home/felipe/.cache/pip' or its parent directory is not owned or is not writable by the current user. The cache has been disabled. Check the permissions and owner of that directory. If executing pip with sudo, you should use sudo's -H flag.
```

**Comando:** `git diff --check HEAD`; retorno **0**; duração `0.002 s`.

```text

```

**CP-1B.0: PASSED.** 70/70 hashes e tamanhos idênticos à tabela CP-0, que é o snapshot pré-instalação também desta rodada. Digest SHA-256 do mapa canônico caminho→hash: `1e90e4963b9217d59da2f41a971d6c1a9c3671ba192d0b5d102d6c23006aea9b`. .gitignore ainda idêntico ao HEAD e ao snapshot; sua diferença futura será registrada como autorizada, não como hash preservado. Inventário de 122 pacotes Python idêntico, pip check aprovado, stage vazio, versão 0.5.0 e runtimes aprovados. Plataforma observada: `Linux x86_64`, libc `glibc 2.39`; isso auxilia a distinguir opcionais de plataforma de pacotes instaláveis. Nenhuma resolução/instalação ocorreu antes deste snapshot.

### CP-1B.1 — Arquivos aprovados e resolução transitiva

Pré-condição CP-1B.0 satisfeita. Criar exclusivamente o package.json textual aprovado e acrescentar as seis regras frontend do plano; resolução posterior somente lockfile, sem node_modules.

**Observado:** frontend/package.json criado byte a byte conforme o bloco aprovado; SHA-256 `a1f13b6bbde211f163c3bb44232e5a6cb52953e3b560525ec8ddf43b84ab826a`. Sem novas dependências ou scripts. .gitignore mantém integralmente o prefixo original de 985 bytes e acrescenta somente o comentário de seção e as seis exclusões:

```gitignore
/frontend/node_modules/
/frontend/dist/
/frontend/.vite/
/frontend/coverage/
/frontend/playwright-report/
/frontend/test-results/
```

Nenhum node_modules criado até esta etapa.

**Comando de resolução a executar (somente lockfile):**

```bash
PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm --prefix frontend install --package-lock-only --ignore-scripts --strict-peer-deps --engine-strict --no-audit --no-fund --registry=https://registry.npmjs.org --fetch-retries=0 --fetch-timeout=15000 --logs-max=0 --cache=/tmp/neuropilot-cp1b-npm-cache --userconfig=/dev/null --globalconfig=/tmp/neuropilot-cp1b-no-global-npmrc
```

O cache npm temporário fica fora do repositório; configurações privadas de usuário/global não são utilizadas. O runtime e o gerenciador não serão atualizados. Nenhum lifecycle script autorizado; nenhum navegador será baixado. Eventual falha de rede será registrada, sem trocar de registro ou contornar restrições.

**Primeira tentativa no ambiente restrito:** retorno 1 em 0,308 s, antes de resolver a árvore:

```text
npm error code EAI_AGAIN
npm error syscall getaddrinfo
npm error errno EAI_AGAIN
npm error request to https://registry.npmjs.org/@playwright%2ftest failed, reason: getaddrinfo EAI_AGAIN registry.npmjs.org
npm error Log files were not written due to the config logs-max=0
```

Solicitada autorização apropriada para repetir o mesmo comando com acesso ao registro público; repetição autorizada em execução. Nenhum registro alternativo ou credencial foi usado. O estado da resolução permanece pendente até o retorno efetivo do npm e a inspeção B01/B02; instalação continua bloqueada.

**Resolução concluída:** repetição autorizada retornou **0**, saída literal `up to date in 18s`. Duração informada pelo npm: aproximadamente 18 s. Nenhum node_modules presente após a resolução.

#### B01/B02 — Inspeção estática do lockfile gerado

Resumo observado, não estimado a partir dos metadados do CP-1A:

```json
{
  "lockfileVersion": 3,
  "direct": 28,
  "root_included_entries": 257,
  "nonroot_entries": 256,
  "transitive_entries": 228,
  "optional_entries": 47,
  "platform_entries": 40,
  "dev_entries": 168,
  "hasInstallScript": [
    [
      "node_modules/fsevents",
      "2.3.3"
    ]
  ],
  "deprecated": [
    [
      "node_modules/whatwg-encoding",
      "3.1.1",
      "Use @exodus/bytes instead for a more spec-conformant and faster implementation"
    ]
  ],
  "origins": {
    "registry.npmjs.org": 250,
    "null": 6
  },
  "integrity_algorithms": {
    "sha512": 250
  },
  "bad_origins_integrities": [
    "node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/@emnapi/core",
    "node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/@emnapi/core: missing integrity",
    "node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/@emnapi/runtime",
    "node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/@emnapi/runtime: missing integrity",
    "node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/@emnapi/wasi-threads",
    "node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/@emnapi/wasi-threads: missing integrity",
    "node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/@napi-rs/wasm-runtime",
    "node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/@napi-rs/wasm-runtime: missing integrity",
    "node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/@tybys/wasm-util",
    "node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/@tybys/wasm-util: missing integrity",
    "node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/tslib",
    "node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/tslib: missing integrity"
  ],
  "node_engines": {
    "não declarado": 117,
    ">=6.9.0": 3,
    ">=20.19.0": 6,
    ">=6.0.0": 2,
    ">=20": 10,
    "^20.19.0 || >=22.12.0": 18,
    "^20.19.0 || ^22.13.0 || >=23.5.0": 3,
    ">= 20": 12,
    ">=18": 11,
    ">=22": 1,
    ">=12": 15,
    ">= 14": 3,
    ">=8": 5,
    ">=10": 6,
    ">=4": 2,
    ">=6": 5,
    "^10 || ^12.20.0 || ^14.13.0 || >=15.0.0": 1,
    ">=6.0": 1,
    ">=10.13.0": 1,
    ">=12.0.0": 3,
    "^8.16.0 || ^10.6.0 || >=11.0.0": 1,
    ">=0.10.0": 3,
    "^20.19.0 || ^22.12.0 || >=24.0.0": 1,
    ">= 12.0.0": 12,
    "20 || >=22": 1,
    "^10 || ^12 || ^13.7 || ^14 || >=15.0.1": 1,
    ">=12.20.0": 1,
    "^10 || ^12 || >=14": 1,
    "^10.13.0 || ^12.13.0 || ^14.15.0 || >=15.0.0": 1,
    ">=20.0.0": 3,
    ">=v12.22.7": 1,
    ">=16": 1,
    ">=14.17": 1,
    "^22.12.0 || ^24.0.0 || >=26.0.0": 1,
    ">=20.11": 1,
    ">=10.0.0": 1
  },
  "lock_sha256": "b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a"
}
```

Package-lock v3; objeto raiz corresponde a nome/versão/engines e às 12 + 16 dependências diretas do package.json aprovado. Todos os 28 pins diretos conferem. Entradas não raiz incluem alternativas opcionais de plataforma e não equivalem à quantidade que será instalada. Origens e campos de integridade conferidos estaticamente; sua presença não prova autenticidade absoluta nem substitui auditoria. Nenhuma referência Git, local ou de registro alternativo aceita.

**Inventário completo das entradas resolvidas (exclui raiz):** colunas refletem o lockfile; hasInstallScript não revela necessariamente o conteúdo literal do script. A inspeção de manifestos de pacotes, se instalados posteriormente, complementará este marcador.

| Caminho | Versão | Papel | Dev | Opcional | OS / CPU / libc | Node engine | hasInstallScript | Depreciação |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| node_modules/@acemir/cssom | 0.9.33 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@adobe/css-tools | 4.5.0 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@asamuzakjp/css-color | 4.1.2 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@asamuzakjp/dom-selector | 6.8.1 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@asamuzakjp/nwsapi | 2.3.9 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@babel/code-frame | 7.29.17 | transitiva | True | False |  /  /  | >=6.9.0 | False | não declarado |
| node_modules/@babel/helper-validator-identifier | 7.29.17 | transitiva | True | False |  /  /  | >=6.9.0 | False | não declarado |
| node_modules/@babel/runtime | 7.29.17 | transitiva | True | False |  /  /  | >=6.9.0 | False | não declarado |
| node_modules/@csstools/color-helpers | 6.1.3 | transitiva | True | False |  /  /  | >=20.19.0 | False | não declarado |
| node_modules/@csstools/css-calc | 3.4.4 | transitiva | True | False |  /  /  | >=20.19.0 | False | não declarado |
| node_modules/@csstools/css-color-parser | 4.2.8 | transitiva | True | False |  /  /  | >=20.19.0 | False | não declarado |
| node_modules/@csstools/css-parser-algorithms | 4.0.3 | transitiva | True | False |  /  /  | >=20.19.0 | False | não declarado |
| node_modules/@csstools/css-syntax-patches-for-csstree | 1.1.17 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@csstools/css-tokenizer | 4.0.3 | transitiva | True | False |  /  /  | >=20.19.0 | False | não declarado |
| node_modules/@floating-ui/core | 1.8.0 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@floating-ui/dom | 1.8.0 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@floating-ui/react-dom | 2.1.9 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@floating-ui/utils | 0.2.12 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@jridgewell/gen-mapping | 0.3.13 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@jridgewell/remapping | 2.3.5 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@jridgewell/resolve-uri | 3.1.3 | transitiva | True | False |  /  /  | >=6.0.0 | False | não declarado |
| node_modules/@jridgewell/sourcemap-codec | 1.6.0 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@jridgewell/trace-mapping | 0.3.31 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@oxc-project/types | 0.161.0 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@playwright/test | 1.66.0 | direta | True | False |  /  /  | >=20 | False | não declarado |
| node_modules/@radix-ui/react-arrow | 1.1.20 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-collection | 1.2.3 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-compose-refs | 1.1.7 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-context | 1.3.2 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-dialog | 1.3.4 | direta | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-direction | 1.2.2 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-dismissable-layer | 1.2.4 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-focus-guards | 1.2.2 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-focus-scope | 1.3.4 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-id | 1.1.6 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-popper | 1.4.3 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-portal | 1.2.3 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-presence | 1.1.13 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-primitive | 2.2.3 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-select | 2.4.4 | direta | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-slot | 1.5.3 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-tooltip | 1.4.4 | direta | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-use-callback-ref | 1.1.7 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-use-controllable-state | 1.3.3 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-use-effect-event | 0.0.7 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-use-layout-effect | 1.1.6 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-use-size | 1.1.7 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/react-visually-hidden | 1.2.16 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@radix-ui/utils | 0.0.5 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@reduxjs/toolkit | 2.16.0 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@rolldown/binding-android-arm-eabi | 1.4.0 | transitiva | True | True | android / arm /  | ^20.19.0 \|\| >=22.12.0 | False | não declarado |
| node_modules/@rolldown/binding-android-arm64 | 1.4.0 | transitiva | True | True | android / arm64 /  | ^20.19.0 \|\| >=22.12.0 | False | não declarado |
| node_modules/@rolldown/binding-darwin-arm64 | 1.4.0 | transitiva | True | True | darwin / arm64 /  | ^20.19.0 \|\| >=22.12.0 | False | não declarado |
| node_modules/@rolldown/binding-darwin-x64 | 1.4.0 | transitiva | True | True | darwin / x64 /  | ^20.19.0 \|\| >=22.12.0 | False | não declarado |
| node_modules/@rolldown/binding-freebsd-x64 | 1.4.0 | transitiva | True | True | freebsd / x64 /  | ^20.19.0 \|\| >=22.12.0 | False | não declarado |
| node_modules/@rolldown/binding-linux-arm-gnueabihf | 1.4.0 | transitiva | True | True | linux / arm /  | ^20.19.0 \|\| >=22.12.0 | False | não declarado |
| node_modules/@rolldown/binding-linux-arm64-gnu | 1.4.0 | transitiva | True | True | linux / arm64 /  | ^20.19.0 \|\| >=22.12.0 | False | não declarado |
| node_modules/@rolldown/binding-linux-arm64-musl | 1.4.0 | transitiva | True | True | linux / arm64 /  | ^20.19.0 \|\| >=22.12.0 | False | não declarado |
| node_modules/@rolldown/binding-linux-ppc64-gnu | 1.4.0 | transitiva | True | True | linux / ppc64 /  | ^20.19.0 \|\| >=22.12.0 | False | não declarado |
| node_modules/@rolldown/binding-linux-s390x-gnu | 1.4.0 | transitiva | True | True | linux / s390x /  | ^20.19.0 \|\| >=22.12.0 | False | não declarado |
| node_modules/@rolldown/binding-linux-x64-gnu | 1.4.0 | transitiva | True | True | linux / x64 /  | ^20.19.0 \|\| >=22.12.0 | False | não declarado |
| node_modules/@rolldown/binding-linux-x64-musl | 1.4.0 | transitiva | True | True | linux / x64 /  | ^20.19.0 \|\| >=22.12.0 | False | não declarado |
| node_modules/@rolldown/binding-openharmony-arm64 | 1.4.0 | transitiva | True | True | openharmony / arm64 /  | ^20.19.0 \|\| >=22.12.0 | False | não declarado |
| node_modules/@rolldown/binding-wasm32-wasi | 1.4.0 | transitiva | True | True |  / wasm32 /  | ^20.19.0 \|\| ^22.13.0 \|\| >=23.5.0 | False | não declarado |
| node_modules/@rolldown/binding-win32-arm64-msvc | 1.4.0 | transitiva | True | True | win32 / arm64 /  | ^20.19.0 \|\| >=22.12.0 | False | não declarado |
| node_modules/@rolldown/binding-win32-x64-msvc | 1.4.0 | transitiva | True | True | win32 / x64 /  | ^20.19.0 \|\| >=22.12.0 | False | não declarado |
| node_modules/@rolldown/pluginutils | 1.1.2 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@standard-schema/spec | 1.1.0 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@standard-schema/utils | 0.3.0 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@tailwindcss/node | 4.3.5 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@tailwindcss/oxide | 4.3.5 | transitiva | True | False |  /  /  | >= 20 | False | não declarado |
| node_modules/@tailwindcss/oxide-android-arm64 | 4.3.5 | transitiva | True | True | android / arm64 /  | >= 20 | False | não declarado |
| node_modules/@tailwindcss/oxide-darwin-arm64 | 4.3.5 | transitiva | True | True | darwin / arm64 /  | >= 20 | False | não declarado |
| node_modules/@tailwindcss/oxide-darwin-x64 | 4.3.5 | transitiva | True | True | darwin / x64 /  | >= 20 | False | não declarado |
| node_modules/@tailwindcss/oxide-freebsd-x64 | 4.3.5 | transitiva | True | True | freebsd / x64 /  | >= 20 | False | não declarado |
| node_modules/@tailwindcss/oxide-linux-arm-gnueabihf | 4.3.5 | transitiva | True | True | linux / arm /  | >= 20 | False | não declarado |
| node_modules/@tailwindcss/oxide-linux-arm64-gnu | 4.3.5 | transitiva | True | True | linux / arm64 /  | >= 20 | False | não declarado |
| node_modules/@tailwindcss/oxide-linux-arm64-musl | 4.3.5 | transitiva | True | True | linux / arm64 /  | >= 20 | False | não declarado |
| node_modules/@tailwindcss/oxide-linux-x64-gnu | 4.3.5 | transitiva | True | True | linux / x64 /  | >= 20 | False | não declarado |
| node_modules/@tailwindcss/oxide-linux-x64-musl | 4.3.5 | transitiva | True | True | linux / x64 /  | >= 20 | False | não declarado |
| node_modules/@tailwindcss/oxide-wasm32-wasi | 4.3.5 | transitiva | True | True |  /  /  | ^20.19.0 \|\| ^22.13.0 \|\| >=23.5.0 | False | não declarado |
| node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/@emnapi/core | 1.11.3 | transitiva | True | True |  /  /  | não declarado | False | não declarado |
| node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/@emnapi/runtime | 1.11.3 | transitiva | True | True |  /  /  | não declarado | False | não declarado |
| node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/@emnapi/wasi-threads | 1.2.3 | transitiva | True | True |  /  /  | não declarado | False | não declarado |
| node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/@napi-rs/wasm-runtime | 1.2.2 | transitiva | True | True |  /  /  | ^20.19.0 \|\| ^22.13.0 \|\| >=23.5.0 | False | não declarado |
| node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/@tybys/wasm-util | 0.10.3 | transitiva | True | True |  /  /  | não declarado | False | não declarado |
| node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/tslib | 2.8.1 | transitiva | True | True |  /  /  | não declarado | False | não declarado |
| node_modules/@tailwindcss/oxide-win32-arm64-msvc | 4.3.5 | transitiva | True | True | win32 / arm64 /  | >= 20 | False | não declarado |
| node_modules/@tailwindcss/oxide-win32-x64-msvc | 4.3.5 | transitiva | True | True | win32 / x64 /  | >= 20 | False | não declarado |
| node_modules/@tailwindcss/vite | 4.3.5 | direta | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@testing-library/dom | 10.4.2 | direta | True | False |  /  /  | >=18 | False | não declarado |
| node_modules/@testing-library/jest-dom | 8.0.0 | direta | True | False |  /  /  | >=22 | False | não declarado |
| node_modules/@testing-library/jest-dom/node_modules/dom-accessibility-api | 0.6.3 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@testing-library/react | 16.3.3 | direta | True | False |  /  /  | >=18 | False | não declarado |
| node_modules/@testing-library/user-event | 14.6.15 | direta | True | False |  /  /  | >=12 | False | não declarado |
| node_modules/@types/aria-query | 5.0.4 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@types/chai | 5.2.3 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@types/d3-array | 3.2.2 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@types/d3-color | 3.1.3 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@types/d3-ease | 3.0.2 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@types/d3-interpolate | 3.0.4 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@types/d3-path | 3.1.1 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@types/d3-scale | 4.0.9 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@types/d3-shape | 3.2.0 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@types/d3-time | 3.0.4 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@types/d3-timer | 3.0.2 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@types/deep-eql | 4.0.2 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@types/estree | 1.0.11 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@types/node | 22.18.13 | direta | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@types/react | 19.3.3 | direta | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@types/react-dom | 19.3.0 | direta | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@types/use-sync-external-store | 0.0.6 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/@vitejs/plugin-react | 6.3.1 | direta | True | False |  /  /  | ^20.19.0 \|\| >=22.12.0 | False | não declarado |
| node_modules/@vitest/mocker | 5.1.2 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/@vitest/spy | 5.1.2 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/agent-base | 7.1.4 | transitiva | True | False |  /  /  | >= 14 | False | não declarado |
| node_modules/ansi-regex | 5.0.1 | transitiva | True | False |  /  /  | >=8 | False | não declarado |
| node_modules/ansi-styles | 5.2.0 | transitiva | True | False |  /  /  | >=10 | False | não declarado |
| node_modules/aria-query | 5.3.0 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/assertion-error | 2.0.1 | transitiva | True | False |  /  /  | >=12 | False | não declarado |
| node_modules/axe-core | 4.14.1 | direta | True | False |  /  /  | >=4 | False | não declarado |
| node_modules/bidi-js | 1.1.0 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/chai | 6.3.0 | transitiva | True | False |  /  /  | >=18 | False | não declarado |
| node_modules/class-variance-authority | 0.7.1 | direta | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/clsx | 2.1.1 | direta | False | False |  /  /  | >=6 | False | não declarado |
| node_modules/cookie | 1.1.1 | transitiva | False | False |  /  /  | >=18 | False | não declarado |
| node_modules/css-tree | 3.2.1 | transitiva | True | False |  /  /  | ^10 \|\| ^12.20.0 \|\| ^14.13.0 \|\| >=15.0.0 | False | não declarado |
| node_modules/css.escape | 1.5.1 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/cssstyle | 5.3.7 | transitiva | True | False |  /  /  | >=20 | False | não declarado |
| node_modules/csstype | 3.2.4 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/d3-array | 3.2.5 | transitiva | False | False |  /  /  | >=12 | False | não declarado |
| node_modules/d3-color | 3.1.1 | transitiva | False | False |  /  /  | >=12 | False | não declarado |
| node_modules/d3-ease | 3.0.2 | transitiva | False | False |  /  /  | >=12 | False | não declarado |
| node_modules/d3-format | 3.1.3 | transitiva | False | False |  /  /  | >=12 | False | não declarado |
| node_modules/d3-interpolate | 3.0.2 | transitiva | False | False |  /  /  | >=12 | False | não declarado |
| node_modules/d3-path | 3.1.1 | transitiva | False | False |  /  /  | >=12 | False | não declarado |
| node_modules/d3-scale | 4.0.3 | transitiva | False | False |  /  /  | >=12 | False | não declarado |
| node_modules/d3-shape | 3.2.1 | transitiva | False | False |  /  /  | >=12 | False | não declarado |
| node_modules/d3-time | 3.1.1 | transitiva | False | False |  /  /  | >=12 | False | não declarado |
| node_modules/d3-time-format | 4.1.1 | transitiva | False | False |  /  /  | >=12 | False | não declarado |
| node_modules/d3-timer | 3.0.2 | transitiva | False | False |  /  /  | >=12 | False | não declarado |
| node_modules/data-urls | 6.0.1 | transitiva | True | False |  /  /  | >=20 | False | não declarado |
| node_modules/data-urls/node_modules/whatwg-mimetype | 5.0.0 | transitiva | True | False |  /  /  | >=20 | False | não declarado |
| node_modules/debug | 4.4.3 | transitiva | True | False |  /  /  | >=6.0 | False | não declarado |
| node_modules/decimal.js | 10.6.0 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/decimal.js-light | 2.5.1 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/dequal | 2.0.3 | transitiva | True | False |  /  /  | >=6 | False | não declarado |
| node_modules/detect-libc | 2.1.2 | transitiva | True | False |  /  /  | >=8 | False | não declarado |
| node_modules/detect-node-es | 1.1.0 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/dom-accessibility-api | 0.5.16 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/enhanced-resolve | 5.27.2 | transitiva | True | False |  /  /  | >=10.13.0 | False | não declarado |
| node_modules/entities | 9.0.0 | transitiva | True | False |  /  /  | >=20.19.0 | False | não declarado |
| node_modules/es-module-lexer | 2.3.2 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/es-toolkit | 1.53.2 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/estree-walker | 3.0.3 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/eventemitter3 | 5.0.4 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/expect-type | 1.4.0 | transitiva | True | False |  /  /  | >=12.0.0 | False | não declarado |
| node_modules/fdir | 6.5.0 | transitiva | True | False |  /  /  | >=12.0.0 | False | não declarado |
| node_modules/fsevents | 2.3.3 | transitiva | True | True | darwin /  /  | ^8.16.0 \|\| ^10.6.0 \|\| >=11.0.0 | True | não declarado |
| node_modules/get-nonce | 1.0.1 | transitiva | False | False |  /  /  | >=6 | False | não declarado |
| node_modules/graceful-fs | 4.2.12 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/html-encoding-sniffer | 4.0.0 | transitiva | True | False |  /  /  | >=18 | False | não declarado |
| node_modules/http-proxy-agent | 7.0.2 | transitiva | True | False |  /  /  | >= 14 | False | não declarado |
| node_modules/https-proxy-agent | 7.0.6 | transitiva | True | False |  /  /  | >= 14 | False | não declarado |
| node_modules/iconv-lite | 0.6.3 | transitiva | True | False |  /  /  | >=0.10.0 | False | não declarado |
| node_modules/immer | 11.2.14 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/indent-string | 4.0.0 | transitiva | True | False |  /  /  | >=8 | False | não declarado |
| node_modules/internmap | 2.0.3 | transitiva | False | False |  /  /  | >=12 | False | não declarado |
| node_modules/is-potential-custom-element-name | 1.0.1 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/jiti | 2.7.0 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/js-tokens | 4.0.0 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/jsdom | 27.2.0 | direta | True | False |  /  /  | ^20.19.0 \|\| ^22.12.0 \|\| >=24.0.0 | False | não declarado |
| node_modules/lightningcss | 1.33.0 | transitiva | True | False |  /  /  | >= 12.0.0 | False | não declarado |
| node_modules/lightningcss-android-arm64 | 1.33.0 | transitiva | True | True | android / arm64 /  | >= 12.0.0 | False | não declarado |
| node_modules/lightningcss-darwin-arm64 | 1.33.0 | transitiva | True | True | darwin / arm64 /  | >= 12.0.0 | False | não declarado |
| node_modules/lightningcss-darwin-x64 | 1.33.0 | transitiva | True | True | darwin / x64 /  | >= 12.0.0 | False | não declarado |
| node_modules/lightningcss-freebsd-x64 | 1.33.0 | transitiva | True | True | freebsd / x64 /  | >= 12.0.0 | False | não declarado |
| node_modules/lightningcss-linux-arm-gnueabihf | 1.33.0 | transitiva | True | True | linux / arm /  | >= 12.0.0 | False | não declarado |
| node_modules/lightningcss-linux-arm64-gnu | 1.33.0 | transitiva | True | True | linux / arm64 /  | >= 12.0.0 | False | não declarado |
| node_modules/lightningcss-linux-arm64-musl | 1.33.0 | transitiva | True | True | linux / arm64 /  | >= 12.0.0 | False | não declarado |
| node_modules/lightningcss-linux-x64-gnu | 1.33.0 | transitiva | True | True | linux / x64 /  | >= 12.0.0 | False | não declarado |
| node_modules/lightningcss-linux-x64-musl | 1.33.0 | transitiva | True | True | linux / x64 /  | >= 12.0.0 | False | não declarado |
| node_modules/lightningcss-win32-arm64-msvc | 1.33.0 | transitiva | True | True | win32 / arm64 /  | >= 12.0.0 | False | não declarado |
| node_modules/lightningcss-win32-x64-msvc | 1.33.0 | transitiva | True | True | win32 / x64 /  | >= 12.0.0 | False | não declarado |
| node_modules/lru-cache | 11.6.0 | transitiva | True | False |  /  /  | 20 \|\| >=22 | False | não declarado |
| node_modules/lucide-react | 1.89.0 | direta | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/lz-string | 1.5.0 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/magic-string | 1.4.5 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/mdn-data | 2.27.1 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/min-indent | 1.0.1 | transitiva | True | False |  /  /  | >=4 | False | não declarado |
| node_modules/ms | 2.1.3 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/nanoid | 3.3.20 | transitiva | True | False |  /  /  | ^10 \|\| ^12 \|\| ^13.7 \|\| ^14 \|\| >=15.0.1 | False | não declarado |
| node_modules/napi-windows-process-start-time | 0.1.0 | transitiva | True | True | win32 / x64,arm64 /  | >=20 | False | não declarado |
| node_modules/obug | 3.0.0 | transitiva | True | False |  /  /  | >=12.20.0 | False | não declarado |
| node_modules/parse5 | 8.1.1 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/picocolors | 1.1.1 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/picomatch | 4.0.7 | transitiva | True | False |  /  /  | >=12 | False | não declarado |
| node_modules/playwright | 1.66.0 | transitiva | True | False |  /  /  | >=20 | False | não declarado |
| node_modules/playwright-core | 1.66.0 | transitiva | True | False |  /  /  | >=20 | False | não declarado |
| node_modules/postcss | 8.5.34 | transitiva | True | False |  /  /  | ^10 \|\| ^12 \|\| >=14 | False | não declarado |
| node_modules/pretty-format | 27.5.1 | transitiva | True | False |  /  /  | ^10.13.0 \|\| ^12.13.0 \|\| ^14.15.0 \|\| >=15.0.0 | False | não declarado |
| node_modules/pretty-format/node_modules/react-is | 17.0.2 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/punycode | 2.3.1 | transitiva | True | False |  /  /  | >=6 | False | não declarado |
| node_modules/react | 19.3.1 | direta | False | False |  /  /  | >=0.10.0 | False | não declarado |
| node_modules/react-dom | 19.3.1 | direta | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/react-is | 19.3.1 | direta | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/react-redux | 9.3.1 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/react-remove-scroll | 2.7.2 | transitiva | False | False |  /  /  | >=10 | False | não declarado |
| node_modules/react-remove-scroll-bar | 2.3.9 | transitiva | False | False |  /  /  | >=10 | False | não declarado |
| node_modules/react-router | 7.18.7 | transitiva | False | False |  /  /  | >=20.0.0 | False | não declarado |
| node_modules/react-router-dom | 7.18.7 | direta | False | False |  /  /  | >=20.0.0 | False | não declarado |
| node_modules/react-style-singleton | 2.2.3 | transitiva | False | False |  /  /  | >=10 | False | não declarado |
| node_modules/recharts | 3.11.3 | direta | False | False |  /  /  | >=18 | False | não declarado |
| node_modules/redent | 3.0.0 | transitiva | True | False |  /  /  | >=8 | False | não declarado |
| node_modules/redux | 5.0.1 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/redux-thunk | 3.1.0 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/require-from-string | 2.0.2 | transitiva | True | False |  /  /  | >=0.10.0 | False | não declarado |
| node_modules/reselect | 5.2.0 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/rolldown | 1.4.0 | transitiva | True | False |  /  /  | ^20.19.0 \|\| >=22.12.0 | False | não declarado |
| node_modules/safer-buffer | 2.1.2 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/saxes | 6.0.0 | transitiva | True | False |  /  /  | >=v12.22.7 | False | não declarado |
| node_modules/scheduler | 0.28.0 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/set-cookie-parser | 2.7.3 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/source-map-js | 1.3.0 | transitiva | True | False |  /  /  | >=6.0.0 | False | não declarado |
| node_modules/std-env | 4.3.0 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/strip-indent | 3.0.0 | transitiva | True | False |  /  /  | >=8 | False | não declarado |
| node_modules/symbol-tree | 3.2.4 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/tailwind-merge | 3.7.3 | direta | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/tailwindcss | 4.3.5 | direta | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/tapable | 2.3.6 | transitiva | True | False |  /  /  | >=6 | False | não declarado |
| node_modules/tiny-invariant | 1.3.3 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/tinybench | 6.2.5 | transitiva | True | False |  /  /  | >=20.0.0 | False | não declarado |
| node_modules/tinyexec | 1.5.1 | transitiva | True | False |  /  /  | >=18 | False | não declarado |
| node_modules/tinyglobby | 0.2.17 | transitiva | True | False |  /  /  | >=12.0.0 | False | não declarado |
| node_modules/tldts | 7.6.6 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/tldts-core | 7.6.6 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/tough-cookie | 6.1.0 | transitiva | True | False |  /  /  | >=16 | False | não declarado |
| node_modules/tr46 | 6.0.0 | transitiva | True | False |  /  /  | >=20 | False | não declarado |
| node_modules/tslib | 2.9.1 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/typescript | 5.9.3 | direta | True | False |  /  /  | >=14.17 | False | não declarado |
| node_modules/undici-types | 6.21.0 | transitiva | True | False |  /  /  | não declarado | False | não declarado |
| node_modules/use-callback-ref | 1.3.3 | transitiva | False | False |  /  /  | >=10 | False | não declarado |
| node_modules/use-sidecar | 1.1.3 | transitiva | False | False |  /  /  | >=10 | False | não declarado |
| node_modules/use-sync-external-store | 1.7.0 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/victory-vendor | 38.1.1 | transitiva | False | False |  /  /  | não declarado | False | não declarado |
| node_modules/vite | 8.4.2 | direta | True | False |  /  /  | ^20.19.0 \|\| >=22.12.0 | False | não declarado |
| node_modules/vitest | 5.1.2 | direta | True | False |  /  /  | ^22.12.0 \|\| ^24.0.0 \|\| >=26.0.0 | False | não declarado |
| node_modules/w3c-xmlserializer | 5.0.0 | transitiva | True | False |  /  /  | >=18 | False | não declarado |
| node_modules/webidl-conversions | 8.0.1 | transitiva | True | False |  /  /  | >=20 | False | não declarado |
| node_modules/whatwg-encoding | 3.1.1 | transitiva | True | False |  /  /  | >=18 | False | Use @exodus/bytes instead for a more spec-conformant and faster implementation |
| node_modules/whatwg-mimetype | 4.0.0 | transitiva | True | False |  /  /  | >=18 | False | não declarado |
| node_modules/whatwg-url | 15.1.0 | transitiva | True | False |  /  /  | >=20 | False | não declarado |
| node_modules/why-is-node-running | 3.2.1 | transitiva | True | False |  /  /  | >=20.11 | False | não declarado |
| node_modules/ws | 8.23.2 | transitiva | True | False |  /  /  | >=10.0.0 | False | não declarado |
| node_modules/xml-name-validator | 5.0.0 | transitiva | True | False |  /  /  | >=18 | False | não declarado |
| node_modules/xmlchars | 2.2.0 | transitiva | True | False |  /  /  | não declarado | False | não declarado |

**Gate:** a lista de depreciações/scripts/plataformas será considerada com npm ls e auditoria. Não há autorização para habilitar scripts. Nenhuma instalação realizada nesta inspeção.

#### Esclarecimento B02 — entradas bundled e correção do verificador

O primeiro verificador próprio interrompeu sua conferência com AssertionError ao exigir resolved/integrity separados de todas as entradas, inclusive seis marcadas inBundle. Esse diagnóstico conservador está preservado no resumo anterior; não significa seis origens externas encontradas. **Nenhum lockfile ou dependência foi alterado para fazê-lo passar.**

Inspeção adicional confirmou seis dependências bundled de @tailwindcss/oxide-wasm32-wasi@4.3.5, explicitamente listadas em bundleDependencies do pai. Conforme a [documentação npm do lockfile](https://docs.npmjs.com/cli/v10/configuring-npm/package-lock-json/), inBundle identifica conteúdo incorporado ao pacote pai. Essas entradas não são seis downloads independentes: a origem e o SRI aplicáveis são os do tarball pai. O pai tem URL HTTPS do registry.npmjs.org e SHA-512. Não se declara autenticidade absoluta por esse mecanismo.

**B02 após classificação correta:** **250 entradas de tarball** com resolved HTTPS exclusivamente registry.npmjs.org e integrity SHA-512; **6 entradas bundled** contidas no tarball pai, sem URL/integrity independentes; **zero origens Git/locais/registros não aprovados ou referências inesperadas**. Foram conferidos os nomes das seis entradas contra a lista bundleDependencies do pai.

**Engines:** todas as faixas Node declaradas nas entradas não raiz aceitam Node 22.18.0, por conferência própria das formas semver presentes; nenhuma engine incompatível encontrada, em complemento ao npm --engine-strict. **Plataforma Linux/x64/glibc:** 34 entradas têm restrições declarativas incompatíveis; 34 entradas excluídas considerando ancestrais; **222 candidatas por OS/CPU/libc** antes de instalar. Esse filtro não garante instalação de todos os opcionais; quantidade efetiva será medida somente após npm ci.

**Depreciação:** whatwg-encoding@3.1.1, transitiva de jsdom, está depreciada com sugestão do publicador para @exodus/bytes. Não é por si só um resultado de auditoria de vulnerabilidade; não será substituída nem haverá upgrade não aprovado. **Lifecycle identificável no lock:** fsevents@2.3.3, opcional Darwin, hasInstallScript=true; sua plataforma não corresponde ao Linux atual. Todos os scripts continuam bloqueados, incluindo opcionais; nenhum comando adicional foi autorizado. Gate de auditoria ainda pendente.

**Comando de conferência da árvore resolvida:** `npm --prefix frontend ls --package-lock-only --all --json --userconfig=/dev/null --globalconfig=/tmp/neuropilot-cp1b-no-global-npmrc --logs-max=0`; retorno **0**, `0.353 s`.

```json
{
  "version": "0.5.0",
  "name": "neuropilot-dashboard",
  "dependencies": {
    "@playwright/test": {
      "version": "1.66.0",
      "resolved": "https://registry.npmjs.org/@playwright/test/-/test-1.66.0.tgz",
      "overridden": false,
      "dependencies": {
        "playwright": {
          "version": "1.66.0",
          "resolved": "https://registry.npmjs.org/playwright/-/playwright-1.66.0.tgz",
          "overridden": false,
          "dependencies": {
            "playwright-core": {
              "version": "1.66.0",
              "resolved": "https://registry.npmjs.org/playwright-core/-/playwright-core-1.66.0.tgz",
              "overridden": false
            }
          }
        }
      }
    },
    "@radix-ui/react-dialog": {
      "version": "1.3.4",
      "resolved": "https://registry.npmjs.org/@radix-ui/react-dialog/-/react-dialog-1.3.4.tgz",
      "overridden": false,
      "dependencies": {
        "@radix-ui/react-compose-refs": {
          "version": "1.1.7",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-compose-refs/-/react-compose-refs-1.1.7.tgz",
          "overridden": false,
          "dependencies": {
            "@types/react": {
              "version": "19.3.3"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-context": {
          "version": "1.3.2",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-context/-/react-context-1.3.2.tgz",
          "overridden": false,
          "dependencies": {
            "@types/react": {
              "version": "19.3.3"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-dismissable-layer": {
          "version": "1.2.4",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-dismissable-layer/-/react-dismissable-layer-1.2.4.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-compose-refs": {
              "version": "1.1.7"
            },
            "@radix-ui/react-primitive": {
              "version": "2.2.3"
            },
            "@radix-ui/react-use-callback-ref": {
              "version": "1.1.7"
            },
            "@radix-ui/react-use-effect-event": {
              "version": "0.0.7",
              "resolved": "https://registry.npmjs.org/@radix-ui/react-use-effect-event/-/react-use-effect-event-0.0.7.tgz",
              "overridden": false,
              "dependencies": {
                "@radix-ui/react-use-layout-effect": {
                  "version": "1.1.6"
                },
                "@types/react": {
                  "version": "19.3.3"
                },
                "react": {
                  "version": "19.3.1"
                }
              }
            },
            "@radix-ui/utils": {
              "version": "0.0.5"
            },
            "@types/react-dom": {
              "version": "19.3.0"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-focus-guards": {
          "version": "1.2.2",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-focus-guards/-/react-focus-guards-1.2.2.tgz",
          "overridden": false,
          "dependencies": {
            "@types/react": {
              "version": "19.3.3"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-focus-scope": {
          "version": "1.3.4",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-focus-scope/-/react-focus-scope-1.3.4.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-compose-refs": {
              "version": "1.1.7"
            },
            "@radix-ui/react-primitive": {
              "version": "2.2.3"
            },
            "@radix-ui/react-use-callback-ref": {
              "version": "1.1.7"
            },
            "@types/react-dom": {
              "version": "19.3.0"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-id": {
          "version": "1.1.6",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-id/-/react-id-1.1.6.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-use-layout-effect": {
              "version": "1.1.6"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-portal": {
          "version": "1.2.3",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-portal/-/react-portal-1.2.3.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-primitive": {
              "version": "2.2.3"
            },
            "@radix-ui/react-use-layout-effect": {
              "version": "1.1.6"
            },
            "@types/react-dom": {
              "version": "19.3.0"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-presence": {
          "version": "1.1.13",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-presence/-/react-presence-1.1.13.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-use-layout-effect": {
              "version": "1.1.6"
            },
            "@types/react-dom": {
              "version": "19.3.0"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-primitive": {
          "version": "2.2.3",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-primitive/-/react-primitive-2.2.3.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-slot": {
              "version": "1.5.3"
            },
            "@types/react-dom": {
              "version": "19.3.0"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-slot": {
          "version": "1.5.3",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-slot/-/react-slot-1.5.3.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-compose-refs": {
              "version": "1.1.7"
            },
            "@radix-ui/utils": {
              "version": "0.0.5"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-use-controllable-state": {
          "version": "1.3.3",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-use-controllable-state/-/react-use-controllable-state-1.3.3.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-use-effect-event": {
              "version": "0.0.7"
            },
            "@radix-ui/react-use-layout-effect": {
              "version": "1.1.6"
            },
            "@radix-ui/utils": {
              "version": "0.0.5"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-use-layout-effect": {
          "version": "1.1.6",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-use-layout-effect/-/react-use-layout-effect-1.1.6.tgz",
          "overridden": false,
          "dependencies": {
            "@types/react": {
              "version": "19.3.3"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/utils": {
          "version": "0.0.5",
          "resolved": "https://registry.npmjs.org/@radix-ui/utils/-/utils-0.0.5.tgz",
          "overridden": false,
          "dependencies": {
            "@types/react-dom": {
              "version": "19.3.0"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@types/react-dom": {
          "version": "19.3.0"
        },
        "@types/react": {
          "version": "19.3.3"
        },
        "react-dom": {
          "version": "19.3.1"
        },
        "react-remove-scroll": {
          "version": "2.7.2",
          "resolved": "https://registry.npmjs.org/react-remove-scroll/-/react-remove-scroll-2.7.2.tgz",
          "overridden": false,
          "dependencies": {
            "@types/react": {
              "version": "19.3.3"
            },
            "react-remove-scroll-bar": {
              "version": "2.3.9",
              "resolved": "https://registry.npmjs.org/react-remove-scroll-bar/-/react-remove-scroll-bar-2.3.9.tgz",
              "overridden": false,
              "dependencies": {
                "@types/react": {
                  "version": "19.3.3"
                },
                "react-style-singleton": {
                  "version": "2.2.3"
                },
                "react": {
                  "version": "19.3.1"
                },
                "tslib": {
                  "version": "2.9.1"
                }
              }
            },
            "react-style-singleton": {
              "version": "2.2.3",
              "resolved": "https://registry.npmjs.org/react-style-singleton/-/react-style-singleton-2.2.3.tgz",
              "overridden": false,
              "dependencies": {
                "@types/react": {
                  "version": "19.3.3"
                },
                "get-nonce": {
                  "version": "1.0.1",
                  "resolved": "https://registry.npmjs.org/get-nonce/-/get-nonce-1.0.1.tgz",
                  "overridden": false
                },
                "react": {
                  "version": "19.3.1"
                },
                "tslib": {
                  "version": "2.9.1"
                }
              }
            },
            "react": {
              "version": "19.3.1"
            },
            "tslib": {
              "version": "2.9.1",
              "resolved": "https://registry.npmjs.org/tslib/-/tslib-2.9.1.tgz",
              "overridden": false
            },
            "use-callback-ref": {
              "version": "1.3.3",
              "resolved": "https://registry.npmjs.org/use-callback-ref/-/use-callback-ref-1.3.3.tgz",
              "overridden": false,
              "dependencies": {
                "@types/react": {
                  "version": "19.3.3"
                },
                "react": {
                  "version": "19.3.1"
                },
                "tslib": {
                  "version": "2.9.1"
                }
              }
            },
            "use-sidecar": {
              "version": "1.1.3",
              "resolved": "https://registry.npmjs.org/use-sidecar/-/use-sidecar-1.1.3.tgz",
              "overridden": false,
              "dependencies": {
                "@types/react": {
                  "version": "19.3.3"
                },
                "detect-node-es": {
                  "version": "1.1.0",
                  "resolved": "https://registry.npmjs.org/detect-node-es/-/detect-node-es-1.1.0.tgz",
                  "overridden": false
                },
                "react": {
                  "version": "19.3.1"
                },
                "tslib": {
                  "version": "2.9.1"
                }
              }
            }
          }
        },
        "react": {
          "version": "19.3.1"
        }
      }
    },
    "@radix-ui/react-select": {
      "version": "2.4.4",
      "resolved": "https://registry.npmjs.org/@radix-ui/react-select/-/react-select-2.4.4.tgz",
      "overridden": false,
      "dependencies": {
        "@radix-ui/react-collection": {
          "version": "1.2.3",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-collection/-/react-collection-1.2.3.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-compose-refs": {
              "version": "1.1.7"
            },
            "@radix-ui/react-context": {
              "version": "1.3.2"
            },
            "@radix-ui/react-primitive": {
              "version": "2.2.3"
            },
            "@radix-ui/react-slot": {
              "version": "1.5.3"
            },
            "@radix-ui/react-use-layout-effect": {
              "version": "1.1.6"
            },
            "@types/react-dom": {
              "version": "19.3.0"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-compose-refs": {
          "version": "1.1.7"
        },
        "@radix-ui/react-context": {
          "version": "1.3.2"
        },
        "@radix-ui/react-direction": {
          "version": "1.2.2",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-direction/-/react-direction-1.2.2.tgz",
          "overridden": false,
          "dependencies": {
            "@types/react": {
              "version": "19.3.3"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-dismissable-layer": {
          "version": "1.2.4"
        },
        "@radix-ui/react-focus-guards": {
          "version": "1.2.2"
        },
        "@radix-ui/react-focus-scope": {
          "version": "1.3.4"
        },
        "@radix-ui/react-id": {
          "version": "1.1.6"
        },
        "@radix-ui/react-popper": {
          "version": "1.4.3",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-popper/-/react-popper-1.4.3.tgz",
          "overridden": false,
          "dependencies": {
            "@floating-ui/react-dom": {
              "version": "2.1.9",
              "resolved": "https://registry.npmjs.org/@floating-ui/react-dom/-/react-dom-2.1.9.tgz",
              "overridden": false,
              "dependencies": {
                "@floating-ui/dom": {
                  "version": "1.8.0",
                  "resolved": "https://registry.npmjs.org/@floating-ui/dom/-/dom-1.8.0.tgz",
                  "overridden": false,
                  "dependencies": {
                    "@floating-ui/core": {
                      "version": "1.8.0",
                      "resolved": "https://registry.npmjs.org/@floating-ui/core/-/core-1.8.0.tgz",
                      "overridden": false,
                      "dependencies": {
                        "@floating-ui/utils": {
                          "version": "0.2.12"
                        }
                      }
                    },
                    "@floating-ui/utils": {
                      "version": "0.2.12",
                      "resolved": "https://registry.npmjs.org/@floating-ui/utils/-/utils-0.2.12.tgz",
                      "overridden": false
                    }
                  }
                },
                "react-dom": {
                  "version": "19.3.1"
                },
                "react": {
                  "version": "19.3.1"
                }
              }
            },
            "@radix-ui/react-arrow": {
              "version": "1.1.20",
              "resolved": "https://registry.npmjs.org/@radix-ui/react-arrow/-/react-arrow-1.1.20.tgz",
              "overridden": false,
              "dependencies": {
                "@radix-ui/react-primitive": {
                  "version": "2.2.3"
                },
                "@types/react-dom": {
                  "version": "19.3.0"
                },
                "@types/react": {
                  "version": "19.3.3"
                },
                "react-dom": {
                  "version": "19.3.1"
                },
                "react": {
                  "version": "19.3.1"
                }
              }
            },
            "@radix-ui/react-compose-refs": {
              "version": "1.1.7"
            },
            "@radix-ui/react-context": {
              "version": "1.3.2"
            },
            "@radix-ui/react-primitive": {
              "version": "2.2.3"
            },
            "@radix-ui/react-use-callback-ref": {
              "version": "1.1.7"
            },
            "@radix-ui/react-use-layout-effect": {
              "version": "1.1.6"
            },
            "@radix-ui/react-use-size": {
              "version": "1.1.7",
              "resolved": "https://registry.npmjs.org/@radix-ui/react-use-size/-/react-use-size-1.1.7.tgz",
              "overridden": false,
              "dependencies": {
                "@radix-ui/react-use-layout-effect": {
                  "version": "1.1.6"
                },
                "@types/react": {
                  "version": "19.3.3"
                },
                "react": {
                  "version": "19.3.1"
                }
              }
            },
            "@radix-ui/utils": {
              "version": "0.0.5"
            },
            "@types/react-dom": {
              "version": "19.3.0"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-portal": {
          "version": "1.2.3"
        },
        "@radix-ui/react-presence": {
          "version": "1.1.13"
        },
        "@radix-ui/react-primitive": {
          "version": "2.2.3"
        },
        "@radix-ui/react-slot": {
          "version": "1.5.3"
        },
        "@radix-ui/react-use-callback-ref": {
          "version": "1.1.7",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-use-callback-ref/-/react-use-callback-ref-1.1.7.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-use-layout-effect": {
              "version": "1.1.6"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-use-controllable-state": {
          "version": "1.3.3"
        },
        "@radix-ui/react-use-layout-effect": {
          "version": "1.1.6"
        },
        "@radix-ui/react-visually-hidden": {
          "version": "1.2.16",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-visually-hidden/-/react-visually-hidden-1.2.16.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-primitive": {
              "version": "2.2.3"
            },
            "@types/react-dom": {
              "version": "19.3.0"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/utils": {
          "version": "0.0.5"
        },
        "@types/react-dom": {
          "version": "19.3.0"
        },
        "@types/react": {
          "version": "19.3.3"
        },
        "react-dom": {
          "version": "19.3.1"
        },
        "react-remove-scroll": {
          "version": "2.7.2"
        },
        "react": {
          "version": "19.3.1"
        }
      }
    },
    "@radix-ui/react-tooltip": {
      "version": "1.4.4",
      "resolved": "https://registry.npmjs.org/@radix-ui/react-tooltip/-/react-tooltip-1.4.4.tgz",
      "overridden": false,
      "dependencies": {
        "@radix-ui/react-compose-refs": {
          "version": "1.1.7"
        },
        "@radix-ui/react-context": {
          "version": "1.3.2"
        },
        "@radix-ui/react-dismissable-layer": {
          "version": "1.2.4"
        },
        "@radix-ui/react-focus-scope": {
          "version": "1.3.4"
        },
        "@radix-ui/react-id": {
          "version": "1.1.6"
        },
        "@radix-ui/react-popper": {
          "version": "1.4.3"
        },
        "@radix-ui/react-portal": {
          "version": "1.2.3"
        },
        "@radix-ui/react-presence": {
          "version": "1.1.13"
        },
        "@radix-ui/react-primitive": {
          "version": "2.2.3"
        },
        "@radix-ui/react-slot": {
          "version": "1.5.3"
        },
        "@radix-ui/react-use-controllable-state": {
          "version": "1.3.3"
        },
        "@radix-ui/react-use-layout-effect": {
          "version": "1.1.6"
        },
        "@radix-ui/react-visually-hidden": {
          "version": "1.2.16"
        },
        "@radix-ui/utils": {
          "version": "0.0.5"
        },
        "@types/react-dom": {
          "version": "19.3.0"
        },
        "@types/react": {
          "version": "19.3.3"
        },
        "react-dom": {
          "version": "19.3.1"
        },
        "react": {
          "version": "19.3.1"
        }
      }
    },
    "@tailwindcss/vite": {
      "version": "4.3.5",
      "resolved": "https://registry.npmjs.org/@tailwindcss/vite/-/vite-4.3.5.tgz",
      "overridden": false,
      "dependencies": {
        "@tailwindcss/node": {
          "version": "4.3.5",
          "resolved": "https://registry.npmjs.org/@tailwindcss/node/-/node-4.3.5.tgz",
          "overridden": false,
          "dependencies": {
            "@jridgewell/remapping": {
              "version": "2.3.5",
              "resolved": "https://registry.npmjs.org/@jridgewell/remapping/-/remapping-2.3.5.tgz",
              "overridden": false,
              "dependencies": {
                "@jridgewell/gen-mapping": {
                  "version": "0.3.13",
                  "resolved": "https://registry.npmjs.org/@jridgewell/gen-mapping/-/gen-mapping-0.3.13.tgz",
                  "overridden": false,
                  "dependencies": {
                    "@jridgewell/sourcemap-codec": {
                      "version": "1.6.0"
                    },
                    "@jridgewell/trace-mapping": {
                      "version": "0.3.31"
                    }
                  }
                },
                "@jridgewell/trace-mapping": {
                  "version": "0.3.31"
                }
              }
            },
            "enhanced-resolve": {
              "version": "5.27.2",
              "resolved": "https://registry.npmjs.org/enhanced-resolve/-/enhanced-resolve-5.27.2.tgz",
              "overridden": false,
              "dependencies": {
                "graceful-fs": {
                  "version": "4.2.12",
                  "resolved": "https://registry.npmjs.org/graceful-fs/-/graceful-fs-4.2.12.tgz",
                  "overridden": false
                },
                "tapable": {
                  "version": "2.3.6",
                  "resolved": "https://registry.npmjs.org/tapable/-/tapable-2.3.6.tgz",
                  "overridden": false
                }
              }
            },
            "jiti": {
              "version": "2.7.0"
            },
            "lightningcss": {
              "version": "1.33.0"
            },
            "magic-string": {
              "version": "1.4.5"
            },
            "source-map-js": {
              "version": "1.3.0",
              "resolved": "https://registry.npmjs.org/source-map-js/-/source-map-js-1.3.0.tgz",
              "overridden": false
            },
            "tailwindcss": {
              "version": "4.3.5"
            }
          }
        },
        "@tailwindcss/oxide": {
          "version": "4.3.5",
          "resolved": "https://registry.npmjs.org/@tailwindcss/oxide/-/oxide-4.3.5.tgz",
          "overridden": false,
          "dependencies": {
            "@tailwindcss/oxide-android-arm64": {
              "version": "4.3.5",
              "resolved": "https://registry.npmjs.org/@tailwindcss/oxide-android-arm64/-/oxide-android-arm64-4.3.5.tgz",
              "overridden": false
            },
            "@tailwindcss/oxide-darwin-arm64": {
              "version": "4.3.5",
              "resolved": "https://registry.npmjs.org/@tailwindcss/oxide-darwin-arm64/-/oxide-darwin-arm64-4.3.5.tgz",
              "overridden": false
            },
            "@tailwindcss/oxide-darwin-x64": {
              "version": "4.3.5",
              "resolved": "https://registry.npmjs.org/@tailwindcss/oxide-darwin-x64/-/oxide-darwin-x64-4.3.5.tgz",
              "overridden": false
            },
            "@tailwindcss/oxide-freebsd-x64": {
              "version": "4.3.5",
              "resolved": "https://registry.npmjs.org/@tailwindcss/oxide-freebsd-x64/-/oxide-freebsd-x64-4.3.5.tgz",
              "overridden": false
            },
            "@tailwindcss/oxide-linux-arm-gnueabihf": {
              "version": "4.3.5",
              "resolved": "https://registry.npmjs.org/@tailwindcss/oxide-linux-arm-gnueabihf/-/oxide-linux-arm-gnueabihf-4.3.5.tgz",
              "overridden": false
            },
            "@tailwindcss/oxide-linux-arm64-gnu": {
              "version": "4.3.5",
              "resolved": "https://registry.npmjs.org/@tailwindcss/oxide-linux-arm64-gnu/-/oxide-linux-arm64-gnu-4.3.5.tgz",
              "overridden": false
            },
            "@tailwindcss/oxide-linux-arm64-musl": {
              "version": "4.3.5",
              "resolved": "https://registry.npmjs.org/@tailwindcss/oxide-linux-arm64-musl/-/oxide-linux-arm64-musl-4.3.5.tgz",
              "overridden": false
            },
            "@tailwindcss/oxide-linux-x64-gnu": {
              "version": "4.3.5",
              "resolved": "https://registry.npmjs.org/@tailwindcss/oxide-linux-x64-gnu/-/oxide-linux-x64-gnu-4.3.5.tgz",
              "overridden": false
            },
            "@tailwindcss/oxide-linux-x64-musl": {
              "version": "4.3.5",
              "resolved": "https://registry.npmjs.org/@tailwindcss/oxide-linux-x64-musl/-/oxide-linux-x64-musl-4.3.5.tgz",
              "overridden": false
            },
            "@tailwindcss/oxide-wasm32-wasi": {
              "version": "4.3.5",
              "resolved": "https://registry.npmjs.org/@tailwindcss/oxide-wasm32-wasi/-/oxide-wasm32-wasi-4.3.5.tgz",
              "overridden": false,
              "dependencies": {
                "@emnapi/core": {
                  "version": "1.11.3",
                  "overridden": false,
                  "dependencies": {
                    "@emnapi/wasi-threads": {
                      "version": "1.2.3"
                    },
                    "tslib": {
                      "version": "2.8.1"
                    }
                  }
                },
                "@emnapi/runtime": {
                  "version": "1.11.3",
                  "overridden": false,
                  "dependencies": {
                    "tslib": {
                      "version": "2.8.1"
                    }
                  }
                },
                "@emnapi/wasi-threads": {
                  "version": "1.2.3",
                  "overridden": false,
                  "dependencies": {
                    "tslib": {
                      "version": "2.8.1"
                    }
                  }
                },
                "@napi-rs/wasm-runtime": {
                  "version": "1.2.2",
                  "overridden": false,
                  "dependencies": {
                    "@emnapi/core": {
                      "version": "1.11.3"
                    },
                    "@emnapi/runtime": {
                      "version": "1.11.3"
                    },
                    "@tybys/wasm-util": {
                      "version": "0.10.3"
                    }
                  }
                },
                "@tybys/wasm-util": {
                  "version": "0.10.3",
                  "overridden": false,
                  "dependencies": {
                    "tslib": {
                      "version": "2.8.1"
                    }
                  }
                },
                "tslib": {
                  "version": "2.8.1",
                  "overridden": false
                }
              }
            },
            "@tailwindcss/oxide-win32-arm64-msvc": {
              "version": "4.3.5",
              "resolved": "https://registry.npmjs.org/@tailwindcss/oxide-win32-arm64-msvc/-/oxide-win32-arm64-msvc-4.3.5.tgz",
              "overridden": false
            },
            "@tailwindcss/oxide-win32-x64-msvc": {
              "version": "4.3.5",
              "resolved": "https://registry.npmjs.org/@tailwindcss/oxide-win32-x64-msvc/-/oxide-win32-x64-msvc-4.3.5.tgz",
              "overridden": false
            }
          }
        },
        "tailwindcss": {
          "version": "4.3.5"
        },
        "vite": {
          "version": "8.4.2"
        }
      }
    },
    "@testing-library/dom": {
      "version": "10.4.2",
      "resolved": "https://registry.npmjs.org/@testing-library/dom/-/dom-10.4.2.tgz",
      "overridden": false,
      "dependencies": {
        "@babel/code-frame": {
          "version": "7.29.17",
          "resolved": "https://registry.npmjs.org/@babel/code-frame/-/code-frame-7.29.17.tgz",
          "overridden": false,
          "dependencies": {
            "@babel/helper-validator-identifier": {
              "version": "7.29.17",
              "resolved": "https://registry.npmjs.org/@babel/helper-validator-identifier/-/helper-validator-identifier-7.29.17.tgz",
              "overridden": false
            },
            "js-tokens": {
              "version": "4.0.0",
              "resolved": "https://registry.npmjs.org/js-tokens/-/js-tokens-4.0.0.tgz",
              "overridden": false
            },
            "picocolors": {
              "version": "1.1.1"
            }
          }
        },
        "@babel/runtime": {
          "version": "7.29.17",
          "resolved": "https://registry.npmjs.org/@babel/runtime/-/runtime-7.29.17.tgz",
          "overridden": false
        },
        "@types/aria-query": {
          "version": "5.0.4",
          "resolved": "https://registry.npmjs.org/@types/aria-query/-/aria-query-5.0.4.tgz",
          "overridden": false
        },
        "aria-query": {
          "version": "5.3.0",
          "resolved": "https://registry.npmjs.org/aria-query/-/aria-query-5.3.0.tgz",
          "overridden": false,
          "dependencies": {
            "dequal": {
              "version": "2.0.3",
              "resolved": "https://registry.npmjs.org/dequal/-/dequal-2.0.3.tgz",
              "overridden": false
            }
          }
        },
        "dom-accessibility-api": {
          "version": "0.5.16",
          "resolved": "https://registry.npmjs.org/dom-accessibility-api/-/dom-accessibility-api-0.5.16.tgz",
          "overridden": false
        },
        "lz-string": {
          "version": "1.5.0",
          "resolved": "https://registry.npmjs.org/lz-string/-/lz-string-1.5.0.tgz",
          "overridden": false
        },
        "picocolors": {
          "version": "1.1.1",
          "resolved": "https://registry.npmjs.org/picocolors/-/picocolors-1.1.1.tgz",
          "overridden": false
        },
        "pretty-format": {
          "version": "27.5.1",
          "resolved": "https://registry.npmjs.org/pretty-format/-/pretty-format-27.5.1.tgz",
          "overridden": false,
          "dependencies": {
            "ansi-regex": {
              "version": "5.0.1",
              "resolved": "https://registry.npmjs.org/ansi-regex/-/ansi-regex-5.0.1.tgz",
              "overridden": false
            },
            "ansi-styles": {
              "version": "5.2.0",
              "resolved": "https://registry.npmjs.org/ansi-styles/-/ansi-styles-5.2.0.tgz",
              "overridden": false
            },
            "react-is": {
              "version": "17.0.2",
              "resolved": "https://registry.npmjs.org/react-is/-/react-is-17.0.2.tgz",
              "overridden": false
            }
          }
        }
      }
    },
    "@testing-library/jest-dom": {
      "version": "8.0.0",
      "resolved": "https://registry.npmjs.org/@testing-library/jest-dom/-/jest-dom-8.0.0.tgz",
      "overridden": false,
      "dependencies": {
        "@adobe/css-tools": {
          "version": "4.5.0",
          "resolved": "https://registry.npmjs.org/@adobe/css-tools/-/css-tools-4.5.0.tgz",
          "overridden": false
        },
        "@testing-library/dom": {
          "version": "10.4.2"
        },
        "aria-query": {
          "version": "5.3.0"
        },
        "css.escape": {
          "version": "1.5.1",
          "resolved": "https://registry.npmjs.org/css.escape/-/css.escape-1.5.1.tgz",
          "overridden": false
        },
        "dom-accessibility-api": {
          "version": "0.6.3",
          "resolved": "https://registry.npmjs.org/dom-accessibility-api/-/dom-accessibility-api-0.6.3.tgz",
          "overridden": false
        },
        "picocolors": {
          "version": "1.1.1"
        },
        "redent": {
          "version": "3.0.0",
          "resolved": "https://registry.npmjs.org/redent/-/redent-3.0.0.tgz",
          "overridden": false,
          "dependencies": {
            "indent-string": {
              "version": "4.0.0",
              "resolved": "https://registry.npmjs.org/indent-string/-/indent-string-4.0.0.tgz",
              "overridden": false
            },
            "strip-indent": {
              "version": "3.0.0",
              "resolved": "https://registry.npmjs.org/strip-indent/-/strip-indent-3.0.0.tgz",
              "overridden": false,
              "dependencies": {
                "min-indent": {
                  "version": "1.0.1",
                  "resolved": "https://registry.npmjs.org/min-indent/-/min-indent-1.0.1.tgz",
                  "overridden": false
                }
              }
            }
          }
        },
        "vitest": {
          "version": "5.1.2"
        }
      }
    },
    "@testing-library/react": {
      "version": "16.3.3",
      "resolved": "https://registry.npmjs.org/@testing-library/react/-/react-16.3.3.tgz",
      "overridden": false,
      "dependencies": {
        "@babel/runtime": {
          "version": "7.29.17"
        },
        "@testing-library/dom": {
          "version": "10.4.2"
        },
        "@types/react-dom": {
          "version": "19.3.0"
        },
        "@types/react": {
          "version": "19.3.3"
        },
        "react-dom": {
          "version": "19.3.1"
        },
        "react": {
          "version": "19.3.1"
        }
      }
    },
    "@testing-library/user-event": {
      "version": "14.6.15",
      "resolved": "https://registry.npmjs.org/@testing-library/user-event/-/user-event-14.6.15.tgz",
      "overridden": false,
      "dependencies": {
        "@testing-library/dom": {
          "version": "10.4.2"
        }
      }
    },
    "@types/node": {
      "version": "22.18.13",
      "resolved": "https://registry.npmjs.org/@types/node/-/node-22.18.13.tgz",
      "overridden": false,
      "dependencies": {
        "undici-types": {
          "version": "6.21.0",
          "resolved": "https://registry.npmjs.org/undici-types/-/undici-types-6.21.0.tgz",
          "overridden": false
        }
      }
    },
    "@types/react-dom": {
      "version": "19.3.0",
      "resolved": "https://registry.npmjs.org/@types/react-dom/-/react-dom-19.3.0.tgz",
      "overridden": false,
      "dependencies": {
        "@types/react": {
          "version": "19.3.3"
        }
      }
    },
    "@types/react": {
      "version": "19.3.3",
      "resolved": "https://registry.npmjs.org/@types/react/-/react-19.3.3.tgz",
      "overridden": false,
      "dependencies": {
        "csstype": {
          "version": "3.2.4",
          "resolved": "https://registry.npmjs.org/csstype/-/csstype-3.2.4.tgz",
          "overridden": false
        }
      }
    },
    "@vitejs/plugin-react": {
      "version": "6.3.1",
      "resolved": "https://registry.npmjs.org/@vitejs/plugin-react/-/plugin-react-6.3.1.tgz",
      "overridden": false,
      "dependencies": {
        "@rolldown/plugin-babel": {},
        "@rolldown/pluginutils": {
          "version": "1.1.2",
          "resolved": "https://registry.npmjs.org/@rolldown/pluginutils/-/pluginutils-1.1.2.tgz",
          "overridden": false
        },
        "babel-plugin-react-compiler": {},
        "oxc-transform-react": {},
        "vite": {
          "version": "8.4.2"
        }
      }
    },
    "axe-core": {
      "version": "4.14.1",
      "resolved": "https://registry.npmjs.org/axe-core/-/axe-core-4.14.1.tgz",
      "overridden": false
    },
    "class-variance-authority": {
      "version": "0.7.1",
      "resolved": "https://registry.npmjs.org/class-variance-authority/-/class-variance-authority-0.7.1.tgz",
      "overridden": false,
      "dependencies": {
        "clsx": {
          "version": "2.1.1"
        }
      }
    },
    "clsx": {
      "version": "2.1.1",
      "resolved": "https://registry.npmjs.org/clsx/-/clsx-2.1.1.tgz",
      "overridden": false
    },
    "jsdom": {
      "version": "27.2.0",
      "resolved": "https://registry.npmjs.org/jsdom/-/jsdom-27.2.0.tgz",
      "overridden": false,
      "dependencies": {
        "@acemir/cssom": {
          "version": "0.9.33",
          "resolved": "https://registry.npmjs.org/@acemir/cssom/-/cssom-0.9.33.tgz",
          "overridden": false
        },
        "@asamuzakjp/dom-selector": {
          "version": "6.8.1",
          "resolved": "https://registry.npmjs.org/@asamuzakjp/dom-selector/-/dom-selector-6.8.1.tgz",
          "overridden": false,
          "dependencies": {
            "@asamuzakjp/nwsapi": {
              "version": "2.3.9",
              "resolved": "https://registry.npmjs.org/@asamuzakjp/nwsapi/-/nwsapi-2.3.9.tgz",
              "overridden": false
            },
            "bidi-js": {
              "version": "1.1.0",
              "resolved": "https://registry.npmjs.org/bidi-js/-/bidi-js-1.1.0.tgz",
              "overridden": false,
              "dependencies": {
                "require-from-string": {
                  "version": "2.0.2",
                  "resolved": "https://registry.npmjs.org/require-from-string/-/require-from-string-2.0.2.tgz",
                  "overridden": false
                }
              }
            },
            "css-tree": {
              "version": "3.2.1",
              "resolved": "https://registry.npmjs.org/css-tree/-/css-tree-3.2.1.tgz",
              "overridden": false,
              "dependencies": {
                "mdn-data": {
                  "version": "2.27.1",
                  "resolved": "https://registry.npmjs.org/mdn-data/-/mdn-data-2.27.1.tgz",
                  "overridden": false
                },
                "source-map-js": {
                  "version": "1.3.0"
                }
              }
            },
            "is-potential-custom-element-name": {
              "version": "1.0.1"
            },
            "lru-cache": {
              "version": "11.6.0",
              "resolved": "https://registry.npmjs.org/lru-cache/-/lru-cache-11.6.0.tgz",
              "overridden": false
            }
          }
        },
        "canvas": {},
        "cssstyle": {
          "version": "5.3.7",
          "resolved": "https://registry.npmjs.org/cssstyle/-/cssstyle-5.3.7.tgz",
          "overridden": false,
          "dependencies": {
            "@asamuzakjp/css-color": {
              "version": "4.1.2",
              "resolved": "https://registry.npmjs.org/@asamuzakjp/css-color/-/css-color-4.1.2.tgz",
              "overridden": false,
              "dependencies": {
                "@csstools/css-calc": {
                  "version": "3.4.4",
                  "resolved": "https://registry.npmjs.org/@csstools/css-calc/-/css-calc-3.4.4.tgz",
                  "overridden": false,
                  "dependencies": {
                    "@csstools/css-parser-algorithms": {
                      "version": "4.0.3"
                    },
                    "@csstools/css-tokenizer": {
                      "version": "4.0.3"
                    }
                  }
                },
                "@csstools/css-color-parser": {
                  "version": "4.2.8",
                  "resolved": "https://registry.npmjs.org/@csstools/css-color-parser/-/css-color-parser-4.2.8.tgz",
                  "overridden": false,
                  "dependencies": {
                    "@csstools/color-helpers": {
                      "version": "6.1.3",
                      "resolved": "https://registry.npmjs.org/@csstools/color-helpers/-/color-helpers-6.1.3.tgz",
                      "overridden": false
                    },
                    "@csstools/css-calc": {
                      "version": "3.4.4"
                    },
                    "@csstools/css-parser-algorithms": {
                      "version": "4.0.3"
                    },
                    "@csstools/css-tokenizer": {
                      "version": "4.0.3"
                    }
                  }
                },
                "@csstools/css-parser-algorithms": {
                  "version": "4.0.3",
                  "resolved": "https://registry.npmjs.org/@csstools/css-parser-algorithms/-/css-parser-algorithms-4.0.3.tgz",
                  "overridden": false,
                  "dependencies": {
                    "@csstools/css-tokenizer": {
                      "version": "4.0.3"
                    }
                  }
                },
                "@csstools/css-tokenizer": {
                  "version": "4.0.3",
                  "resolved": "https://registry.npmjs.org/@csstools/css-tokenizer/-/css-tokenizer-4.0.3.tgz",
                  "overridden": false
                },
                "lru-cache": {
                  "version": "11.6.0"
                }
              }
            },
            "@csstools/css-syntax-patches-for-csstree": {
              "version": "1.1.17",
              "resolved": "https://registry.npmjs.org/@csstools/css-syntax-patches-for-csstree/-/css-syntax-patches-for-csstree-1.1.17.tgz",
              "overridden": false,
              "dependencies": {
                "css-tree": {
                  "version": "3.2.1"
                }
              }
            },
            "css-tree": {
              "version": "3.2.1"
            },
            "lru-cache": {
              "version": "11.6.0"
            }
          }
        },
        "data-urls": {
          "version": "6.0.1",
          "resolved": "https://registry.npmjs.org/data-urls/-/data-urls-6.0.1.tgz",
          "overridden": false,
          "dependencies": {
            "whatwg-mimetype": {
              "version": "5.0.0",
              "resolved": "https://registry.npmjs.org/whatwg-mimetype/-/whatwg-mimetype-5.0.0.tgz",
              "overridden": false
            },
            "whatwg-url": {
              "version": "15.1.0"
            }
          }
        },
        "decimal.js": {
          "version": "10.6.0",
          "resolved": "https://registry.npmjs.org/decimal.js/-/decimal.js-10.6.0.tgz",
          "overridden": false
        },
        "html-encoding-sniffer": {
          "version": "4.0.0",
          "resolved": "https://registry.npmjs.org/html-encoding-sniffer/-/html-encoding-sniffer-4.0.0.tgz",
          "overridden": false,
          "dependencies": {
            "whatwg-encoding": {
              "version": "3.1.1"
            }
          }
        },
        "http-proxy-agent": {
          "version": "7.0.2",
          "resolved": "https://registry.npmjs.org/http-proxy-agent/-/http-proxy-agent-7.0.2.tgz",
          "overridden": false,
          "dependencies": {
            "agent-base": {
              "version": "7.1.4",
              "resolved": "https://registry.npmjs.org/agent-base/-/agent-base-7.1.4.tgz",
              "overridden": false
            },
            "debug": {
              "version": "4.4.3",
              "resolved": "https://registry.npmjs.org/debug/-/debug-4.4.3.tgz",
              "overridden": false,
              "dependencies": {
                "ms": {
                  "version": "2.1.3",
                  "resolved": "https://registry.npmjs.org/ms/-/ms-2.1.3.tgz",
                  "overridden": false
                }
              }
            }
          }
        },
        "https-proxy-agent": {
          "version": "7.0.6",
          "resolved": "https://registry.npmjs.org/https-proxy-agent/-/https-proxy-agent-7.0.6.tgz",
          "overridden": false,
          "dependencies": {
            "agent-base": {
              "version": "7.1.4"
            },
            "debug": {
              "version": "4.4.3"
            }
          }
        },
        "is-potential-custom-element-name": {
          "version": "1.0.1",
          "resolved": "https://registry.npmjs.org/is-potential-custom-element-name/-/is-potential-custom-element-name-1.0.1.tgz",
          "overridden": false
        },
        "parse5": {
          "version": "8.1.1",
          "resolved": "https://registry.npmjs.org/parse5/-/parse5-8.1.1.tgz",
          "overridden": false,
          "dependencies": {
            "entities": {
              "version": "9.0.0",
              "resolved": "https://registry.npmjs.org/entities/-/entities-9.0.0.tgz",
              "overridden": false
            }
          }
        },
        "saxes": {
          "version": "6.0.0",
          "resolved": "https://registry.npmjs.org/saxes/-/saxes-6.0.0.tgz",
          "overridden": false,
          "dependencies": {
            "xmlchars": {
              "version": "2.2.0",
              "resolved": "https://registry.npmjs.org/xmlchars/-/xmlchars-2.2.0.tgz",
              "overridden": false
            }
          }
        },
        "symbol-tree": {
          "version": "3.2.4",
          "resolved": "https://registry.npmjs.org/symbol-tree/-/symbol-tree-3.2.4.tgz",
          "overridden": false
        },
        "tough-cookie": {
          "version": "6.1.0",
          "resolved": "https://registry.npmjs.org/tough-cookie/-/tough-cookie-6.1.0.tgz",
          "overridden": false,
          "dependencies": {
            "tldts": {
              "version": "7.6.6",
              "resolved": "https://registry.npmjs.org/tldts/-/tldts-7.6.6.tgz",
              "overridden": false,
              "dependencies": {
                "tldts-core": {
                  "version": "7.6.6",
                  "resolved": "https://registry.npmjs.org/tldts-core/-/tldts-core-7.6.6.tgz",
                  "overridden": false
                }
              }
            }
          }
        },
        "w3c-xmlserializer": {
          "version": "5.0.0",
          "resolved": "https://registry.npmjs.org/w3c-xmlserializer/-/w3c-xmlserializer-5.0.0.tgz",
          "overridden": false,
          "dependencies": {
            "xml-name-validator": {
              "version": "5.0.0"
            }
          }
        },
        "webidl-conversions": {
          "version": "8.0.1",
          "resolved": "https://registry.npmjs.org/webidl-conversions/-/webidl-conversions-8.0.1.tgz",
          "overridden": false
        },
        "whatwg-encoding": {
          "version": "3.1.1",
          "resolved": "https://registry.npmjs.org/whatwg-encoding/-/whatwg-encoding-3.1.1.tgz",
          "overridden": false,
          "dependencies": {
            "iconv-lite": {
              "version": "0.6.3",
              "resolved": "https://registry.npmjs.org/iconv-lite/-/iconv-lite-0.6.3.tgz",
              "overridden": false,
              "dependencies": {
                "safer-buffer": {
                  "version": "2.1.2",
                  "resolved": "https://registry.npmjs.org/safer-buffer/-/safer-buffer-2.1.2.tgz",
                  "overridden": false
                }
              }
            }
          }
        },
        "whatwg-mimetype": {
          "version": "4.0.0",
          "resolved": "https://registry.npmjs.org/whatwg-mimetype/-/whatwg-mimetype-4.0.0.tgz",
          "overridden": false
        },
        "whatwg-url": {
          "version": "15.1.0",
          "resolved": "https://registry.npmjs.org/whatwg-url/-/whatwg-url-15.1.0.tgz",
          "overridden": false,
          "dependencies": {
            "tr46": {
              "version": "6.0.0",
              "resolved": "https://registry.npmjs.org/tr46/-/tr46-6.0.0.tgz",
              "overridden": false,
              "dependencies": {
                "punycode": {
                  "version": "2.3.1",
                  "resolved": "https://registry.npmjs.org/punycode/-/punycode-2.3.1.tgz",
                  "overridden": false
                }
              }
            },
            "webidl-conversions": {
              "version": "8.0.1"
            }
          }
        },
        "ws": {
          "version": "8.23.2",
          "resolved": "https://registry.npmjs.org/ws/-/ws-8.23.2.tgz",
          "overridden": false,
          "dependencies": {
            "bufferutil": {},
            "utf-8-validate": {}
          }
        },
        "xml-name-validator": {
          "version": "5.0.0",
          "resolved": "https://registry.npmjs.org/xml-name-validator/-/xml-name-validator-5.0.0.tgz",
          "overridden": false
        }
      }
    },
    "lucide-react": {
      "version": "1.89.0",
      "resolved": "https://registry.npmjs.org/lucide-react/-/lucide-react-1.89.0.tgz",
      "overridden": false,
      "dependencies": {
        "@types/react": {
          "version": "19.3.3"
        },
        "react": {
          "version": "19.3.1"
        }
      }
    },
    "react-dom": {
      "version": "19.3.1",
      "resolved": "https://registry.npmjs.org/react-dom/-/react-dom-19.3.1.tgz",
      "overridden": false,
      "dependencies": {
        "react": {
          "version": "19.3.1"
        },
        "scheduler": {
          "version": "0.28.0",
          "resolved": "https://registry.npmjs.org/scheduler/-/scheduler-0.28.0.tgz",
          "overridden": false
        }
      }
    },
    "react-is": {
      "version": "19.3.1",
      "resolved": "https://registry.npmjs.org/react-is/-/react-is-19.3.1.tgz",
      "overridden": false
    },
    "react-router-dom": {
      "version": "7.18.7",
      "resolved": "https://registry.npmjs.org/react-router-dom/-/react-router-dom-7.18.7.tgz",
      "overridden": false,
      "dependencies": {
        "react-dom": {
          "version": "19.3.1"
        },
        "react-router": {
          "version": "7.18.7",
          "resolved": "https://registry.npmjs.org/react-router/-/react-router-7.18.7.tgz",
          "overridden": false,
          "dependencies": {
            "@types/react": {
              "version": "19.3.3"
            },
            "cookie": {
              "version": "1.1.1",
              "resolved": "https://registry.npmjs.org/cookie/-/cookie-1.1.1.tgz",
              "overridden": false
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            },
            "set-cookie-parser": {
              "version": "2.7.3",
              "resolved": "https://registry.npmjs.org/set-cookie-parser/-/set-cookie-parser-2.7.3.tgz",
              "overridden": false
            }
          }
        },
        "react": {
          "version": "19.3.1"
        }
      }
    },
    "react": {
      "version": "19.3.1",
      "resolved": "https://registry.npmjs.org/react/-/react-19.3.1.tgz",
      "overridden": false
    },
    "recharts": {
      "version": "3.11.3",
      "resolved": "https://registry.npmjs.org/recharts/-/recharts-3.11.3.tgz",
      "overridden": false,
      "dependencies": {
        "@reduxjs/toolkit": {
          "version": "2.16.0",
          "resolved": "https://registry.npmjs.org/@reduxjs/toolkit/-/toolkit-2.16.0.tgz",
          "overridden": false,
          "dependencies": {
            "@standard-schema/spec": {
              "version": "1.1.0",
              "resolved": "https://registry.npmjs.org/@standard-schema/spec/-/spec-1.1.0.tgz",
              "overridden": false
            },
            "@standard-schema/utils": {
              "version": "0.3.0",
              "resolved": "https://registry.npmjs.org/@standard-schema/utils/-/utils-0.3.0.tgz",
              "overridden": false
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "immer": {
              "version": "11.2.14"
            },
            "react-redux": {
              "version": "9.3.1"
            },
            "react": {
              "version": "19.3.1"
            },
            "redux-thunk": {
              "version": "3.1.0",
              "resolved": "https://registry.npmjs.org/redux-thunk/-/redux-thunk-3.1.0.tgz",
              "overridden": false,
              "dependencies": {
                "redux": {
                  "version": "5.0.1"
                }
              }
            },
            "redux": {
              "version": "5.0.1",
              "resolved": "https://registry.npmjs.org/redux/-/redux-5.0.1.tgz",
              "overridden": false
            },
            "reselect": {
              "version": "5.2.0"
            }
          }
        },
        "@types/react": {
          "version": "19.3.3"
        },
        "decimal.js-light": {
          "version": "2.5.1",
          "resolved": "https://registry.npmjs.org/decimal.js-light/-/decimal.js-light-2.5.1.tgz",
          "overridden": false
        },
        "es-toolkit": {
          "version": "1.53.2",
          "resolved": "https://registry.npmjs.org/es-toolkit/-/es-toolkit-1.53.2.tgz",
          "overridden": false
        },
        "eventemitter3": {
          "version": "5.0.4",
          "resolved": "https://registry.npmjs.org/eventemitter3/-/eventemitter3-5.0.4.tgz",
          "overridden": false
        },
        "immer": {
          "version": "11.2.14",
          "resolved": "https://registry.npmjs.org/immer/-/immer-11.2.14.tgz",
          "overridden": false
        },
        "react-dom": {
          "version": "19.3.1"
        },
        "react-is": {
          "version": "19.3.1"
        },
        "react-redux": {
          "version": "9.3.1",
          "resolved": "https://registry.npmjs.org/react-redux/-/react-redux-9.3.1.tgz",
          "overridden": false,
          "dependencies": {
            "@types/react": {
              "version": "19.3.3"
            },
            "@types/use-sync-external-store": {
              "version": "0.0.6",
              "resolved": "https://registry.npmjs.org/@types/use-sync-external-store/-/use-sync-external-store-0.0.6.tgz",
              "overridden": false
            },
            "react": {
              "version": "19.3.1"
            },
            "redux": {
              "version": "5.0.1"
            },
            "use-sync-external-store": {
              "version": "1.7.0"
            }
          }
        },
        "react": {
          "version": "19.3.1"
        },
        "reselect": {
          "version": "5.2.0",
          "resolved": "https://registry.npmjs.org/reselect/-/reselect-5.2.0.tgz",
          "overridden": false
        },
        "tiny-invariant": {
          "version": "1.3.3",
          "resolved": "https://registry.npmjs.org/tiny-invariant/-/tiny-invariant-1.3.3.tgz",
          "overridden": false
        },
        "use-sync-external-store": {
          "version": "1.7.0",
          "resolved": "https://registry.npmjs.org/use-sync-external-store/-/use-sync-external-store-1.7.0.tgz",
          "overridden": false,
          "dependencies": {
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "victory-vendor": {
          "version": "38.1.1",
          "resolved": "https://registry.npmjs.org/victory-vendor/-/victory-vendor-38.1.1.tgz",
          "overridden": false,
          "dependencies": {
            "@types/d3-array": {
              "version": "3.2.2",
              "resolved": "https://registry.npmjs.org/@types/d3-array/-/d3-array-3.2.2.tgz",
              "overridden": false
            },
            "@types/d3-ease": {
              "version": "3.0.2",
              "resolved": "https://registry.npmjs.org/@types/d3-ease/-/d3-ease-3.0.2.tgz",
              "overridden": false
            },
            "@types/d3-interpolate": {
              "version": "3.0.4",
              "resolved": "https://registry.npmjs.org/@types/d3-interpolate/-/d3-interpolate-3.0.4.tgz",
              "overridden": false,
              "dependencies": {
                "@types/d3-color": {
                  "version": "3.1.3",
                  "resolved": "https://registry.npmjs.org/@types/d3-color/-/d3-color-3.1.3.tgz",
                  "overridden": false
                }
              }
            },
            "@types/d3-scale": {
              "version": "4.0.9",
              "resolved": "https://registry.npmjs.org/@types/d3-scale/-/d3-scale-4.0.9.tgz",
              "overridden": false,
              "dependencies": {
                "@types/d3-time": {
                  "version": "3.0.4"
                }
              }
            },
            "@types/d3-shape": {
              "version": "3.2.0",
              "resolved": "https://registry.npmjs.org/@types/d3-shape/-/d3-shape-3.2.0.tgz",
              "overridden": false,
              "dependencies": {
                "@types/d3-path": {
                  "version": "3.1.1",
                  "resolved": "https://registry.npmjs.org/@types/d3-path/-/d3-path-3.1.1.tgz",
                  "overridden": false
                }
              }
            },
            "@types/d3-time": {
              "version": "3.0.4",
              "resolved": "https://registry.npmjs.org/@types/d3-time/-/d3-time-3.0.4.tgz",
              "overridden": false
            },
            "@types/d3-timer": {
              "version": "3.0.2",
              "resolved": "https://registry.npmjs.org/@types/d3-timer/-/d3-timer-3.0.2.tgz",
              "overridden": false
            },
            "d3-array": {
              "version": "3.2.5",
              "resolved": "https://registry.npmjs.org/d3-array/-/d3-array-3.2.5.tgz",
              "overridden": false,
              "dependencies": {
                "internmap": {
                  "version": "2.0.3",
                  "resolved": "https://registry.npmjs.org/internmap/-/internmap-2.0.3.tgz",
                  "overridden": false
                }
              }
            },
            "d3-ease": {
              "version": "3.0.2",
              "resolved": "https://registry.npmjs.org/d3-ease/-/d3-ease-3.0.2.tgz",
              "overridden": false
            },
            "d3-interpolate": {
              "version": "3.0.2",
              "resolved": "https://registry.npmjs.org/d3-interpolate/-/d3-interpolate-3.0.2.tgz",
              "overridden": false,
              "dependencies": {
                "d3-color": {
                  "version": "3.1.1",
                  "resolved": "https://registry.npmjs.org/d3-color/-/d3-color-3.1.1.tgz",
                  "overridden": false
                }
              }
            },
            "d3-scale": {
              "version": "4.0.3",
              "resolved": "https://registry.npmjs.org/d3-scale/-/d3-scale-4.0.3.tgz",
              "overridden": false,
              "dependencies": {
                "d3-array": {
                  "version": "3.2.5"
                },
                "d3-format": {
                  "version": "3.1.3",
                  "resolved": "https://registry.npmjs.org/d3-format/-/d3-format-3.1.3.tgz",
                  "overridden": false
                },
                "d3-interpolate": {
                  "version": "3.0.2"
                },
                "d3-time-format": {
                  "version": "4.1.1",
                  "resolved": "https://registry.npmjs.org/d3-time-format/-/d3-time-format-4.1.1.tgz",
                  "overridden": false,
                  "dependencies": {
                    "d3-time": {
                      "version": "3.1.1"
                    }
                  }
                },
                "d3-time": {
                  "version": "3.1.1"
                }
              }
            },
            "d3-shape": {
              "version": "3.2.1",
              "resolved": "https://registry.npmjs.org/d3-shape/-/d3-shape-3.2.1.tgz",
              "overridden": false,
              "dependencies": {
                "d3-path": {
                  "version": "3.1.1",
                  "resolved": "https://registry.npmjs.org/d3-path/-/d3-path-3.1.1.tgz",
                  "overridden": false
                }
              }
            },
            "d3-time": {
              "version": "3.1.1",
              "resolved": "https://registry.npmjs.org/d3-time/-/d3-time-3.1.1.tgz",
              "overridden": false,
              "dependencies": {
                "d3-array": {
                  "version": "3.2.5"
                }
              }
            },
            "d3-timer": {
              "version": "3.0.2",
              "resolved": "https://registry.npmjs.org/d3-timer/-/d3-timer-3.0.2.tgz",
              "overridden": false
            }
          }
        }
      }
    },
    "tailwind-merge": {
      "version": "3.7.3",
      "resolved": "https://registry.npmjs.org/tailwind-merge/-/tailwind-merge-3.7.3.tgz",
      "overridden": false
    },
    "tailwindcss": {
      "version": "4.3.5",
      "resolved": "https://registry.npmjs.org/tailwindcss/-/tailwindcss-4.3.5.tgz",
      "overridden": false
    },
    "typescript": {
      "version": "5.9.3",
      "resolved": "https://registry.npmjs.org/typescript/-/typescript-5.9.3.tgz",
      "overridden": false
    },
    "vite": {
      "version": "8.4.2",
      "resolved": "https://registry.npmjs.org/vite/-/vite-8.4.2.tgz",
      "overridden": false,
      "dependencies": {
        "@types/node": {
          "version": "22.18.13"
        },
        "@vitejs/devtools": {},
        "esbuild": {},
        "fsevents": {
          "version": "2.3.3",
          "resolved": "https://registry.npmjs.org/fsevents/-/fsevents-2.3.3.tgz",
          "overridden": false
        },
        "jiti": {
          "version": "2.7.0",
          "resolved": "https://registry.npmjs.org/jiti/-/jiti-2.7.0.tgz",
          "overridden": false
        },
        "less": {},
        "lightningcss": {
          "version": "1.33.0",
          "resolved": "https://registry.npmjs.org/lightningcss/-/lightningcss-1.33.0.tgz",
          "overridden": false,
          "dependencies": {
            "detect-libc": {
              "version": "2.1.2",
              "resolved": "https://registry.npmjs.org/detect-libc/-/detect-libc-2.1.2.tgz",
              "overridden": false
            },
            "lightningcss-android-arm64": {
              "version": "1.33.0",
              "resolved": "https://registry.npmjs.org/lightningcss-android-arm64/-/lightningcss-android-arm64-1.33.0.tgz",
              "overridden": false
            },
            "lightningcss-darwin-arm64": {
              "version": "1.33.0",
              "resolved": "https://registry.npmjs.org/lightningcss-darwin-arm64/-/lightningcss-darwin-arm64-1.33.0.tgz",
              "overridden": false
            },
            "lightningcss-darwin-x64": {
              "version": "1.33.0",
              "resolved": "https://registry.npmjs.org/lightningcss-darwin-x64/-/lightningcss-darwin-x64-1.33.0.tgz",
              "overridden": false
            },
            "lightningcss-freebsd-x64": {
              "version": "1.33.0",
              "resolved": "https://registry.npmjs.org/lightningcss-freebsd-x64/-/lightningcss-freebsd-x64-1.33.0.tgz",
              "overridden": false
            },
            "lightningcss-linux-arm-gnueabihf": {
              "version": "1.33.0",
              "resolved": "https://registry.npmjs.org/lightningcss-linux-arm-gnueabihf/-/lightningcss-linux-arm-gnueabihf-1.33.0.tgz",
              "overridden": false
            },
            "lightningcss-linux-arm64-gnu": {
              "version": "1.33.0",
              "resolved": "https://registry.npmjs.org/lightningcss-linux-arm64-gnu/-/lightningcss-linux-arm64-gnu-1.33.0.tgz",
              "overridden": false
            },
            "lightningcss-linux-arm64-musl": {
              "version": "1.33.0",
              "resolved": "https://registry.npmjs.org/lightningcss-linux-arm64-musl/-/lightningcss-linux-arm64-musl-1.33.0.tgz",
              "overridden": false
            },
            "lightningcss-linux-x64-gnu": {
              "version": "1.33.0",
              "resolved": "https://registry.npmjs.org/lightningcss-linux-x64-gnu/-/lightningcss-linux-x64-gnu-1.33.0.tgz",
              "overridden": false
            },
            "lightningcss-linux-x64-musl": {
              "version": "1.33.0",
              "resolved": "https://registry.npmjs.org/lightningcss-linux-x64-musl/-/lightningcss-linux-x64-musl-1.33.0.tgz",
              "overridden": false
            },
            "lightningcss-win32-arm64-msvc": {
              "version": "1.33.0",
              "resolved": "https://registry.npmjs.org/lightningcss-win32-arm64-msvc/-/lightningcss-win32-arm64-msvc-1.33.0.tgz",
              "overridden": false
            },
            "lightningcss-win32-x64-msvc": {
              "version": "1.33.0",
              "resolved": "https://registry.npmjs.org/lightningcss-win32-x64-msvc/-/lightningcss-win32-x64-msvc-1.33.0.tgz",
              "overridden": false
            }
          }
        },
        "napi-windows-process-start-time": {
          "version": "0.1.0",
          "resolved": "https://registry.npmjs.org/napi-windows-process-start-time/-/napi-windows-process-start-time-0.1.0.tgz",
          "overridden": false
        },
        "picomatch": {
          "version": "4.0.7",
          "resolved": "https://registry.npmjs.org/picomatch/-/picomatch-4.0.7.tgz",
          "overridden": false
        },
        "postcss": {
          "version": "8.5.34",
          "resolved": "https://registry.npmjs.org/postcss/-/postcss-8.5.34.tgz",
          "overridden": false,
          "dependencies": {
            "nanoid": {
              "version": "3.3.20",
              "resolved": "https://registry.npmjs.org/nanoid/-/nanoid-3.3.20.tgz",
              "overridden": false
            },
            "picocolors": {
              "version": "1.1.1"
            },
            "source-map-js": {
              "version": "1.3.0"
            }
          }
        },
        "rolldown": {
          "version": "1.4.0",
          "resolved": "https://registry.npmjs.org/rolldown/-/rolldown-1.4.0.tgz",
          "overridden": false,
          "dependencies": {
            "@oxc-project/types": {
              "version": "0.161.0",
              "resolved": "https://registry.npmjs.org/@oxc-project/types/-/types-0.161.0.tgz",
              "overridden": false
            },
            "@rolldown/binding-android-arm-eabi": {
              "version": "1.4.0",
              "resolved": "https://registry.npmjs.org/@rolldown/binding-android-arm-eabi/-/binding-android-arm-eabi-1.4.0.tgz",
              "overridden": false
            },
            "@rolldown/binding-android-arm64": {
              "version": "1.4.0",
              "resolved": "https://registry.npmjs.org/@rolldown/binding-android-arm64/-/binding-android-arm64-1.4.0.tgz",
              "overridden": false
            },
            "@rolldown/binding-darwin-arm64": {
              "version": "1.4.0",
              "resolved": "https://registry.npmjs.org/@rolldown/binding-darwin-arm64/-/binding-darwin-arm64-1.4.0.tgz",
              "overridden": false
            },
            "@rolldown/binding-darwin-x64": {
              "version": "1.4.0",
              "resolved": "https://registry.npmjs.org/@rolldown/binding-darwin-x64/-/binding-darwin-x64-1.4.0.tgz",
              "overridden": false
            },
            "@rolldown/binding-freebsd-x64": {
              "version": "1.4.0",
              "resolved": "https://registry.npmjs.org/@rolldown/binding-freebsd-x64/-/binding-freebsd-x64-1.4.0.tgz",
              "overridden": false
            },
            "@rolldown/binding-linux-arm-gnueabihf": {
              "version": "1.4.0",
              "resolved": "https://registry.npmjs.org/@rolldown/binding-linux-arm-gnueabihf/-/binding-linux-arm-gnueabihf-1.4.0.tgz",
              "overridden": false
            },
            "@rolldown/binding-linux-arm64-gnu": {
              "version": "1.4.0",
              "resolved": "https://registry.npmjs.org/@rolldown/binding-linux-arm64-gnu/-/binding-linux-arm64-gnu-1.4.0.tgz",
              "overridden": false
            },
            "@rolldown/binding-linux-arm64-musl": {
              "version": "1.4.0",
              "resolved": "https://registry.npmjs.org/@rolldown/binding-linux-arm64-musl/-/binding-linux-arm64-musl-1.4.0.tgz",
              "overridden": false
            },
            "@rolldown/binding-linux-ppc64-gnu": {
              "version": "1.4.0",
              "resolved": "https://registry.npmjs.org/@rolldown/binding-linux-ppc64-gnu/-/binding-linux-ppc64-gnu-1.4.0.tgz",
              "overridden": false
            },
            "@rolldown/binding-linux-s390x-gnu": {
              "version": "1.4.0",
              "resolved": "https://registry.npmjs.org/@rolldown/binding-linux-s390x-gnu/-/binding-linux-s390x-gnu-1.4.0.tgz",
              "overridden": false
            },
            "@rolldown/binding-linux-x64-gnu": {
              "version": "1.4.0",
              "resolved": "https://registry.npmjs.org/@rolldown/binding-linux-x64-gnu/-/binding-linux-x64-gnu-1.4.0.tgz",
              "overridden": false
            },
            "@rolldown/binding-linux-x64-musl": {
              "version": "1.4.0",
              "resolved": "https://registry.npmjs.org/@rolldown/binding-linux-x64-musl/-/binding-linux-x64-musl-1.4.0.tgz",
              "overridden": false
            },
            "@rolldown/binding-openharmony-arm64": {
              "version": "1.4.0",
              "resolved": "https://registry.npmjs.org/@rolldown/binding-openharmony-arm64/-/binding-openharmony-arm64-1.4.0.tgz",
              "overridden": false
            },
            "@rolldown/binding-wasm32-wasi": {
              "version": "1.4.0",
              "resolved": "https://registry.npmjs.org/@rolldown/binding-wasm32-wasi/-/binding-wasm32-wasi-1.4.0.tgz",
              "overridden": false,
              "dependencies": {
                "@oxc-project/types": {
                  "version": "0.161.0"
                }
              }
            },
            "@rolldown/binding-win32-arm64-msvc": {
              "version": "1.4.0",
              "resolved": "https://registry.npmjs.org/@rolldown/binding-win32-arm64-msvc/-/binding-win32-arm64-msvc-1.4.0.tgz",
              "overridden": false
            },
            "@rolldown/binding-win32-x64-msvc": {
              "version": "1.4.0",
              "resolved": "https://registry.npmjs.org/@rolldown/binding-win32-x64-msvc/-/binding-win32-x64-msvc-1.4.0.tgz",
              "overridden": false
            },
            "@rolldown/pluginutils": {
              "version": "1.1.2"
            }
          }
        },
        "sass-embedded": {},
        "sass": {},
        "stylus": {},
        "sugarss": {},
        "terser": {},
        "tinyglobby": {
          "version": "0.2.17",
          "resolved": "https://registry.npmjs.org/tinyglobby/-/tinyglobby-0.2.17.tgz",
          "overridden": false,
          "dependencies": {
            "fdir": {
              "version": "6.5.0",
              "resolved": "https://registry.npmjs.org/fdir/-/fdir-6.5.0.tgz",
              "overridden": false,
              "dependencies": {
                "picomatch": {
                  "version": "4.0.7"
                }
              }
            },
            "picomatch": {
              "version": "4.0.7"
            }
          }
        },
        "tsx": {},
        "yaml": {}
      }
    },
    "vitest": {
      "version": "5.1.2",
      "resolved": "https://registry.npmjs.org/vitest/-/vitest-5.1.2.tgz",
      "overridden": false,
      "dependencies": {
        "@edge-runtime/vm": {},
        "@opentelemetry/api": {},
        "@types/chai": {
          "version": "5.2.3",
          "resolved": "https://registry.npmjs.org/@types/chai/-/chai-5.2.3.tgz",
          "overridden": false,
          "dependencies": {
            "@types/deep-eql": {
              "version": "4.0.2",
              "resolved": "https://registry.npmjs.org/@types/deep-eql/-/deep-eql-4.0.2.tgz",
              "overridden": false
            },
            "assertion-error": {
              "version": "2.0.1",
              "resolved": "https://registry.npmjs.org/assertion-error/-/assertion-error-2.0.1.tgz",
              "overridden": false
            }
          }
        },
        "@types/node": {
          "version": "22.18.13"
        },
        "@vitest/browser-playwright": {},
        "@vitest/browser-preview": {},
        "@vitest/browser-webdriverio": {},
        "@vitest/coverage-istanbul": {},
        "@vitest/coverage-v8": {},
        "@vitest/mocker": {
          "version": "5.1.2",
          "resolved": "https://registry.npmjs.org/@vitest/mocker/-/mocker-5.1.2.tgz",
          "overridden": false,
          "dependencies": {
            "@jridgewell/trace-mapping": {
              "version": "0.3.31",
              "resolved": "https://registry.npmjs.org/@jridgewell/trace-mapping/-/trace-mapping-0.3.31.tgz",
              "overridden": false,
              "dependencies": {
                "@jridgewell/resolve-uri": {
                  "version": "3.1.3",
                  "resolved": "https://registry.npmjs.org/@jridgewell/resolve-uri/-/resolve-uri-3.1.3.tgz",
                  "overridden": false
                },
                "@jridgewell/sourcemap-codec": {
                  "version": "1.6.0"
                }
              }
            },
            "@vitest/spy": {
              "version": "5.1.2",
              "resolved": "https://registry.npmjs.org/@vitest/spy/-/spy-5.1.2.tgz",
              "overridden": false
            },
            "estree-walker": {
              "version": "3.0.3",
              "resolved": "https://registry.npmjs.org/estree-walker/-/estree-walker-3.0.3.tgz",
              "overridden": false,
              "dependencies": {
                "@types/estree": {
                  "version": "1.0.11",
                  "resolved": "https://registry.npmjs.org/@types/estree/-/estree-1.0.11.tgz",
                  "overridden": false
                }
              }
            },
            "magic-string": {
              "version": "1.4.5"
            },
            "msw": {},
            "vite": {
              "version": "8.4.2"
            }
          }
        },
        "@vitest/ui": {},
        "chai": {
          "version": "6.3.0",
          "resolved": "https://registry.npmjs.org/chai/-/chai-6.3.0.tgz",
          "overridden": false
        },
        "es-module-lexer": {
          "version": "2.3.2",
          "resolved": "https://registry.npmjs.org/es-module-lexer/-/es-module-lexer-2.3.2.tgz",
          "overridden": false
        },
        "expect-type": {
          "version": "1.4.0",
          "resolved": "https://registry.npmjs.org/expect-type/-/expect-type-1.4.0.tgz",
          "overridden": false
        },
        "happy-dom": {},
        "jsdom": {
          "version": "27.2.0"
        },
        "magic-string": {
          "version": "1.4.5",
          "resolved": "https://registry.npmjs.org/magic-string/-/magic-string-1.4.5.tgz",
          "overridden": false,
          "dependencies": {
            "@jridgewell/sourcemap-codec": {
              "version": "1.6.0",
              "resolved": "https://registry.npmjs.org/@jridgewell/sourcemap-codec/-/sourcemap-codec-1.6.0.tgz",
              "overridden": false
            }
          }
        },
        "obug": {
          "version": "3.0.0",
          "resolved": "https://registry.npmjs.org/obug/-/obug-3.0.0.tgz",
          "overridden": false
        },
        "picomatch": {
          "version": "4.0.7"
        },
        "std-env": {
          "version": "4.3.0",
          "resolved": "https://registry.npmjs.org/std-env/-/std-env-4.3.0.tgz",
          "overridden": false
        },
        "tinybench": {
          "version": "6.2.5",
          "resolved": "https://registry.npmjs.org/tinybench/-/tinybench-6.2.5.tgz",
          "overridden": false
        },
        "tinyexec": {
          "version": "1.5.1",
          "resolved": "https://registry.npmjs.org/tinyexec/-/tinyexec-1.5.1.tgz",
          "overridden": false
        },
        "tinyglobby": {
          "version": "0.2.17"
        },
        "vite": {
          "version": "8.4.2"
        },
        "why-is-node-running": {
          "version": "3.2.1",
          "resolved": "https://registry.npmjs.org/why-is-node-running/-/why-is-node-running-3.2.1.tgz",
          "overridden": false
        }
      }
    }
  }
}
```

**CP-1B.1 (resolução e B01/B02): PASSED.** npm ls --package-lock-only --all retornou 0, sem problemas de árvore reportados. Os 28 pins exatos, engines, origens/integrities aplicáveis e diferenciação de opcionais/plataformas/bundled foram inspecionados; sem node_modules. Prosseguir apenas à auditoria CP-1B.2, mantendo instalação bloqueada até seu resultado.

### CP-1B.2 / B03 — Auditoria explícita antes da instalação

Comando a executar:

```bash
npm --prefix frontend audit --package-lock-only --json --registry=https://registry.npmjs.org --fetch-retries=0 --fetch-timeout=15000 --logs-max=0 --cache=/tmp/neuropilot-cp1b-npm-cache --userconfig=/dev/null --globalconfig=/tmp/neuropilot-cp1b-no-global-npmrc
```

Consulta ao serviço de auditoria do registro público sobre o lockfile aprovado; nenhuma gravação ou dado privado enviado. O acesso de rede será solicitado no mesmo contexto de restrição EAI_AGAIN já observado. Não executar audit fix. Auditoria indisponível ou vulnerabilidade alta/crítica bloqueia a instalação e exige decisão humana.

**Auditoria observada:** serviço disponível, retorno **0**, duração `0.432 s`; resposta integral:

```json
{
  "auditReportVersion": 2,
  "vulnerabilities": {},
  "metadata": {
    "vulnerabilities": {
      "info": 0,
      "low": 0,
      "moderate": 0,
      "high": 0,
      "critical": 0,
      "total": 0
    },
    "dependencies": {
      "prod": 89,
      "dev": 168,
      "optional": 47,
      "peer": 0,
      "peerOptional": 0,
      "total": 256
    }
  }
}
```

**CP-1B.2: PASSED.** Nenhum pacote afetado reportado, direto ou transitivo; não há alerta alto/crítico bloqueador nessa consulta. Os contadores de categorias são os fornecidos pelo npm, não contagem de pacotes instalados. Resultado limitado à base de advisories e ao momento da consulta; ausência de alertas não garante segurança ou autenticidade. Nenhum audit fix executado.

### CP-1B.3 / B04 — Instalação controlada pelo lockfile

Gates anteriores satisfeitos; instalar somente sob frontend/ pelo lockfile de SHA-256 `b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a`, preservando os 28 pins aprovados.

```bash
PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm --prefix frontend ci --ignore-scripts --strict-peer-deps --engine-strict --no-audit --no-fund --registry=https://registry.npmjs.org --fetch-retries=0 --fetch-timeout=15000 --logs-max=0 --cache=/tmp/neuropilot-cp1b-npm-cache --userconfig=/dev/null --globalconfig=/tmp/neuropilot-cp1b-no-global-npmrc
```

Nenhum script será habilitado automaticamente. Caso componente nativo exija comando adicional, registrar pacote/versão/comando e interromper antes de executá-lo; não executar rebuild, npx ou downloads de navegador.

**Instalação observada:** retorno **0**, saída `added 216 packages in 10s`; duração informada pelo npm aproximadamente 10 s. Aviso emitido:

```text
npm warn deprecated whatwg-encoding@3.1.1: Use @exodus/bytes instead for a more spec-conformant and faster implementation
```

Nenhum audit adicional automático, script de lifecycle, rebuild ou download de navegador executado. A depreciação é a transitiva já registrada; a auditoria explícita anterior não reportou vulnerabilidade. **CP-1B.3: PASSED** para a instalação controlada; funcionamento integral ainda não avaliado.

### CP-1B.4 — Correspondência do ambiente instalado

**Pins diretos aprovados versus instalados:** 28/28 idênticos (12 produção + 16 desenvolvimento), sem acréscimos/substituições diretas. Lockfile após npm ci mantém SHA-256 `b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a`.

| Pacote direto | Aprovado | Instalado | Categoria |
| --- | --- | --- | --- |
| `react` | `19.3.1` | `19.3.1` | produção |
| `react-dom` | `19.3.1` | `19.3.1` | produção |
| `react-router-dom` | `7.18.7` | `7.18.7` | produção |
| `recharts` | `3.11.3` | `3.11.3` | produção |
| `react-is` | `19.3.1` | `19.3.1` | produção |
| `@radix-ui/react-dialog` | `1.3.4` | `1.3.4` | produção |
| `@radix-ui/react-select` | `2.4.4` | `2.4.4` | produção |
| `@radix-ui/react-tooltip` | `1.4.4` | `1.4.4` | produção |
| `lucide-react` | `1.89.0` | `1.89.0` | produção |
| `clsx` | `2.1.1` | `2.1.1` | produção |
| `tailwind-merge` | `3.7.3` | `3.7.3` | produção |
| `class-variance-authority` | `0.7.1` | `0.7.1` | produção |
| `typescript` | `5.9.3` | `5.9.3` | desenvolvimento |
| `vite` | `8.4.2` | `8.4.2` | desenvolvimento |
| `@vitejs/plugin-react` | `6.3.1` | `6.3.1` | desenvolvimento |
| `tailwindcss` | `4.3.5` | `4.3.5` | desenvolvimento |
| `@tailwindcss/vite` | `4.3.5` | `4.3.5` | desenvolvimento |
| `@types/react` | `19.3.3` | `19.3.3` | desenvolvimento |
| `@types/react-dom` | `19.3.0` | `19.3.0` | desenvolvimento |
| `@types/node` | `22.18.13` | `22.18.13` | desenvolvimento |
| `vitest` | `5.1.2` | `5.1.2` | desenvolvimento |
| `jsdom` | `27.2.0` | `27.2.0` | desenvolvimento |
| `@testing-library/react` | `16.3.3` | `16.3.3` | desenvolvimento |
| `@testing-library/dom` | `10.4.2` | `10.4.2` | desenvolvimento |
| `@testing-library/jest-dom` | `8.0.0` | `8.0.0` | desenvolvimento |
| `@testing-library/user-event` | `14.6.15` | `14.6.15` | desenvolvimento |
| `axe-core` | `4.14.1` | `4.14.1` | desenvolvimento |
| `@playwright/test` | `1.66.0` | `1.66.0` | desenvolvimento |

**Contagens distintas:** lockfile contém 257 entradas incluindo raiz, 256 de pacotes (28 diretas + 228 transitivas). npm ci informou **216 pacotes adicionados**. A inspeção dos caminhos do lockfile encontrou **222 manifestos instalados correspondentes** e **34 entradas ausentes**; **6** dessas entradas instaladas são bundled. As seis bundled vêm dentro do tarball pai, em vez de downloads/adições separados. A contagem de entradas físicas, a contagem npm added e as alternativas de plataforma não devem ser igualadas. Divergências de versão entre lock e manifestos presentes: **0**.

**Entradas do lockfile não instaladas (alternativas opcionais):**

```json
[
  "node_modules/@rolldown/binding-android-arm-eabi",
  "node_modules/@rolldown/binding-android-arm64",
  "node_modules/@rolldown/binding-darwin-arm64",
  "node_modules/@rolldown/binding-darwin-x64",
  "node_modules/@rolldown/binding-freebsd-x64",
  "node_modules/@rolldown/binding-linux-arm-gnueabihf",
  "node_modules/@rolldown/binding-linux-arm64-gnu",
  "node_modules/@rolldown/binding-linux-arm64-musl",
  "node_modules/@rolldown/binding-linux-ppc64-gnu",
  "node_modules/@rolldown/binding-linux-s390x-gnu",
  "node_modules/@rolldown/binding-openharmony-arm64",
  "node_modules/@rolldown/binding-wasm32-wasi",
  "node_modules/@rolldown/binding-win32-arm64-msvc",
  "node_modules/@rolldown/binding-win32-x64-msvc",
  "node_modules/@tailwindcss/oxide-android-arm64",
  "node_modules/@tailwindcss/oxide-darwin-arm64",
  "node_modules/@tailwindcss/oxide-darwin-x64",
  "node_modules/@tailwindcss/oxide-freebsd-x64",
  "node_modules/@tailwindcss/oxide-linux-arm-gnueabihf",
  "node_modules/@tailwindcss/oxide-linux-arm64-gnu",
  "node_modules/@tailwindcss/oxide-linux-arm64-musl",
  "node_modules/@tailwindcss/oxide-win32-arm64-msvc",
  "node_modules/@tailwindcss/oxide-win32-x64-msvc",
  "node_modules/fsevents",
  "node_modules/lightningcss-android-arm64",
  "node_modules/lightningcss-darwin-arm64",
  "node_modules/lightningcss-darwin-x64",
  "node_modules/lightningcss-freebsd-x64",
  "node_modules/lightningcss-linux-arm-gnueabihf",
  "node_modules/lightningcss-linux-arm64-gnu",
  "node_modules/lightningcss-linux-arm64-musl",
  "node_modules/lightningcss-win32-arm64-msvc",
  "node_modules/lightningcss-win32-x64-msvc",
  "node_modules/napi-windows-process-start-time"
]
```

**Scripts de lifecycle identificados em manifestos instalados (somente leitura, nenhum executado):**

```json
[
  {
    "path": "node_modules/@adobe/css-tools",
    "version": "4.5.0",
    "scripts": {
      "prepack": "rollup -c"
    }
  },
  {
    "path": "node_modules/@jridgewell/gen-mapping",
    "version": "0.3.13",
    "scripts": {
      "prepublishOnly": "npm run-s -n build test"
    }
  },
  {
    "path": "node_modules/@jridgewell/remapping",
    "version": "2.3.5",
    "scripts": {
      "prepublishOnly": "npm run-s -n build test"
    }
  },
  {
    "path": "node_modules/@jridgewell/resolve-uri",
    "version": "3.1.3",
    "scripts": {
      "prepublishOnly": "npm run preversion"
    }
  },
  {
    "path": "node_modules/@jridgewell/sourcemap-codec",
    "version": "1.6.0",
    "scripts": {
      "prepublishOnly": "npm run-s -n build test"
    }
  },
  {
    "path": "node_modules/@jridgewell/trace-mapping",
    "version": "0.3.31",
    "scripts": {
      "prepublishOnly": "npm run-s -n build test"
    }
  },
  {
    "path": "node_modules/@reduxjs/toolkit",
    "version": "2.16.0",
    "scripts": {
      "prepack": "pnpm build"
    }
  },
  {
    "path": "node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/@tybys/wasm-util",
    "version": "0.10.3",
    "scripts": {
      "prepare": "npm run build"
    }
  },
  {
    "path": "node_modules/@vitejs/plugin-react",
    "version": "6.3.1",
    "scripts": {
      "prepublishOnly": "npm run build"
    }
  },
  {
    "path": "node_modules/aria-query",
    "version": "5.3.0",
    "scripts": {
      "prepublishOnly": "npm run build"
    }
  },
  {
    "path": "node_modules/cookie",
    "version": "1.1.1",
    "scripts": {
      "prepare": "ts-scripts install",
      "prepublishOnly": "npm run build"
    }
  },
  {
    "path": "node_modules/css-tree",
    "version": "3.2.1",
    "scripts": {
      "prepublishOnly": "npm run lint-and-test && npm run build-and-test"
    }
  },
  {
    "path": "node_modules/cssstyle",
    "version": "5.3.7",
    "scripts": {
      "prepare": "run-p prepare:*"
    }
  },
  {
    "path": "node_modules/csstype",
    "version": "3.2.4",
    "scripts": {
      "prepublish": "npm install --no-save --prefix __tests__ && npm install --no-save --prefix __tests__/__fixtures__"
    }
  },
  {
    "path": "node_modules/d3-array",
    "version": "3.2.5",
    "scripts": {
      "prepublishOnly": "rm -rf dist && rollup -c"
    }
  },
  {
    "path": "node_modules/d3-color",
    "version": "3.1.1",
    "scripts": {
      "prepublishOnly": "rm -rf dist && rollup -c"
    }
  },
  {
    "path": "node_modules/d3-ease",
    "version": "3.0.2",
    "scripts": {
      "prepublishOnly": "rm -rf dist && rollup -c"
    }
  },
  {
    "path": "node_modules/d3-format",
    "version": "3.1.3",
    "scripts": {
      "prepublishOnly": "rm -rf dist && rollup -c"
    }
  },
  {
    "path": "node_modules/d3-interpolate",
    "version": "3.0.2",
    "scripts": {
      "prepublishOnly": "rm -rf dist && rollup -c"
    }
  },
  {
    "path": "node_modules/d3-path",
    "version": "3.1.1",
    "scripts": {
      "prepublishOnly": "rm -rf dist && rollup -c"
    }
  },
  {
    "path": "node_modules/d3-scale",
    "version": "4.0.3",
    "scripts": {
      "prepublishOnly": "rm -rf dist && rollup -c"
    }
  },
  {
    "path": "node_modules/d3-shape",
    "version": "3.2.1",
    "scripts": {
      "prepublishOnly": "rm -rf dist && rollup -c"
    }
  },
  {
    "path": "node_modules/d3-time",
    "version": "3.1.1",
    "scripts": {
      "prepublishOnly": "rm -rf dist && rollup -c"
    }
  },
  {
    "path": "node_modules/d3-time-format",
    "version": "4.1.1",
    "scripts": {
      "prepublishOnly": "rm -rf dist && rollup -c"
    }
  },
  {
    "path": "node_modules/d3-timer",
    "version": "3.0.2",
    "scripts": {
      "prepublishOnly": "rm -rf dist && rollup -c"
    }
  },
  {
    "path": "node_modules/enhanced-resolve",
    "version": "5.27.2",
    "scripts": {
      "prepare": "husky"
    }
  },
  {
    "path": "node_modules/entities",
    "version": "9.0.0",
    "scripts": {
      "prepublishOnly": "npm run build"
    }
  },
  {
    "path": "node_modules/es-toolkit",
    "version": "1.53.2",
    "scripts": {
      "prepack": "yarn build"
    }
  },
  {
    "path": "node_modules/estree-walker",
    "version": "3.0.3",
    "scripts": {
      "prepublishOnly": "tsc && npm test"
    }
  },
  {
    "path": "node_modules/eventemitter3",
    "version": "5.0.4",
    "scripts": {
      "prepublishOnly": "npm run rollup"
    }
  },
  {
    "path": "node_modules/fdir",
    "version": "6.5.0",
    "scripts": {
      "prepublishOnly": "npm run test && npm run build"
    }
  },
  {
    "path": "node_modules/get-nonce",
    "version": "1.0.1",
    "scripts": {
      "prepublish": "yarn build && yarn changelog"
    }
  },
  {
    "path": "node_modules/internmap",
    "version": "2.0.3",
    "scripts": {
      "prepublishOnly": "rm -rf dist && yarn test && rollup -c"
    }
  },
  {
    "path": "node_modules/jiti",
    "version": "2.7.0",
    "scripts": {
      "prepack": "pnpm build"
    }
  },
  {
    "path": "node_modules/jsdom",
    "version": "27.2.0",
    "scripts": {
      "prepare": "npm-run-all prepare:*"
    }
  },
  {
    "path": "node_modules/lightningcss",
    "version": "1.33.0",
    "scripts": {
      "prepare": "patch-package",
      "prepublishOnly": "node scripts/build-flow.js"
    }
  },
  {
    "path": "node_modules/lru-cache",
    "version": "11.6.0",
    "scripts": {
      "prepare": "tshy && bash scripts/build.sh"
    }
  },
  {
    "path": "node_modules/react-redux",
    "version": "9.3.1",
    "scripts": {
      "prepack": "pnpm build"
    }
  },
  {
    "path": "node_modules/react-remove-scroll",
    "version": "2.7.2",
    "scripts": {
      "prepublish": "yarn build && yarn changelog"
    }
  },
  {
    "path": "node_modules/react-remove-scroll-bar",
    "version": "2.3.9",
    "scripts": {
      "prepublish": "yarn build && yarn changelog"
    }
  },
  {
    "path": "node_modules/recharts",
    "version": "3.11.3",
    "scripts": {
      "prepare": "husky || true"
    }
  },
  {
    "path": "node_modules/redux",
    "version": "5.0.1",
    "scripts": {
      "prepublishOnly": "yarn clean && yarn check-types && yarn format:check && yarn lint && yarn test",
      "prepack": "yarn build"
    }
  },
  {
    "path": "node_modules/redux-thunk",
    "version": "3.1.0",
    "scripts": {
      "prepublishOnly": "yarn clean && yarn lint && yarn test && yarn build",
      "prepack": "yarn build"
    }
  },
  {
    "path": "node_modules/reselect",
    "version": "5.2.0",
    "scripts": {
      "prepack": "yarn build"
    }
  },
  {
    "path": "node_modules/tiny-invariant",
    "version": "1.3.3",
    "scripts": {
      "prepublishOnly": "yarn build"
    }
  },
  {
    "path": "node_modules/tinyexec",
    "version": "1.5.1",
    "scripts": {
      "prepare": "npm run build"
    }
  },
  {
    "path": "node_modules/tldts",
    "version": "7.6.6",
    "scripts": {
      "prepack": "yarn run bundle"
    }
  },
  {
    "path": "node_modules/tldts-core",
    "version": "7.6.6",
    "scripts": {
      "prepack": "yarn run bundle"
    }
  },
  {
    "path": "node_modules/tough-cookie",
    "version": "6.1.0",
    "scripts": {
      "prepack": "npm run build"
    }
  },
  {
    "path": "node_modules/tr46",
    "version": "6.0.0",
    "scripts": {
      "prepublish": "node scripts/generateMappingTable.js && node scripts/generateRegexes.js"
    }
  },
  {
    "path": "node_modules/use-callback-ref",
    "version": "1.3.3",
    "scripts": {
      "prepublish": "yarn build && yarn changelog"
    }
  },
  {
    "path": "node_modules/use-sidecar",
    "version": "1.1.3",
    "scripts": {
      "prepublish": "yarn build && yarn changelog"
    }
  },
  {
    "path": "node_modules/whatwg-encoding",
    "version": "3.1.1",
    "scripts": {
      "prepare": "node scripts/update.js"
    }
  },
  {
    "path": "node_modules/whatwg-url",
    "version": "15.1.0",
    "scripts": {
      "prepare": "node scripts/transform.js"
    }
  },
  {
    "path": "node_modules/xmlchars",
    "version": "2.2.0",
    "scripts": {
      "prepublishOnly": "node -e 'require(\"assert\")(!require(\"./package.json\").private)'",
      "prepack": "node -e 'require(\"assert\")(!require(\"./package.json\").private)'"
    }
  }
]
```

O marcador hasInstallScript do lockfile identificava fsevents@2.3.3, opcional Darwin; seu manifesto não está instalado em Linux. Scripts prepare/prepack/publicação encontrados acima não foram habilitados. Carregamentos básicos a seguir não equivalem à execução desses lifecycle scripts. Nenhuma necessidade de script adicional será suprida sem aprovação humana.

**Comando:** `npm --prefix frontend ls --depth=0 --json --userconfig=/dev/null --globalconfig=/tmp/neuropilot-cp1b-no-global-npmrc --logs-max=0`; retorno **0**, `0.320 s`.

```json
{
  "version": "0.5.0",
  "name": "neuropilot-dashboard",
  "dependencies": {
    "@playwright/test": {
      "version": "1.66.0",
      "resolved": "https://registry.npmjs.org/@playwright/test/-/test-1.66.0.tgz",
      "overridden": false
    },
    "@radix-ui/react-dialog": {
      "version": "1.3.4",
      "resolved": "https://registry.npmjs.org/@radix-ui/react-dialog/-/react-dialog-1.3.4.tgz",
      "overridden": false
    },
    "@radix-ui/react-select": {
      "version": "2.4.4",
      "resolved": "https://registry.npmjs.org/@radix-ui/react-select/-/react-select-2.4.4.tgz",
      "overridden": false
    },
    "@radix-ui/react-tooltip": {
      "version": "1.4.4",
      "resolved": "https://registry.npmjs.org/@radix-ui/react-tooltip/-/react-tooltip-1.4.4.tgz",
      "overridden": false
    },
    "@tailwindcss/vite": {
      "version": "4.3.5",
      "resolved": "https://registry.npmjs.org/@tailwindcss/vite/-/vite-4.3.5.tgz",
      "overridden": false
    },
    "@testing-library/dom": {
      "version": "10.4.2",
      "resolved": "https://registry.npmjs.org/@testing-library/dom/-/dom-10.4.2.tgz",
      "overridden": false
    },
    "@testing-library/jest-dom": {
      "version": "8.0.0",
      "resolved": "https://registry.npmjs.org/@testing-library/jest-dom/-/jest-dom-8.0.0.tgz",
      "overridden": false
    },
    "@testing-library/react": {
      "version": "16.3.3",
      "resolved": "https://registry.npmjs.org/@testing-library/react/-/react-16.3.3.tgz",
      "overridden": false
    },
    "@testing-library/user-event": {
      "version": "14.6.15",
      "resolved": "https://registry.npmjs.org/@testing-library/user-event/-/user-event-14.6.15.tgz",
      "overridden": false
    },
    "@types/node": {
      "version": "22.18.13",
      "resolved": "https://registry.npmjs.org/@types/node/-/node-22.18.13.tgz",
      "overridden": false
    },
    "@types/react-dom": {
      "version": "19.3.0",
      "resolved": "https://registry.npmjs.org/@types/react-dom/-/react-dom-19.3.0.tgz",
      "overridden": false
    },
    "@types/react": {
      "version": "19.3.3",
      "resolved": "https://registry.npmjs.org/@types/react/-/react-19.3.3.tgz",
      "overridden": false
    },
    "@vitejs/plugin-react": {
      "version": "6.3.1",
      "resolved": "https://registry.npmjs.org/@vitejs/plugin-react/-/plugin-react-6.3.1.tgz",
      "overridden": false
    },
    "axe-core": {
      "version": "4.14.1",
      "resolved": "https://registry.npmjs.org/axe-core/-/axe-core-4.14.1.tgz",
      "overridden": false
    },
    "class-variance-authority": {
      "version": "0.7.1",
      "resolved": "https://registry.npmjs.org/class-variance-authority/-/class-variance-authority-0.7.1.tgz",
      "overridden": false
    },
    "clsx": {
      "version": "2.1.1",
      "resolved": "https://registry.npmjs.org/clsx/-/clsx-2.1.1.tgz",
      "overridden": false
    },
    "jsdom": {
      "version": "27.2.0",
      "resolved": "https://registry.npmjs.org/jsdom/-/jsdom-27.2.0.tgz",
      "overridden": false
    },
    "lucide-react": {
      "version": "1.89.0",
      "resolved": "https://registry.npmjs.org/lucide-react/-/lucide-react-1.89.0.tgz",
      "overridden": false
    },
    "react-dom": {
      "version": "19.3.1",
      "resolved": "https://registry.npmjs.org/react-dom/-/react-dom-19.3.1.tgz",
      "overridden": false
    },
    "react-is": {
      "version": "19.3.1",
      "resolved": "https://registry.npmjs.org/react-is/-/react-is-19.3.1.tgz",
      "overridden": false
    },
    "react-router-dom": {
      "version": "7.18.7",
      "resolved": "https://registry.npmjs.org/react-router-dom/-/react-router-dom-7.18.7.tgz",
      "overridden": false
    },
    "react": {
      "version": "19.3.1",
      "resolved": "https://registry.npmjs.org/react/-/react-19.3.1.tgz",
      "overridden": false
    },
    "recharts": {
      "version": "3.11.3",
      "resolved": "https://registry.npmjs.org/recharts/-/recharts-3.11.3.tgz",
      "overridden": false
    },
    "tailwind-merge": {
      "version": "3.7.3",
      "resolved": "https://registry.npmjs.org/tailwind-merge/-/tailwind-merge-3.7.3.tgz",
      "overridden": false
    },
    "tailwindcss": {
      "version": "4.3.5",
      "resolved": "https://registry.npmjs.org/tailwindcss/-/tailwindcss-4.3.5.tgz",
      "overridden": false
    },
    "typescript": {
      "version": "5.9.3",
      "resolved": "https://registry.npmjs.org/typescript/-/typescript-5.9.3.tgz",
      "overridden": false
    },
    "vite": {
      "version": "8.4.2",
      "resolved": "https://registry.npmjs.org/vite/-/vite-8.4.2.tgz",
      "overridden": false
    },
    "vitest": {
      "version": "5.1.2",
      "resolved": "https://registry.npmjs.org/vitest/-/vitest-5.1.2.tgz",
      "overridden": false
    }
  }
}
```

**Comando:** `npm --prefix frontend ls --all --json --userconfig=/dev/null --globalconfig=/tmp/neuropilot-cp1b-no-global-npmrc --logs-max=0`; retorno **0**, `0.352 s`.

```json
{
  "version": "0.5.0",
  "name": "neuropilot-dashboard",
  "dependencies": {
    "@playwright/test": {
      "version": "1.66.0",
      "resolved": "https://registry.npmjs.org/@playwright/test/-/test-1.66.0.tgz",
      "overridden": false,
      "dependencies": {
        "playwright": {
          "version": "1.66.0",
          "resolved": "https://registry.npmjs.org/playwright/-/playwright-1.66.0.tgz",
          "overridden": false,
          "dependencies": {
            "playwright-core": {
              "version": "1.66.0",
              "resolved": "https://registry.npmjs.org/playwright-core/-/playwright-core-1.66.0.tgz",
              "overridden": false
            }
          }
        }
      }
    },
    "@radix-ui/react-dialog": {
      "version": "1.3.4",
      "resolved": "https://registry.npmjs.org/@radix-ui/react-dialog/-/react-dialog-1.3.4.tgz",
      "overridden": false,
      "dependencies": {
        "@radix-ui/react-compose-refs": {
          "version": "1.1.7",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-compose-refs/-/react-compose-refs-1.1.7.tgz",
          "overridden": false,
          "dependencies": {
            "@types/react": {
              "version": "19.3.3"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-context": {
          "version": "1.3.2",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-context/-/react-context-1.3.2.tgz",
          "overridden": false,
          "dependencies": {
            "@types/react": {
              "version": "19.3.3"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-dismissable-layer": {
          "version": "1.2.4",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-dismissable-layer/-/react-dismissable-layer-1.2.4.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-compose-refs": {
              "version": "1.1.7"
            },
            "@radix-ui/react-primitive": {
              "version": "2.2.3"
            },
            "@radix-ui/react-use-callback-ref": {
              "version": "1.1.7"
            },
            "@radix-ui/react-use-effect-event": {
              "version": "0.0.7",
              "resolved": "https://registry.npmjs.org/@radix-ui/react-use-effect-event/-/react-use-effect-event-0.0.7.tgz",
              "overridden": false,
              "dependencies": {
                "@radix-ui/react-use-layout-effect": {
                  "version": "1.1.6"
                },
                "@types/react": {
                  "version": "19.3.3"
                },
                "react": {
                  "version": "19.3.1"
                }
              }
            },
            "@radix-ui/utils": {
              "version": "0.0.5"
            },
            "@types/react-dom": {
              "version": "19.3.0"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-focus-guards": {
          "version": "1.2.2",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-focus-guards/-/react-focus-guards-1.2.2.tgz",
          "overridden": false,
          "dependencies": {
            "@types/react": {
              "version": "19.3.3"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-focus-scope": {
          "version": "1.3.4",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-focus-scope/-/react-focus-scope-1.3.4.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-compose-refs": {
              "version": "1.1.7"
            },
            "@radix-ui/react-primitive": {
              "version": "2.2.3"
            },
            "@radix-ui/react-use-callback-ref": {
              "version": "1.1.7"
            },
            "@types/react-dom": {
              "version": "19.3.0"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-id": {
          "version": "1.1.6",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-id/-/react-id-1.1.6.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-use-layout-effect": {
              "version": "1.1.6"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-portal": {
          "version": "1.2.3",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-portal/-/react-portal-1.2.3.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-primitive": {
              "version": "2.2.3"
            },
            "@radix-ui/react-use-layout-effect": {
              "version": "1.1.6"
            },
            "@types/react-dom": {
              "version": "19.3.0"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-presence": {
          "version": "1.1.13",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-presence/-/react-presence-1.1.13.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-use-layout-effect": {
              "version": "1.1.6"
            },
            "@types/react-dom": {
              "version": "19.3.0"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-primitive": {
          "version": "2.2.3",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-primitive/-/react-primitive-2.2.3.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-slot": {
              "version": "1.5.3"
            },
            "@types/react-dom": {
              "version": "19.3.0"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-slot": {
          "version": "1.5.3",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-slot/-/react-slot-1.5.3.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-compose-refs": {
              "version": "1.1.7"
            },
            "@radix-ui/utils": {
              "version": "0.0.5"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-use-controllable-state": {
          "version": "1.3.3",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-use-controllable-state/-/react-use-controllable-state-1.3.3.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-use-effect-event": {
              "version": "0.0.7"
            },
            "@radix-ui/react-use-layout-effect": {
              "version": "1.1.6"
            },
            "@radix-ui/utils": {
              "version": "0.0.5"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-use-layout-effect": {
          "version": "1.1.6",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-use-layout-effect/-/react-use-layout-effect-1.1.6.tgz",
          "overridden": false,
          "dependencies": {
            "@types/react": {
              "version": "19.3.3"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/utils": {
          "version": "0.0.5",
          "resolved": "https://registry.npmjs.org/@radix-ui/utils/-/utils-0.0.5.tgz",
          "overridden": false,
          "dependencies": {
            "@types/react-dom": {
              "version": "19.3.0"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@types/react-dom": {
          "version": "19.3.0"
        },
        "@types/react": {
          "version": "19.3.3"
        },
        "react-dom": {
          "version": "19.3.1"
        },
        "react-remove-scroll": {
          "version": "2.7.2",
          "resolved": "https://registry.npmjs.org/react-remove-scroll/-/react-remove-scroll-2.7.2.tgz",
          "overridden": false,
          "dependencies": {
            "@types/react": {
              "version": "19.3.3"
            },
            "react-remove-scroll-bar": {
              "version": "2.3.9",
              "resolved": "https://registry.npmjs.org/react-remove-scroll-bar/-/react-remove-scroll-bar-2.3.9.tgz",
              "overridden": false,
              "dependencies": {
                "@types/react": {
                  "version": "19.3.3"
                },
                "react-style-singleton": {
                  "version": "2.2.3"
                },
                "react": {
                  "version": "19.3.1"
                },
                "tslib": {
                  "version": "2.9.1"
                }
              }
            },
            "react-style-singleton": {
              "version": "2.2.3",
              "resolved": "https://registry.npmjs.org/react-style-singleton/-/react-style-singleton-2.2.3.tgz",
              "overridden": false,
              "dependencies": {
                "@types/react": {
                  "version": "19.3.3"
                },
                "get-nonce": {
                  "version": "1.0.1",
                  "resolved": "https://registry.npmjs.org/get-nonce/-/get-nonce-1.0.1.tgz",
                  "overridden": false
                },
                "react": {
                  "version": "19.3.1"
                },
                "tslib": {
                  "version": "2.9.1"
                }
              }
            },
            "react": {
              "version": "19.3.1"
            },
            "tslib": {
              "version": "2.9.1",
              "resolved": "https://registry.npmjs.org/tslib/-/tslib-2.9.1.tgz",
              "overridden": false
            },
            "use-callback-ref": {
              "version": "1.3.3",
              "resolved": "https://registry.npmjs.org/use-callback-ref/-/use-callback-ref-1.3.3.tgz",
              "overridden": false,
              "dependencies": {
                "@types/react": {
                  "version": "19.3.3"
                },
                "react": {
                  "version": "19.3.1"
                },
                "tslib": {
                  "version": "2.9.1"
                }
              }
            },
            "use-sidecar": {
              "version": "1.1.3",
              "resolved": "https://registry.npmjs.org/use-sidecar/-/use-sidecar-1.1.3.tgz",
              "overridden": false,
              "dependencies": {
                "@types/react": {
                  "version": "19.3.3"
                },
                "detect-node-es": {
                  "version": "1.1.0",
                  "resolved": "https://registry.npmjs.org/detect-node-es/-/detect-node-es-1.1.0.tgz",
                  "overridden": false
                },
                "react": {
                  "version": "19.3.1"
                },
                "tslib": {
                  "version": "2.9.1"
                }
              }
            }
          }
        },
        "react": {
          "version": "19.3.1"
        }
      }
    },
    "@radix-ui/react-select": {
      "version": "2.4.4",
      "resolved": "https://registry.npmjs.org/@radix-ui/react-select/-/react-select-2.4.4.tgz",
      "overridden": false,
      "dependencies": {
        "@radix-ui/react-collection": {
          "version": "1.2.3",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-collection/-/react-collection-1.2.3.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-compose-refs": {
              "version": "1.1.7"
            },
            "@radix-ui/react-context": {
              "version": "1.3.2"
            },
            "@radix-ui/react-primitive": {
              "version": "2.2.3"
            },
            "@radix-ui/react-slot": {
              "version": "1.5.3"
            },
            "@radix-ui/react-use-layout-effect": {
              "version": "1.1.6"
            },
            "@types/react-dom": {
              "version": "19.3.0"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-compose-refs": {
          "version": "1.1.7"
        },
        "@radix-ui/react-context": {
          "version": "1.3.2"
        },
        "@radix-ui/react-direction": {
          "version": "1.2.2",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-direction/-/react-direction-1.2.2.tgz",
          "overridden": false,
          "dependencies": {
            "@types/react": {
              "version": "19.3.3"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-dismissable-layer": {
          "version": "1.2.4"
        },
        "@radix-ui/react-focus-guards": {
          "version": "1.2.2"
        },
        "@radix-ui/react-focus-scope": {
          "version": "1.3.4"
        },
        "@radix-ui/react-id": {
          "version": "1.1.6"
        },
        "@radix-ui/react-popper": {
          "version": "1.4.3",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-popper/-/react-popper-1.4.3.tgz",
          "overridden": false,
          "dependencies": {
            "@floating-ui/react-dom": {
              "version": "2.1.9",
              "resolved": "https://registry.npmjs.org/@floating-ui/react-dom/-/react-dom-2.1.9.tgz",
              "overridden": false,
              "dependencies": {
                "@floating-ui/dom": {
                  "version": "1.8.0",
                  "resolved": "https://registry.npmjs.org/@floating-ui/dom/-/dom-1.8.0.tgz",
                  "overridden": false,
                  "dependencies": {
                    "@floating-ui/core": {
                      "version": "1.8.0",
                      "resolved": "https://registry.npmjs.org/@floating-ui/core/-/core-1.8.0.tgz",
                      "overridden": false,
                      "dependencies": {
                        "@floating-ui/utils": {
                          "version": "0.2.12"
                        }
                      }
                    },
                    "@floating-ui/utils": {
                      "version": "0.2.12",
                      "resolved": "https://registry.npmjs.org/@floating-ui/utils/-/utils-0.2.12.tgz",
                      "overridden": false
                    }
                  }
                },
                "react-dom": {
                  "version": "19.3.1"
                },
                "react": {
                  "version": "19.3.1"
                }
              }
            },
            "@radix-ui/react-arrow": {
              "version": "1.1.20",
              "resolved": "https://registry.npmjs.org/@radix-ui/react-arrow/-/react-arrow-1.1.20.tgz",
              "overridden": false,
              "dependencies": {
                "@radix-ui/react-primitive": {
                  "version": "2.2.3"
                },
                "@types/react-dom": {
                  "version": "19.3.0"
                },
                "@types/react": {
                  "version": "19.3.3"
                },
                "react-dom": {
                  "version": "19.3.1"
                },
                "react": {
                  "version": "19.3.1"
                }
              }
            },
            "@radix-ui/react-compose-refs": {
              "version": "1.1.7"
            },
            "@radix-ui/react-context": {
              "version": "1.3.2"
            },
            "@radix-ui/react-primitive": {
              "version": "2.2.3"
            },
            "@radix-ui/react-use-callback-ref": {
              "version": "1.1.7"
            },
            "@radix-ui/react-use-layout-effect": {
              "version": "1.1.6"
            },
            "@radix-ui/react-use-size": {
              "version": "1.1.7",
              "resolved": "https://registry.npmjs.org/@radix-ui/react-use-size/-/react-use-size-1.1.7.tgz",
              "overridden": false,
              "dependencies": {
                "@radix-ui/react-use-layout-effect": {
                  "version": "1.1.6"
                },
                "@types/react": {
                  "version": "19.3.3"
                },
                "react": {
                  "version": "19.3.1"
                }
              }
            },
            "@radix-ui/utils": {
              "version": "0.0.5"
            },
            "@types/react-dom": {
              "version": "19.3.0"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-portal": {
          "version": "1.2.3"
        },
        "@radix-ui/react-presence": {
          "version": "1.1.13"
        },
        "@radix-ui/react-primitive": {
          "version": "2.2.3"
        },
        "@radix-ui/react-slot": {
          "version": "1.5.3"
        },
        "@radix-ui/react-use-callback-ref": {
          "version": "1.1.7",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-use-callback-ref/-/react-use-callback-ref-1.1.7.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-use-layout-effect": {
              "version": "1.1.6"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/react-use-controllable-state": {
          "version": "1.3.3"
        },
        "@radix-ui/react-use-layout-effect": {
          "version": "1.1.6"
        },
        "@radix-ui/react-visually-hidden": {
          "version": "1.2.16",
          "resolved": "https://registry.npmjs.org/@radix-ui/react-visually-hidden/-/react-visually-hidden-1.2.16.tgz",
          "overridden": false,
          "dependencies": {
            "@radix-ui/react-primitive": {
              "version": "2.2.3"
            },
            "@types/react-dom": {
              "version": "19.3.0"
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "@radix-ui/utils": {
          "version": "0.0.5"
        },
        "@types/react-dom": {
          "version": "19.3.0"
        },
        "@types/react": {
          "version": "19.3.3"
        },
        "react-dom": {
          "version": "19.3.1"
        },
        "react-remove-scroll": {
          "version": "2.7.2"
        },
        "react": {
          "version": "19.3.1"
        }
      }
    },
    "@radix-ui/react-tooltip": {
      "version": "1.4.4",
      "resolved": "https://registry.npmjs.org/@radix-ui/react-tooltip/-/react-tooltip-1.4.4.tgz",
      "overridden": false,
      "dependencies": {
        "@radix-ui/react-compose-refs": {
          "version": "1.1.7"
        },
        "@radix-ui/react-context": {
          "version": "1.3.2"
        },
        "@radix-ui/react-dismissable-layer": {
          "version": "1.2.4"
        },
        "@radix-ui/react-focus-scope": {
          "version": "1.3.4"
        },
        "@radix-ui/react-id": {
          "version": "1.1.6"
        },
        "@radix-ui/react-popper": {
          "version": "1.4.3"
        },
        "@radix-ui/react-portal": {
          "version": "1.2.3"
        },
        "@radix-ui/react-presence": {
          "version": "1.1.13"
        },
        "@radix-ui/react-primitive": {
          "version": "2.2.3"
        },
        "@radix-ui/react-slot": {
          "version": "1.5.3"
        },
        "@radix-ui/react-use-controllable-state": {
          "version": "1.3.3"
        },
        "@radix-ui/react-use-layout-effect": {
          "version": "1.1.6"
        },
        "@radix-ui/react-visually-hidden": {
          "version": "1.2.16"
        },
        "@radix-ui/utils": {
          "version": "0.0.5"
        },
        "@types/react-dom": {
          "version": "19.3.0"
        },
        "@types/react": {
          "version": "19.3.3"
        },
        "react-dom": {
          "version": "19.3.1"
        },
        "react": {
          "version": "19.3.1"
        }
      }
    },
    "@tailwindcss/vite": {
      "version": "4.3.5",
      "resolved": "https://registry.npmjs.org/@tailwindcss/vite/-/vite-4.3.5.tgz",
      "overridden": false,
      "dependencies": {
        "@tailwindcss/node": {
          "version": "4.3.5",
          "resolved": "https://registry.npmjs.org/@tailwindcss/node/-/node-4.3.5.tgz",
          "overridden": false,
          "dependencies": {
            "@jridgewell/remapping": {
              "version": "2.3.5",
              "resolved": "https://registry.npmjs.org/@jridgewell/remapping/-/remapping-2.3.5.tgz",
              "overridden": false,
              "dependencies": {
                "@jridgewell/gen-mapping": {
                  "version": "0.3.13",
                  "resolved": "https://registry.npmjs.org/@jridgewell/gen-mapping/-/gen-mapping-0.3.13.tgz",
                  "overridden": false,
                  "dependencies": {
                    "@jridgewell/sourcemap-codec": {
                      "version": "1.6.0"
                    },
                    "@jridgewell/trace-mapping": {
                      "version": "0.3.31"
                    }
                  }
                },
                "@jridgewell/trace-mapping": {
                  "version": "0.3.31"
                }
              }
            },
            "enhanced-resolve": {
              "version": "5.27.2",
              "resolved": "https://registry.npmjs.org/enhanced-resolve/-/enhanced-resolve-5.27.2.tgz",
              "overridden": false,
              "dependencies": {
                "graceful-fs": {
                  "version": "4.2.12",
                  "resolved": "https://registry.npmjs.org/graceful-fs/-/graceful-fs-4.2.12.tgz",
                  "overridden": false
                },
                "tapable": {
                  "version": "2.3.6",
                  "resolved": "https://registry.npmjs.org/tapable/-/tapable-2.3.6.tgz",
                  "overridden": false
                }
              }
            },
            "jiti": {
              "version": "2.7.0"
            },
            "lightningcss": {
              "version": "1.33.0"
            },
            "magic-string": {
              "version": "1.4.5"
            },
            "source-map-js": {
              "version": "1.3.0",
              "resolved": "https://registry.npmjs.org/source-map-js/-/source-map-js-1.3.0.tgz",
              "overridden": false
            },
            "tailwindcss": {
              "version": "4.3.5"
            }
          }
        },
        "@tailwindcss/oxide": {
          "version": "4.3.5",
          "resolved": "https://registry.npmjs.org/@tailwindcss/oxide/-/oxide-4.3.5.tgz",
          "overridden": false,
          "dependencies": {
            "@tailwindcss/oxide-android-arm64": {},
            "@tailwindcss/oxide-darwin-arm64": {},
            "@tailwindcss/oxide-darwin-x64": {},
            "@tailwindcss/oxide-freebsd-x64": {},
            "@tailwindcss/oxide-linux-arm-gnueabihf": {},
            "@tailwindcss/oxide-linux-arm64-gnu": {},
            "@tailwindcss/oxide-linux-arm64-musl": {},
            "@tailwindcss/oxide-linux-x64-gnu": {
              "version": "4.3.5",
              "resolved": "https://registry.npmjs.org/@tailwindcss/oxide-linux-x64-gnu/-/oxide-linux-x64-gnu-4.3.5.tgz",
              "overridden": false
            },
            "@tailwindcss/oxide-linux-x64-musl": {
              "version": "4.3.5",
              "resolved": "https://registry.npmjs.org/@tailwindcss/oxide-linux-x64-musl/-/oxide-linux-x64-musl-4.3.5.tgz",
              "overridden": false
            },
            "@tailwindcss/oxide-wasm32-wasi": {
              "version": "4.3.5",
              "resolved": "https://registry.npmjs.org/@tailwindcss/oxide-wasm32-wasi/-/oxide-wasm32-wasi-4.3.5.tgz",
              "overridden": false,
              "dependencies": {
                "@emnapi/core": {
                  "version": "1.11.3",
                  "overridden": false,
                  "dependencies": {
                    "@emnapi/wasi-threads": {
                      "version": "1.2.3"
                    },
                    "tslib": {
                      "version": "2.8.1"
                    }
                  }
                },
                "@emnapi/runtime": {
                  "version": "1.11.3",
                  "overridden": false,
                  "dependencies": {
                    "tslib": {
                      "version": "2.8.1"
                    }
                  }
                },
                "@emnapi/wasi-threads": {
                  "version": "1.2.3",
                  "overridden": false,
                  "dependencies": {
                    "tslib": {
                      "version": "2.8.1"
                    }
                  }
                },
                "@napi-rs/wasm-runtime": {
                  "version": "1.2.2",
                  "overridden": false,
                  "dependencies": {
                    "@emnapi/core": {
                      "version": "1.11.3"
                    },
                    "@emnapi/runtime": {
                      "version": "1.11.3"
                    },
                    "@tybys/wasm-util": {
                      "version": "0.10.3"
                    }
                  }
                },
                "@tybys/wasm-util": {
                  "version": "0.10.3",
                  "overridden": false,
                  "dependencies": {
                    "tslib": {
                      "version": "2.8.1"
                    }
                  }
                },
                "tslib": {
                  "version": "2.8.1",
                  "overridden": false
                }
              }
            },
            "@tailwindcss/oxide-win32-arm64-msvc": {},
            "@tailwindcss/oxide-win32-x64-msvc": {}
          }
        },
        "tailwindcss": {
          "version": "4.3.5"
        },
        "vite": {
          "version": "8.4.2"
        }
      }
    },
    "@testing-library/dom": {
      "version": "10.4.2",
      "resolved": "https://registry.npmjs.org/@testing-library/dom/-/dom-10.4.2.tgz",
      "overridden": false,
      "dependencies": {
        "@babel/code-frame": {
          "version": "7.29.17",
          "resolved": "https://registry.npmjs.org/@babel/code-frame/-/code-frame-7.29.17.tgz",
          "overridden": false,
          "dependencies": {
            "@babel/helper-validator-identifier": {
              "version": "7.29.17",
              "resolved": "https://registry.npmjs.org/@babel/helper-validator-identifier/-/helper-validator-identifier-7.29.17.tgz",
              "overridden": false
            },
            "js-tokens": {
              "version": "4.0.0",
              "resolved": "https://registry.npmjs.org/js-tokens/-/js-tokens-4.0.0.tgz",
              "overridden": false
            },
            "picocolors": {
              "version": "1.1.1"
            }
          }
        },
        "@babel/runtime": {
          "version": "7.29.17",
          "resolved": "https://registry.npmjs.org/@babel/runtime/-/runtime-7.29.17.tgz",
          "overridden": false
        },
        "@types/aria-query": {
          "version": "5.0.4",
          "resolved": "https://registry.npmjs.org/@types/aria-query/-/aria-query-5.0.4.tgz",
          "overridden": false
        },
        "aria-query": {
          "version": "5.3.0",
          "resolved": "https://registry.npmjs.org/aria-query/-/aria-query-5.3.0.tgz",
          "overridden": false,
          "dependencies": {
            "dequal": {
              "version": "2.0.3",
              "resolved": "https://registry.npmjs.org/dequal/-/dequal-2.0.3.tgz",
              "overridden": false
            }
          }
        },
        "dom-accessibility-api": {
          "version": "0.5.16",
          "resolved": "https://registry.npmjs.org/dom-accessibility-api/-/dom-accessibility-api-0.5.16.tgz",
          "overridden": false
        },
        "lz-string": {
          "version": "1.5.0",
          "resolved": "https://registry.npmjs.org/lz-string/-/lz-string-1.5.0.tgz",
          "overridden": false
        },
        "picocolors": {
          "version": "1.1.1",
          "resolved": "https://registry.npmjs.org/picocolors/-/picocolors-1.1.1.tgz",
          "overridden": false
        },
        "pretty-format": {
          "version": "27.5.1",
          "resolved": "https://registry.npmjs.org/pretty-format/-/pretty-format-27.5.1.tgz",
          "overridden": false,
          "dependencies": {
            "ansi-regex": {
              "version": "5.0.1",
              "resolved": "https://registry.npmjs.org/ansi-regex/-/ansi-regex-5.0.1.tgz",
              "overridden": false
            },
            "ansi-styles": {
              "version": "5.2.0",
              "resolved": "https://registry.npmjs.org/ansi-styles/-/ansi-styles-5.2.0.tgz",
              "overridden": false
            },
            "react-is": {
              "version": "17.0.2",
              "resolved": "https://registry.npmjs.org/react-is/-/react-is-17.0.2.tgz",
              "overridden": false
            }
          }
        }
      }
    },
    "@testing-library/jest-dom": {
      "version": "8.0.0",
      "resolved": "https://registry.npmjs.org/@testing-library/jest-dom/-/jest-dom-8.0.0.tgz",
      "overridden": false,
      "dependencies": {
        "@adobe/css-tools": {
          "version": "4.5.0",
          "resolved": "https://registry.npmjs.org/@adobe/css-tools/-/css-tools-4.5.0.tgz",
          "overridden": false
        },
        "@testing-library/dom": {
          "version": "10.4.2"
        },
        "aria-query": {
          "version": "5.3.0"
        },
        "css.escape": {
          "version": "1.5.1",
          "resolved": "https://registry.npmjs.org/css.escape/-/css.escape-1.5.1.tgz",
          "overridden": false
        },
        "dom-accessibility-api": {
          "version": "0.6.3",
          "resolved": "https://registry.npmjs.org/dom-accessibility-api/-/dom-accessibility-api-0.6.3.tgz",
          "overridden": false
        },
        "picocolors": {
          "version": "1.1.1"
        },
        "redent": {
          "version": "3.0.0",
          "resolved": "https://registry.npmjs.org/redent/-/redent-3.0.0.tgz",
          "overridden": false,
          "dependencies": {
            "indent-string": {
              "version": "4.0.0",
              "resolved": "https://registry.npmjs.org/indent-string/-/indent-string-4.0.0.tgz",
              "overridden": false
            },
            "strip-indent": {
              "version": "3.0.0",
              "resolved": "https://registry.npmjs.org/strip-indent/-/strip-indent-3.0.0.tgz",
              "overridden": false,
              "dependencies": {
                "min-indent": {
                  "version": "1.0.1",
                  "resolved": "https://registry.npmjs.org/min-indent/-/min-indent-1.0.1.tgz",
                  "overridden": false
                }
              }
            }
          }
        },
        "vitest": {
          "version": "5.1.2"
        }
      }
    },
    "@testing-library/react": {
      "version": "16.3.3",
      "resolved": "https://registry.npmjs.org/@testing-library/react/-/react-16.3.3.tgz",
      "overridden": false,
      "dependencies": {
        "@babel/runtime": {
          "version": "7.29.17"
        },
        "@testing-library/dom": {
          "version": "10.4.2"
        },
        "@types/react-dom": {
          "version": "19.3.0"
        },
        "@types/react": {
          "version": "19.3.3"
        },
        "react-dom": {
          "version": "19.3.1"
        },
        "react": {
          "version": "19.3.1"
        }
      }
    },
    "@testing-library/user-event": {
      "version": "14.6.15",
      "resolved": "https://registry.npmjs.org/@testing-library/user-event/-/user-event-14.6.15.tgz",
      "overridden": false,
      "dependencies": {
        "@testing-library/dom": {
          "version": "10.4.2"
        }
      }
    },
    "@types/node": {
      "version": "22.18.13",
      "resolved": "https://registry.npmjs.org/@types/node/-/node-22.18.13.tgz",
      "overridden": false,
      "dependencies": {
        "undici-types": {
          "version": "6.21.0",
          "resolved": "https://registry.npmjs.org/undici-types/-/undici-types-6.21.0.tgz",
          "overridden": false
        }
      }
    },
    "@types/react-dom": {
      "version": "19.3.0",
      "resolved": "https://registry.npmjs.org/@types/react-dom/-/react-dom-19.3.0.tgz",
      "overridden": false,
      "dependencies": {
        "@types/react": {
          "version": "19.3.3"
        }
      }
    },
    "@types/react": {
      "version": "19.3.3",
      "resolved": "https://registry.npmjs.org/@types/react/-/react-19.3.3.tgz",
      "overridden": false,
      "dependencies": {
        "csstype": {
          "version": "3.2.4",
          "resolved": "https://registry.npmjs.org/csstype/-/csstype-3.2.4.tgz",
          "overridden": false
        }
      }
    },
    "@vitejs/plugin-react": {
      "version": "6.3.1",
      "resolved": "https://registry.npmjs.org/@vitejs/plugin-react/-/plugin-react-6.3.1.tgz",
      "overridden": false,
      "dependencies": {
        "@rolldown/plugin-babel": {},
        "@rolldown/pluginutils": {
          "version": "1.1.2",
          "resolved": "https://registry.npmjs.org/@rolldown/pluginutils/-/pluginutils-1.1.2.tgz",
          "overridden": false
        },
        "babel-plugin-react-compiler": {},
        "oxc-transform-react": {},
        "vite": {
          "version": "8.4.2"
        }
      }
    },
    "axe-core": {
      "version": "4.14.1",
      "resolved": "https://registry.npmjs.org/axe-core/-/axe-core-4.14.1.tgz",
      "overridden": false
    },
    "class-variance-authority": {
      "version": "0.7.1",
      "resolved": "https://registry.npmjs.org/class-variance-authority/-/class-variance-authority-0.7.1.tgz",
      "overridden": false,
      "dependencies": {
        "clsx": {
          "version": "2.1.1"
        }
      }
    },
    "clsx": {
      "version": "2.1.1",
      "resolved": "https://registry.npmjs.org/clsx/-/clsx-2.1.1.tgz",
      "overridden": false
    },
    "jsdom": {
      "version": "27.2.0",
      "resolved": "https://registry.npmjs.org/jsdom/-/jsdom-27.2.0.tgz",
      "overridden": false,
      "dependencies": {
        "@acemir/cssom": {
          "version": "0.9.33",
          "resolved": "https://registry.npmjs.org/@acemir/cssom/-/cssom-0.9.33.tgz",
          "overridden": false
        },
        "@asamuzakjp/dom-selector": {
          "version": "6.8.1",
          "resolved": "https://registry.npmjs.org/@asamuzakjp/dom-selector/-/dom-selector-6.8.1.tgz",
          "overridden": false,
          "dependencies": {
            "@asamuzakjp/nwsapi": {
              "version": "2.3.9",
              "resolved": "https://registry.npmjs.org/@asamuzakjp/nwsapi/-/nwsapi-2.3.9.tgz",
              "overridden": false
            },
            "bidi-js": {
              "version": "1.1.0",
              "resolved": "https://registry.npmjs.org/bidi-js/-/bidi-js-1.1.0.tgz",
              "overridden": false,
              "dependencies": {
                "require-from-string": {
                  "version": "2.0.2",
                  "resolved": "https://registry.npmjs.org/require-from-string/-/require-from-string-2.0.2.tgz",
                  "overridden": false
                }
              }
            },
            "css-tree": {
              "version": "3.2.1",
              "resolved": "https://registry.npmjs.org/css-tree/-/css-tree-3.2.1.tgz",
              "overridden": false,
              "dependencies": {
                "mdn-data": {
                  "version": "2.27.1",
                  "resolved": "https://registry.npmjs.org/mdn-data/-/mdn-data-2.27.1.tgz",
                  "overridden": false
                },
                "source-map-js": {
                  "version": "1.3.0"
                }
              }
            },
            "is-potential-custom-element-name": {
              "version": "1.0.1"
            },
            "lru-cache": {
              "version": "11.6.0",
              "resolved": "https://registry.npmjs.org/lru-cache/-/lru-cache-11.6.0.tgz",
              "overridden": false
            }
          }
        },
        "canvas": {},
        "cssstyle": {
          "version": "5.3.7",
          "resolved": "https://registry.npmjs.org/cssstyle/-/cssstyle-5.3.7.tgz",
          "overridden": false,
          "dependencies": {
            "@asamuzakjp/css-color": {
              "version": "4.1.2",
              "resolved": "https://registry.npmjs.org/@asamuzakjp/css-color/-/css-color-4.1.2.tgz",
              "overridden": false,
              "dependencies": {
                "@csstools/css-calc": {
                  "version": "3.4.4",
                  "resolved": "https://registry.npmjs.org/@csstools/css-calc/-/css-calc-3.4.4.tgz",
                  "overridden": false,
                  "dependencies": {
                    "@csstools/css-parser-algorithms": {
                      "version": "4.0.3"
                    },
                    "@csstools/css-tokenizer": {
                      "version": "4.0.3"
                    }
                  }
                },
                "@csstools/css-color-parser": {
                  "version": "4.2.8",
                  "resolved": "https://registry.npmjs.org/@csstools/css-color-parser/-/css-color-parser-4.2.8.tgz",
                  "overridden": false,
                  "dependencies": {
                    "@csstools/color-helpers": {
                      "version": "6.1.3",
                      "resolved": "https://registry.npmjs.org/@csstools/color-helpers/-/color-helpers-6.1.3.tgz",
                      "overridden": false
                    },
                    "@csstools/css-calc": {
                      "version": "3.4.4"
                    },
                    "@csstools/css-parser-algorithms": {
                      "version": "4.0.3"
                    },
                    "@csstools/css-tokenizer": {
                      "version": "4.0.3"
                    }
                  }
                },
                "@csstools/css-parser-algorithms": {
                  "version": "4.0.3",
                  "resolved": "https://registry.npmjs.org/@csstools/css-parser-algorithms/-/css-parser-algorithms-4.0.3.tgz",
                  "overridden": false,
                  "dependencies": {
                    "@csstools/css-tokenizer": {
                      "version": "4.0.3"
                    }
                  }
                },
                "@csstools/css-tokenizer": {
                  "version": "4.0.3",
                  "resolved": "https://registry.npmjs.org/@csstools/css-tokenizer/-/css-tokenizer-4.0.3.tgz",
                  "overridden": false
                },
                "lru-cache": {
                  "version": "11.6.0"
                }
              }
            },
            "@csstools/css-syntax-patches-for-csstree": {
              "version": "1.1.17",
              "resolved": "https://registry.npmjs.org/@csstools/css-syntax-patches-for-csstree/-/css-syntax-patches-for-csstree-1.1.17.tgz",
              "overridden": false,
              "dependencies": {
                "css-tree": {
                  "version": "3.2.1"
                }
              }
            },
            "css-tree": {
              "version": "3.2.1"
            },
            "lru-cache": {
              "version": "11.6.0"
            }
          }
        },
        "data-urls": {
          "version": "6.0.1",
          "resolved": "https://registry.npmjs.org/data-urls/-/data-urls-6.0.1.tgz",
          "overridden": false,
          "dependencies": {
            "whatwg-mimetype": {
              "version": "5.0.0",
              "resolved": "https://registry.npmjs.org/whatwg-mimetype/-/whatwg-mimetype-5.0.0.tgz",
              "overridden": false
            },
            "whatwg-url": {
              "version": "15.1.0"
            }
          }
        },
        "decimal.js": {
          "version": "10.6.0",
          "resolved": "https://registry.npmjs.org/decimal.js/-/decimal.js-10.6.0.tgz",
          "overridden": false
        },
        "html-encoding-sniffer": {
          "version": "4.0.0",
          "resolved": "https://registry.npmjs.org/html-encoding-sniffer/-/html-encoding-sniffer-4.0.0.tgz",
          "overridden": false,
          "dependencies": {
            "whatwg-encoding": {
              "version": "3.1.1"
            }
          }
        },
        "http-proxy-agent": {
          "version": "7.0.2",
          "resolved": "https://registry.npmjs.org/http-proxy-agent/-/http-proxy-agent-7.0.2.tgz",
          "overridden": false,
          "dependencies": {
            "agent-base": {
              "version": "7.1.4",
              "resolved": "https://registry.npmjs.org/agent-base/-/agent-base-7.1.4.tgz",
              "overridden": false
            },
            "debug": {
              "version": "4.4.3",
              "resolved": "https://registry.npmjs.org/debug/-/debug-4.4.3.tgz",
              "overridden": false,
              "dependencies": {
                "ms": {
                  "version": "2.1.3",
                  "resolved": "https://registry.npmjs.org/ms/-/ms-2.1.3.tgz",
                  "overridden": false
                }
              }
            }
          }
        },
        "https-proxy-agent": {
          "version": "7.0.6",
          "resolved": "https://registry.npmjs.org/https-proxy-agent/-/https-proxy-agent-7.0.6.tgz",
          "overridden": false,
          "dependencies": {
            "agent-base": {
              "version": "7.1.4"
            },
            "debug": {
              "version": "4.4.3"
            }
          }
        },
        "is-potential-custom-element-name": {
          "version": "1.0.1",
          "resolved": "https://registry.npmjs.org/is-potential-custom-element-name/-/is-potential-custom-element-name-1.0.1.tgz",
          "overridden": false
        },
        "parse5": {
          "version": "8.1.1",
          "resolved": "https://registry.npmjs.org/parse5/-/parse5-8.1.1.tgz",
          "overridden": false,
          "dependencies": {
            "entities": {
              "version": "9.0.0",
              "resolved": "https://registry.npmjs.org/entities/-/entities-9.0.0.tgz",
              "overridden": false
            }
          }
        },
        "saxes": {
          "version": "6.0.0",
          "resolved": "https://registry.npmjs.org/saxes/-/saxes-6.0.0.tgz",
          "overridden": false,
          "dependencies": {
            "xmlchars": {
              "version": "2.2.0",
              "resolved": "https://registry.npmjs.org/xmlchars/-/xmlchars-2.2.0.tgz",
              "overridden": false
            }
          }
        },
        "symbol-tree": {
          "version": "3.2.4",
          "resolved": "https://registry.npmjs.org/symbol-tree/-/symbol-tree-3.2.4.tgz",
          "overridden": false
        },
        "tough-cookie": {
          "version": "6.1.0",
          "resolved": "https://registry.npmjs.org/tough-cookie/-/tough-cookie-6.1.0.tgz",
          "overridden": false,
          "dependencies": {
            "tldts": {
              "version": "7.6.6",
              "resolved": "https://registry.npmjs.org/tldts/-/tldts-7.6.6.tgz",
              "overridden": false,
              "dependencies": {
                "tldts-core": {
                  "version": "7.6.6",
                  "resolved": "https://registry.npmjs.org/tldts-core/-/tldts-core-7.6.6.tgz",
                  "overridden": false
                }
              }
            }
          }
        },
        "w3c-xmlserializer": {
          "version": "5.0.0",
          "resolved": "https://registry.npmjs.org/w3c-xmlserializer/-/w3c-xmlserializer-5.0.0.tgz",
          "overridden": false,
          "dependencies": {
            "xml-name-validator": {
              "version": "5.0.0"
            }
          }
        },
        "webidl-conversions": {
          "version": "8.0.1",
          "resolved": "https://registry.npmjs.org/webidl-conversions/-/webidl-conversions-8.0.1.tgz",
          "overridden": false
        },
        "whatwg-encoding": {
          "version": "3.1.1",
          "resolved": "https://registry.npmjs.org/whatwg-encoding/-/whatwg-encoding-3.1.1.tgz",
          "overridden": false,
          "dependencies": {
            "iconv-lite": {
              "version": "0.6.3",
              "resolved": "https://registry.npmjs.org/iconv-lite/-/iconv-lite-0.6.3.tgz",
              "overridden": false,
              "dependencies": {
                "safer-buffer": {
                  "version": "2.1.2",
                  "resolved": "https://registry.npmjs.org/safer-buffer/-/safer-buffer-2.1.2.tgz",
                  "overridden": false
                }
              }
            }
          }
        },
        "whatwg-mimetype": {
          "version": "4.0.0",
          "resolved": "https://registry.npmjs.org/whatwg-mimetype/-/whatwg-mimetype-4.0.0.tgz",
          "overridden": false
        },
        "whatwg-url": {
          "version": "15.1.0",
          "resolved": "https://registry.npmjs.org/whatwg-url/-/whatwg-url-15.1.0.tgz",
          "overridden": false,
          "dependencies": {
            "tr46": {
              "version": "6.0.0",
              "resolved": "https://registry.npmjs.org/tr46/-/tr46-6.0.0.tgz",
              "overridden": false,
              "dependencies": {
                "punycode": {
                  "version": "2.3.1",
                  "resolved": "https://registry.npmjs.org/punycode/-/punycode-2.3.1.tgz",
                  "overridden": false
                }
              }
            },
            "webidl-conversions": {
              "version": "8.0.1"
            }
          }
        },
        "ws": {
          "version": "8.23.2",
          "resolved": "https://registry.npmjs.org/ws/-/ws-8.23.2.tgz",
          "overridden": false,
          "dependencies": {
            "bufferutil": {},
            "utf-8-validate": {}
          }
        },
        "xml-name-validator": {
          "version": "5.0.0",
          "resolved": "https://registry.npmjs.org/xml-name-validator/-/xml-name-validator-5.0.0.tgz",
          "overridden": false
        }
      }
    },
    "lucide-react": {
      "version": "1.89.0",
      "resolved": "https://registry.npmjs.org/lucide-react/-/lucide-react-1.89.0.tgz",
      "overridden": false,
      "dependencies": {
        "@types/react": {
          "version": "19.3.3"
        },
        "react": {
          "version": "19.3.1"
        }
      }
    },
    "react-dom": {
      "version": "19.3.1",
      "resolved": "https://registry.npmjs.org/react-dom/-/react-dom-19.3.1.tgz",
      "overridden": false,
      "dependencies": {
        "react": {
          "version": "19.3.1"
        },
        "scheduler": {
          "version": "0.28.0",
          "resolved": "https://registry.npmjs.org/scheduler/-/scheduler-0.28.0.tgz",
          "overridden": false
        }
      }
    },
    "react-is": {
      "version": "19.3.1",
      "resolved": "https://registry.npmjs.org/react-is/-/react-is-19.3.1.tgz",
      "overridden": false
    },
    "react-router-dom": {
      "version": "7.18.7",
      "resolved": "https://registry.npmjs.org/react-router-dom/-/react-router-dom-7.18.7.tgz",
      "overridden": false,
      "dependencies": {
        "react-dom": {
          "version": "19.3.1"
        },
        "react-router": {
          "version": "7.18.7",
          "resolved": "https://registry.npmjs.org/react-router/-/react-router-7.18.7.tgz",
          "overridden": false,
          "dependencies": {
            "@types/react": {
              "version": "19.3.3"
            },
            "cookie": {
              "version": "1.1.1",
              "resolved": "https://registry.npmjs.org/cookie/-/cookie-1.1.1.tgz",
              "overridden": false
            },
            "react-dom": {
              "version": "19.3.1"
            },
            "react": {
              "version": "19.3.1"
            },
            "set-cookie-parser": {
              "version": "2.7.3",
              "resolved": "https://registry.npmjs.org/set-cookie-parser/-/set-cookie-parser-2.7.3.tgz",
              "overridden": false
            }
          }
        },
        "react": {
          "version": "19.3.1"
        }
      }
    },
    "react": {
      "version": "19.3.1",
      "resolved": "https://registry.npmjs.org/react/-/react-19.3.1.tgz",
      "overridden": false
    },
    "recharts": {
      "version": "3.11.3",
      "resolved": "https://registry.npmjs.org/recharts/-/recharts-3.11.3.tgz",
      "overridden": false,
      "dependencies": {
        "@reduxjs/toolkit": {
          "version": "2.16.0",
          "resolved": "https://registry.npmjs.org/@reduxjs/toolkit/-/toolkit-2.16.0.tgz",
          "overridden": false,
          "dependencies": {
            "@standard-schema/spec": {
              "version": "1.1.0",
              "resolved": "https://registry.npmjs.org/@standard-schema/spec/-/spec-1.1.0.tgz",
              "overridden": false
            },
            "@standard-schema/utils": {
              "version": "0.3.0",
              "resolved": "https://registry.npmjs.org/@standard-schema/utils/-/utils-0.3.0.tgz",
              "overridden": false
            },
            "@types/react": {
              "version": "19.3.3"
            },
            "immer": {
              "version": "11.2.14"
            },
            "react-redux": {
              "version": "9.3.1"
            },
            "react": {
              "version": "19.3.1"
            },
            "redux-thunk": {
              "version": "3.1.0",
              "resolved": "https://registry.npmjs.org/redux-thunk/-/redux-thunk-3.1.0.tgz",
              "overridden": false,
              "dependencies": {
                "redux": {
                  "version": "5.0.1"
                }
              }
            },
            "redux": {
              "version": "5.0.1",
              "resolved": "https://registry.npmjs.org/redux/-/redux-5.0.1.tgz",
              "overridden": false
            },
            "reselect": {
              "version": "5.2.0"
            }
          }
        },
        "@types/react": {
          "version": "19.3.3"
        },
        "decimal.js-light": {
          "version": "2.5.1",
          "resolved": "https://registry.npmjs.org/decimal.js-light/-/decimal.js-light-2.5.1.tgz",
          "overridden": false
        },
        "es-toolkit": {
          "version": "1.53.2",
          "resolved": "https://registry.npmjs.org/es-toolkit/-/es-toolkit-1.53.2.tgz",
          "overridden": false
        },
        "eventemitter3": {
          "version": "5.0.4",
          "resolved": "https://registry.npmjs.org/eventemitter3/-/eventemitter3-5.0.4.tgz",
          "overridden": false
        },
        "immer": {
          "version": "11.2.14",
          "resolved": "https://registry.npmjs.org/immer/-/immer-11.2.14.tgz",
          "overridden": false
        },
        "react-dom": {
          "version": "19.3.1"
        },
        "react-is": {
          "version": "19.3.1"
        },
        "react-redux": {
          "version": "9.3.1",
          "resolved": "https://registry.npmjs.org/react-redux/-/react-redux-9.3.1.tgz",
          "overridden": false,
          "dependencies": {
            "@types/react": {
              "version": "19.3.3"
            },
            "@types/use-sync-external-store": {
              "version": "0.0.6",
              "resolved": "https://registry.npmjs.org/@types/use-sync-external-store/-/use-sync-external-store-0.0.6.tgz",
              "overridden": false
            },
            "react": {
              "version": "19.3.1"
            },
            "redux": {
              "version": "5.0.1"
            },
            "use-sync-external-store": {
              "version": "1.7.0"
            }
          }
        },
        "react": {
          "version": "19.3.1"
        },
        "reselect": {
          "version": "5.2.0",
          "resolved": "https://registry.npmjs.org/reselect/-/reselect-5.2.0.tgz",
          "overridden": false
        },
        "tiny-invariant": {
          "version": "1.3.3",
          "resolved": "https://registry.npmjs.org/tiny-invariant/-/tiny-invariant-1.3.3.tgz",
          "overridden": false
        },
        "use-sync-external-store": {
          "version": "1.7.0",
          "resolved": "https://registry.npmjs.org/use-sync-external-store/-/use-sync-external-store-1.7.0.tgz",
          "overridden": false,
          "dependencies": {
            "react": {
              "version": "19.3.1"
            }
          }
        },
        "victory-vendor": {
          "version": "38.1.1",
          "resolved": "https://registry.npmjs.org/victory-vendor/-/victory-vendor-38.1.1.tgz",
          "overridden": false,
          "dependencies": {
            "@types/d3-array": {
              "version": "3.2.2",
              "resolved": "https://registry.npmjs.org/@types/d3-array/-/d3-array-3.2.2.tgz",
              "overridden": false
            },
            "@types/d3-ease": {
              "version": "3.0.2",
              "resolved": "https://registry.npmjs.org/@types/d3-ease/-/d3-ease-3.0.2.tgz",
              "overridden": false
            },
            "@types/d3-interpolate": {
              "version": "3.0.4",
              "resolved": "https://registry.npmjs.org/@types/d3-interpolate/-/d3-interpolate-3.0.4.tgz",
              "overridden": false,
              "dependencies": {
                "@types/d3-color": {
                  "version": "3.1.3",
                  "resolved": "https://registry.npmjs.org/@types/d3-color/-/d3-color-3.1.3.tgz",
                  "overridden": false
                }
              }
            },
            "@types/d3-scale": {
              "version": "4.0.9",
              "resolved": "https://registry.npmjs.org/@types/d3-scale/-/d3-scale-4.0.9.tgz",
              "overridden": false,
              "dependencies": {
                "@types/d3-time": {
                  "version": "3.0.4"
                }
              }
            },
            "@types/d3-shape": {
              "version": "3.2.0",
              "resolved": "https://registry.npmjs.org/@types/d3-shape/-/d3-shape-3.2.0.tgz",
              "overridden": false,
              "dependencies": {
                "@types/d3-path": {
                  "version": "3.1.1",
                  "resolved": "https://registry.npmjs.org/@types/d3-path/-/d3-path-3.1.1.tgz",
                  "overridden": false
                }
              }
            },
            "@types/d3-time": {
              "version": "3.0.4",
              "resolved": "https://registry.npmjs.org/@types/d3-time/-/d3-time-3.0.4.tgz",
              "overridden": false
            },
            "@types/d3-timer": {
              "version": "3.0.2",
              "resolved": "https://registry.npmjs.org/@types/d3-timer/-/d3-timer-3.0.2.tgz",
              "overridden": false
            },
            "d3-array": {
              "version": "3.2.5",
              "resolved": "https://registry.npmjs.org/d3-array/-/d3-array-3.2.5.tgz",
              "overridden": false,
              "dependencies": {
                "internmap": {
                  "version": "2.0.3",
                  "resolved": "https://registry.npmjs.org/internmap/-/internmap-2.0.3.tgz",
                  "overridden": false
                }
              }
            },
            "d3-ease": {
              "version": "3.0.2",
              "resolved": "https://registry.npmjs.org/d3-ease/-/d3-ease-3.0.2.tgz",
              "overridden": false
            },
            "d3-interpolate": {
              "version": "3.0.2",
              "resolved": "https://registry.npmjs.org/d3-interpolate/-/d3-interpolate-3.0.2.tgz",
              "overridden": false,
              "dependencies": {
                "d3-color": {
                  "version": "3.1.1",
                  "resolved": "https://registry.npmjs.org/d3-color/-/d3-color-3.1.1.tgz",
                  "overridden": false
                }
              }
            },
            "d3-scale": {
              "version": "4.0.3",
              "resolved": "https://registry.npmjs.org/d3-scale/-/d3-scale-4.0.3.tgz",
              "overridden": false,
              "dependencies": {
                "d3-array": {
                  "version": "3.2.5"
                },
                "d3-format": {
                  "version": "3.1.3",
                  "resolved": "https://registry.npmjs.org/d3-format/-/d3-format-3.1.3.tgz",
                  "overridden": false
                },
                "d3-interpolate": {
                  "version": "3.0.2"
                },
                "d3-time-format": {
                  "version": "4.1.1",
                  "resolved": "https://registry.npmjs.org/d3-time-format/-/d3-time-format-4.1.1.tgz",
                  "overridden": false,
                  "dependencies": {
                    "d3-time": {
                      "version": "3.1.1"
                    }
                  }
                },
                "d3-time": {
                  "version": "3.1.1"
                }
              }
            },
            "d3-shape": {
              "version": "3.2.1",
              "resolved": "https://registry.npmjs.org/d3-shape/-/d3-shape-3.2.1.tgz",
              "overridden": false,
              "dependencies": {
                "d3-path": {
                  "version": "3.1.1",
                  "resolved": "https://registry.npmjs.org/d3-path/-/d3-path-3.1.1.tgz",
                  "overridden": false
                }
              }
            },
            "d3-time": {
              "version": "3.1.1",
              "resolved": "https://registry.npmjs.org/d3-time/-/d3-time-3.1.1.tgz",
              "overridden": false,
              "dependencies": {
                "d3-array": {
                  "version": "3.2.5"
                }
              }
            },
            "d3-timer": {
              "version": "3.0.2",
              "resolved": "https://registry.npmjs.org/d3-timer/-/d3-timer-3.0.2.tgz",
              "overridden": false
            }
          }
        }
      }
    },
    "tailwind-merge": {
      "version": "3.7.3",
      "resolved": "https://registry.npmjs.org/tailwind-merge/-/tailwind-merge-3.7.3.tgz",
      "overridden": false
    },
    "tailwindcss": {
      "version": "4.3.5",
      "resolved": "https://registry.npmjs.org/tailwindcss/-/tailwindcss-4.3.5.tgz",
      "overridden": false
    },
    "typescript": {
      "version": "5.9.3",
      "resolved": "https://registry.npmjs.org/typescript/-/typescript-5.9.3.tgz",
      "overridden": false
    },
    "vite": {
      "version": "8.4.2",
      "resolved": "https://registry.npmjs.org/vite/-/vite-8.4.2.tgz",
      "overridden": false,
      "dependencies": {
        "@types/node": {
          "version": "22.18.13"
        },
        "@vitejs/devtools": {},
        "esbuild": {},
        "fsevents": {},
        "jiti": {
          "version": "2.7.0",
          "resolved": "https://registry.npmjs.org/jiti/-/jiti-2.7.0.tgz",
          "overridden": false
        },
        "less": {},
        "lightningcss": {
          "version": "1.33.0",
          "resolved": "https://registry.npmjs.org/lightningcss/-/lightningcss-1.33.0.tgz",
          "overridden": false,
          "dependencies": {
            "detect-libc": {
              "version": "2.1.2",
              "resolved": "https://registry.npmjs.org/detect-libc/-/detect-libc-2.1.2.tgz",
              "overridden": false
            },
            "lightningcss-android-arm64": {},
            "lightningcss-darwin-arm64": {},
            "lightningcss-darwin-x64": {},
            "lightningcss-freebsd-x64": {},
            "lightningcss-linux-arm-gnueabihf": {},
            "lightningcss-linux-arm64-gnu": {},
            "lightningcss-linux-arm64-musl": {},
            "lightningcss-linux-x64-gnu": {
              "version": "1.33.0",
              "resolved": "https://registry.npmjs.org/lightningcss-linux-x64-gnu/-/lightningcss-linux-x64-gnu-1.33.0.tgz",
              "overridden": false
            },
            "lightningcss-linux-x64-musl": {
              "version": "1.33.0",
              "resolved": "https://registry.npmjs.org/lightningcss-linux-x64-musl/-/lightningcss-linux-x64-musl-1.33.0.tgz",
              "overridden": false
            },
            "lightningcss-win32-arm64-msvc": {},
            "lightningcss-win32-x64-msvc": {}
          }
        },
        "napi-windows-process-start-time": {},
        "picomatch": {
          "version": "4.0.7",
          "resolved": "https://registry.npmjs.org/picomatch/-/picomatch-4.0.7.tgz",
          "overridden": false
        },
        "postcss": {
          "version": "8.5.34",
          "resolved": "https://registry.npmjs.org/postcss/-/postcss-8.5.34.tgz",
          "overridden": false,
          "dependencies": {
            "nanoid": {
              "version": "3.3.20",
              "resolved": "https://registry.npmjs.org/nanoid/-/nanoid-3.3.20.tgz",
              "overridden": false
            },
            "picocolors": {
              "version": "1.1.1"
            },
            "source-map-js": {
              "version": "1.3.0"
            }
          }
        },
        "rolldown": {
          "version": "1.4.0",
          "resolved": "https://registry.npmjs.org/rolldown/-/rolldown-1.4.0.tgz",
          "overridden": false,
          "dependencies": {
            "@oxc-project/types": {
              "version": "0.161.0",
              "resolved": "https://registry.npmjs.org/@oxc-project/types/-/types-0.161.0.tgz",
              "overridden": false
            },
            "@rolldown/binding-android-arm-eabi": {},
            "@rolldown/binding-android-arm64": {},
            "@rolldown/binding-darwin-arm64": {},
            "@rolldown/binding-darwin-x64": {},
            "@rolldown/binding-freebsd-x64": {},
            "@rolldown/binding-linux-arm-gnueabihf": {},
            "@rolldown/binding-linux-arm64-gnu": {},
            "@rolldown/binding-linux-arm64-musl": {},
            "@rolldown/binding-linux-ppc64-gnu": {},
            "@rolldown/binding-linux-s390x-gnu": {},
            "@rolldown/binding-linux-x64-gnu": {
              "version": "1.4.0",
              "resolved": "https://registry.npmjs.org/@rolldown/binding-linux-x64-gnu/-/binding-linux-x64-gnu-1.4.0.tgz",
              "overridden": false
            },
            "@rolldown/binding-linux-x64-musl": {
              "version": "1.4.0",
              "resolved": "https://registry.npmjs.org/@rolldown/binding-linux-x64-musl/-/binding-linux-x64-musl-1.4.0.tgz",
              "overridden": false
            },
            "@rolldown/binding-openharmony-arm64": {},
            "@rolldown/binding-wasm32-wasi": {},
            "@rolldown/binding-win32-arm64-msvc": {},
            "@rolldown/binding-win32-x64-msvc": {},
            "@rolldown/pluginutils": {
              "version": "1.1.2"
            }
          }
        },
        "sass-embedded": {},
        "sass": {},
        "stylus": {},
        "sugarss": {},
        "terser": {},
        "tinyglobby": {
          "version": "0.2.17",
          "resolved": "https://registry.npmjs.org/tinyglobby/-/tinyglobby-0.2.17.tgz",
          "overridden": false,
          "dependencies": {
            "fdir": {
              "version": "6.5.0",
              "resolved": "https://registry.npmjs.org/fdir/-/fdir-6.5.0.tgz",
              "overridden": false,
              "dependencies": {
                "picomatch": {
                  "version": "4.0.7"
                }
              }
            },
            "picomatch": {
              "version": "4.0.7"
            }
          }
        },
        "tsx": {},
        "yaml": {}
      }
    },
    "vitest": {
      "version": "5.1.2",
      "resolved": "https://registry.npmjs.org/vitest/-/vitest-5.1.2.tgz",
      "overridden": false,
      "dependencies": {
        "@edge-runtime/vm": {},
        "@opentelemetry/api": {},
        "@types/chai": {
          "version": "5.2.3",
          "resolved": "https://registry.npmjs.org/@types/chai/-/chai-5.2.3.tgz",
          "overridden": false,
          "dependencies": {
            "@types/deep-eql": {
              "version": "4.0.2",
              "resolved": "https://registry.npmjs.org/@types/deep-eql/-/deep-eql-4.0.2.tgz",
              "overridden": false
            },
            "assertion-error": {
              "version": "2.0.1",
              "resolved": "https://registry.npmjs.org/assertion-error/-/assertion-error-2.0.1.tgz",
              "overridden": false
            }
          }
        },
        "@types/node": {
          "version": "22.18.13"
        },
        "@vitest/browser-playwright": {},
        "@vitest/browser-preview": {},
        "@vitest/browser-webdriverio": {},
        "@vitest/coverage-istanbul": {},
        "@vitest/coverage-v8": {},
        "@vitest/mocker": {
          "version": "5.1.2",
          "resolved": "https://registry.npmjs.org/@vitest/mocker/-/mocker-5.1.2.tgz",
          "overridden": false,
          "dependencies": {
            "@jridgewell/trace-mapping": {
              "version": "0.3.31",
              "resolved": "https://registry.npmjs.org/@jridgewell/trace-mapping/-/trace-mapping-0.3.31.tgz",
              "overridden": false,
              "dependencies": {
                "@jridgewell/resolve-uri": {
                  "version": "3.1.3",
                  "resolved": "https://registry.npmjs.org/@jridgewell/resolve-uri/-/resolve-uri-3.1.3.tgz",
                  "overridden": false
                },
                "@jridgewell/sourcemap-codec": {
                  "version": "1.6.0"
                }
              }
            },
            "@vitest/spy": {
              "version": "5.1.2",
              "resolved": "https://registry.npmjs.org/@vitest/spy/-/spy-5.1.2.tgz",
              "overridden": false
            },
            "estree-walker": {
              "version": "3.0.3",
              "resolved": "https://registry.npmjs.org/estree-walker/-/estree-walker-3.0.3.tgz",
              "overridden": false,
              "dependencies": {
                "@types/estree": {
                  "version": "1.0.11",
                  "resolved": "https://registry.npmjs.org/@types/estree/-/estree-1.0.11.tgz",
                  "overridden": false
                }
              }
            },
            "magic-string": {
              "version": "1.4.5"
            },
            "msw": {},
            "vite": {
              "version": "8.4.2"
            }
          }
        },
        "@vitest/ui": {},
        "chai": {
          "version": "6.3.0",
          "resolved": "https://registry.npmjs.org/chai/-/chai-6.3.0.tgz",
          "overridden": false
        },
        "es-module-lexer": {
          "version": "2.3.2",
          "resolved": "https://registry.npmjs.org/es-module-lexer/-/es-module-lexer-2.3.2.tgz",
          "overridden": false
        },
        "expect-type": {
          "version": "1.4.0",
          "resolved": "https://registry.npmjs.org/expect-type/-/expect-type-1.4.0.tgz",
          "overridden": false
        },
        "happy-dom": {},
        "jsdom": {
          "version": "27.2.0"
        },
        "magic-string": {
          "version": "1.4.5",
          "resolved": "https://registry.npmjs.org/magic-string/-/magic-string-1.4.5.tgz",
          "overridden": false,
          "dependencies": {
            "@jridgewell/sourcemap-codec": {
              "version": "1.6.0",
              "resolved": "https://registry.npmjs.org/@jridgewell/sourcemap-codec/-/sourcemap-codec-1.6.0.tgz",
              "overridden": false
            }
          }
        },
        "obug": {
          "version": "3.0.0",
          "resolved": "https://registry.npmjs.org/obug/-/obug-3.0.0.tgz",
          "overridden": false
        },
        "picomatch": {
          "version": "4.0.7"
        },
        "std-env": {
          "version": "4.3.0",
          "resolved": "https://registry.npmjs.org/std-env/-/std-env-4.3.0.tgz",
          "overridden": false
        },
        "tinybench": {
          "version": "6.2.5",
          "resolved": "https://registry.npmjs.org/tinybench/-/tinybench-6.2.5.tgz",
          "overridden": false
        },
        "tinyexec": {
          "version": "1.5.1",
          "resolved": "https://registry.npmjs.org/tinyexec/-/tinyexec-1.5.1.tgz",
          "overridden": false
        },
        "tinyglobby": {
          "version": "0.2.17"
        },
        "vite": {
          "version": "8.4.2"
        },
        "why-is-node-running": {
          "version": "3.2.1",
          "resolved": "https://registry.npmjs.org/why-is-node-running/-/why-is-node-running-3.2.1.tgz",
          "overridden": false
        }
      }
    }
  }
}
```

#### Executáveis locais e carregamentos básicos — sem aplicação/configuração/testes frontend

**Comando local:** `frontend/node_modules/.bin/tsc --version`; retorno **0**; `0.134 s`.

```text
Version 5.9.3
```

**Comando local:** `frontend/node_modules/.bin/vite --version`; retorno **0**; `0.157 s`.

```text
vite/8.4.2 linux-x64 node-v22.18.0
```

**Comando local:** `frontend/node_modules/.bin/vitest --version`; retorno **0**; `0.045 s`.

```text
vitest/5.1.2 linux-x64 node-v22.18.0
```

**Comando local:** `frontend/node_modules/.bin/playwright --version`; retorno **0**; `0.423 s`.

```text
Version 1.66.0
```

**Carregamento local via Node, cwd frontend:** comando `node --input-type=module -e <fonte abaixo>`, sem criar arquivo de código. Apenas imports e inspeção de exports; não chama build, scans, testes, renderer ou navegador.

```javascript
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const names = ['react','react-dom/client','react-router-dom','react-is','recharts','@radix-ui/react-dialog','@radix-ui/react-select','@radix-ui/react-tooltip','lucide-react','clsx','tailwind-merge','class-variance-authority','typescript','vite','@vitejs/plugin-react','@tailwindcss/vite','vitest/node','jsdom','@testing-library/react','@testing-library/dom','@testing-library/jest-dom/matchers','@testing-library/user-event','axe-core','@playwright/test'];
const result = [];
for (const name of names) {
  try { const m = await import(name); result.push({name, status:'loaded', exports:Object.keys(m).length}); }
  catch (e) { result.push({name,status:'error',error:String(e)}); }
}
for (const name of ['@tailwindcss/oxide','lightningcss']) {
  try { const m = require(name); result.push({name,status:'native_loaded',exports:Object.keys(m)}); }
  catch (e) { result.push({name,status:'error',error:String(e)}); }
}
try { const m = await import('rolldown'); result.push({name:'rolldown',status:'native_module_loaded',exports:Object.keys(m).length}); }
catch (e) { result.push({name:'rolldown',status:'error',error:String(e)}); }
console.log(JSON.stringify(result,null,2));
if (result.some(r=>r.status==='error')) process.exitCode=1;

```

Retorno **0**, duração `1.756 s`.

```json
[
  {
    "name": "react",
    "status": "loaded",
    "exports": 47
  },
  {
    "name": "react-dom/client",
    "status": "loaded",
    "exports": 4
  },
  {
    "name": "react-router-dom",
    "status": "loaded",
    "exports": 130
  },
  {
    "name": "react-is",
    "status": "loaded",
    "exports": 27
  },
  {
    "name": "recharts",
    "status": "loaded",
    "exports": 112
  },
  {
    "name": "@radix-ui/react-dialog",
    "status": "loaded",
    "exports": 18
  },
  {
    "name": "@radix-ui/react-select",
    "status": "loaded",
    "exports": 37
  },
  {
    "name": "@radix-ui/react-tooltip",
    "status": "loaded",
    "exports": 13
  },
  {
    "name": "lucide-react",
    "status": "loaded",
    "exports": 7512
  },
  {
    "name": "clsx",
    "status": "loaded",
    "exports": 2
  },
  {
    "name": "tailwind-merge",
    "status": "loaded",
    "exports": 8
  },
  {
    "name": "class-variance-authority",
    "status": "loaded",
    "exports": 2
  },
  {
    "name": "typescript",
    "status": "loaded",
    "exports": 2245
  },
  {
    "name": "vite",
    "status": "loaded",
    "exports": 60
  },
  {
    "name": "@vitejs/plugin-react",
    "status": "loaded",
    "exports": 3
  },
  {
    "name": "@tailwindcss/vite",
    "status": "loaded",
    "exports": 1
  },
  {
    "name": "vitest/node",
    "status": "loaded",
    "exports": 57
  },
  {
    "name": "jsdom",
    "status": "loaded",
    "exports": 6
  },
  {
    "name": "@testing-library/react",
    "status": "loaded",
    "exports": 84
  },
  {
    "name": "@testing-library/dom",
    "status": "loaded",
    "exports": 80
  },
  {
    "name": "@testing-library/jest-dom/matchers",
    "status": "loaded",
    "exports": 49
  },
  {
    "name": "@testing-library/user-event",
    "status": "loaded",
    "exports": 3
  },
  {
    "name": "axe-core",
    "status": "loaded",
    "exports": 40
  },
  {
    "name": "@playwright/test",
    "status": "loaded",
    "exports": 17
  },
  {
    "name": "@tailwindcss/oxide",
    "status": "native_loaded",
    "exports": [
      "Scanner"
    ]
  },
  {
    "name": "lightningcss",
    "status": "native_loaded",
    "exports": [
      "transform",
      "transformStyleAttribute",
      "bundle",
      "bundleAsync",
      "browserslistToTargets",
      "composeVisitors",
      "Features"
    ]
  },
  {
    "name": "rolldown",
    "status": "native_module_loaded",
    "exports": 7
  }
]
```


**CP-1B.4: PASSED para o escopo limitado autorizado.** 28/28 diretas corretas; npm ls depth=0 e all aprovados; quatro CLIs locais responderam --version; 24 pontos de importação carregados e módulos nativos Tailwind Oxide/Lightning CSS/Rolldown disponíveis sem lifecycle adicional. Nenhuma necessidade de executar script adicional foi identificada nesses carregamentos. Lockfile preservado; nenhum diretório local de navegador Playwright criado. Isso não valida aplicação, build efetivo, testes frontend, layout, CSP ou automação Playwright/Chrome; permanecem reservados aos checkpoints posteriores.


### CP-1B.5 — Preservação da baseline Python antes da suíte

**Comando:** `neuropilot/bin/python -m pip check`; retorno **0**, duração `0.303 s`.

```text
No broken requirements found.
```

Stderr:

```text
WARNING: The directory '/home/felipe/.cache/pip' or its parent directory is not owned or is not writable by the current user. The cache has been disabled. Check the permissions and owner of that directory. If executing pip with sudo, you should use sudo's -H flag.
```

**Comando:** `neuropilot/bin/python -m pip list --format=json`; retorno **0**, duração `0.217 s`.

```text
[{"name": "annotated-doc", "version": "0.0.7"}, {"name": "annotated-types", "version": "0.8.0"}, {"name": "anyio", "version": "4.16.0"}, {"name": "argon2-cffi", "version": "25.1.0"}, {"name": "argon2-cffi-bindings", "version": "26.2.0"}, {"name": "arrow", "version": "1.4.0"}, {"name": "asttokens", "version": "3.0.2"}, {"name": "async-lru", "version": "2.4.0"}, {"name": "attrs", "version": "26.1.0"}, {"name": "babel", "version": "2.19.0"}, {"name": "beautifulsoup4", "version": "4.15.0"}, {"name": "bleach", "version": "6.4.0"}, {"name": "certifi", "version": "2026.11.20"}, {"name": "cffi", "version": "2.1.1"}, {"name": "charset-normalizer", "version": "3.5.3"}, {"name": "click", "version": "8.5.1"}, {"name": "comm", "version": "0.2.3"}, {"name": "contourpy", "version": "1.4.0"}, {"name": "cycler", "version": "0.12.1"}, {"name": "debugpy", "version": "1.8.22"}, {"name": "defusedxml", "version": "0.7.1"}, {"name": "evdev", "version": "2.0.0"}, {"name": "executing", "version": "2.3.0"}, {"name": "fastapi", "version": "0.167.0"}, {"name": "fastjsonschema", "version": "2.22.3"}, {"name": "fonttools", "version": "4.69.1"}, {"name": "fqdn", "version": "1.6.0"}, {"name": "h11", "version": "0.16.0"}, {"name": "httpcore", "version": "1.0.9"}, {"name": "httpx", "version": "0.29.0"}, {"name": "idna", "version": "3.21"}, {"name": "iniconfig", "version": "2.3.1"}, {"name": "ipykernel", "version": "7.4.0"}, {"name": "ipython", "version": "9.19.1"}, {"name": "ipython_pygments_lexers", "version": "1.2.0"}, {"name": "isoduration", "version": "20.11.0"}, {"name": "jedi", "version": "0.20.2"}, {"name": "Jinja2", "version": "3.1.6"}, {"name": "json5", "version": "0.17.3"}, {"name": "jsonpointer", "version": "3.12"}, {"name": "jsonschema", "version": "4.26.0"}, {"name": "jsonschema-specifications", "version": "2025.9.1"}, {"name": "jupyter_builder", "version": "1.3.1"}, {"name": "jupyter_client", "version": "8.10.0"}, {"name": "jupyter_core", "version": "5.9.1"}, {"name": "jupyter-events", "version": "0.12.1"}, {"name": "jupyter-lsp", "version": "2.3.1"}, {"name": "jupyter_server", "version": "2.21.2"}, {"name": "jupyter_server_terminals", "version": "0.5.4"}, {"name": "jupyterlab", "version": "4.6.7"}, {"name": "jupyterlab_pygments", "version": "0.3.0"}, {"name": "jupyterlab_server", "version": "2.29.0"}, {"name": "kiwisolver", "version": "1.5.1"}, {"name": "lark", "version": "1.3.1"}, {"name": "loguru", "version": "0.8.0"}, {"name": "MarkupSafe", "version": "3.0.4"}, {"name": "matplotlib", "version": "3.11.2"}, {"name": "matplotlib-inline", "version": "0.2.2"}, {"name": "mistune", "version": "3.4.0"}, {"name": "mss", "version": "10.2.0"}, {"name": "nbclient", "version": "0.11.0"}, {"name": "nbconvert", "version": "7.17.2"}, {"name": "nbformat", "version": "5.11.1"}, {"name": "nest-asyncio2", "version": "1.7.4"}, {"name": "notebook_shim", "version": "0.2.4"}, {"name": "numpy", "version": "2.5.5"}, {"name": "opencv-python", "version": "5.1.0.95"}, {"name": "opentelemetry-api", "version": "1.46.1"}, {"name": "packaging", "version": "26.4"}, {"name": "pandas", "version": "3.1.2"}, {"name": "pandocfilters", "version": "1.5.1"}, {"name": "parso", "version": "0.8.8"}, {"name": "pexpect", "version": "4.9.0"}, {"name": "pillow", "version": "13.0.0"}, {"name": "pip", "version": "26.3"}, {"name": "platformdirs", "version": "4.14.10"}, {"name": "pluggy", "version": "1.7.0"}, {"name": "prometheus_client", "version": "0.26.0"}, {"name": "prompt_toolkit", "version": "3.0.53"}, {"name": "psutil", "version": "7.2.2"}, {"name": "ptyprocess", "version": "0.7.0"}, {"name": "pure_eval", "version": "0.2.4"}, {"name": "pyarrow", "version": "26.0.1"}, {"name": "pycparser", "version": "3.12"}, {"name": "pydantic", "version": "2.14.4"}, {"name": "pydantic_core", "version": "2.50.5"}, {"name": "pygame", "version": "2.6.1"}, {"name": "Pygments", "version": "2.21.0"}, {"name": "pyparsing", "version": "3.3.3"}, {"name": "pytest", "version": "9.2.0"}, {"name": "python-dateutil", "version": "4.0.0"}, {"name": "python-json-logger", "version": "4.2.0"}, {"name": "PyYAML", "version": "6.0.4"}, {"name": "pyzmq", "version": "27.3.0"}, {"name": "referencing", "version": "0.37.0"}, {"name": "requests", "version": "2.34.2"}, {"name": "rfc3339-validator", "version": "0.1.4"}, {"name": "rfc3986-validator", "version": "0.1.1"}, {"name": "rfc3987-syntax", "version": "1.1.0"}, {"name": "rpds-py", "version": "2026.9.1"}, {"name": "Send2Trash", "version": "2.2.0"}, {"name": "setuptools", "version": "84.2.1"}, {"name": "six", "version": "1.17.0"}, {"name": "soupsieve", "version": "4.1.4"}, {"name": "stack-data", "version": "0.6.3"}, {"name": "starlette", "version": "1.10.0"}, {"name": "terminado", "version": "0.19.0"}, {"name": "tinycss2", "version": "1.5.1"}, {"name": "tornado", "version": "6.6.2"}, {"name": "tqdm", "version": "4.70.1"}, {"name": "traitlets", "version": "5.16.1"}, {"name": "typing_extensions", "version": "4.16.0"}, {"name": "typing-inspection", "version": "0.4.5"}, {"name": "tzdata", "version": "2026.6"}, {"name": "uri-template", "version": "1.3.0"}, {"name": "urllib3", "version": "2.8.0"}, {"name": "uvicorn", "version": "0.56.0"}, {"name": "wcwidth", "version": "0.9.6"}, {"name": "webcolors", "version": "25.10.0"}, {"name": "webencodings", "version": "0.6.1"}, {"name": "websocket-client", "version": "1.9.2"}, {"name": "wheel", "version": "0.48.0"}]
```

Stderr:

```text
WARNING: The directory '/home/felipe/.cache/pip' or its parent directory is not owned or is not writable by the current user. The cache has been disabled. Check the permissions and owner of that directory. If executing pip with sudo, you should use sudo's -H flag.
```

**Comando:** `git diff --check HEAD`; retorno **0**, duração `0.003 s`.

```text

```

**Comando:** `git status --short --untracked-files=all`; retorno **0**, duração `0.003 s`.

```text
 M .gitignore
?? docs/I5B_AUTHORIZATION.md
?? docs/I5B_IMPLEMENTATION_REPORT.md
?? docs/I5B_PLAN.md
?? docs/I5B_PLAN_draft.md
?? frontend/package-lock.json
?? frontend/package.json
```

**Comando:** `git rev-parse HEAD`; retorno **0**, duração `0.002 s`.

```text
c641e562f3e42ca2d0ca48f87420d1d9e6f5e274
```

**Comando:** `git diff --cached --name-only`; retorno **0**, duração `0.002 s`.

```text

```

**Preservação observada antes dos testes:** **69/70 hashes iniciais intactos**, incluindo todo código/testes Python, requisitos, versão e planos; **1 diferença autorizada esperada (.gitignore)**, prefixo original integral e somente as seis exclusões previstas. SHA-256 atual do .gitignore: `7ea25a049fbdad11dbd18e6d5bbdd523ac76a4084c1c7123057ca1404df00009`; não é declarado como hash preservado. Inventário Python idêntico aos **122 pacotes** CP-0; pip check aprovado; requisitos idênticos ao HEAD, stage vazio e diretórios históricos vazios. A subetapa só será integralmente PASSED se a suíte obrigatória também concluir com 921 aprovações.


#### B05 — Execução única da suíte Python no CP-1B

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider
```

Limites preventivos do coletor: interromper após 30 s sem nova saída ou 60 s totais; SIGINT ao próprio subprocesso e, somente se não encerrar em 5 s, kill. Uma interrupção não aprova a suíte; classificar INCOMPLETE e solicitar validação nativa do operador, sem mudar/repetir testes. A ausência de saída não identifica por si só o teste ativo ou a causa da espera.

Saída persistida progressivamente:

```text
.........................................................
```

**Duração observada:** `35.914 s`. **Retorno real do pytest:** `-9`.

**Execução B05 e CP-1B.5: INCOMPLETE.** Interrupção por 30 s sem nova saída; ação SIGINT e kill após 5 s sem término. A saída parcial acima é toda a evidência de progresso; não há aprovação de 921 testes nesta execução. Causa raiz não confirmada. Solicitar validação complementar pelo operador em terminal nativo; não repetir nem modificar código/testes.

O coletor retorna 0 após persistir as evidências; isso não substitui o código real de pytest registrado acima.

### CP-1B — Veredito por subetapa e encerramento consolidado

| Subetapa | Veredito | Evidência / limite |
| --- | --- | --- |
| CP-1B.0 — pré-instalação | **PASSED** | Main/HEAD/versão/runtimes, stage vazio, 70 hashes e 122 pacotes conferidos antes da resolução |
| CP-1B.1 — resolução, B01/B02 | **PASSED** | 28 pins aprovados, 256 entradas de pacotes no lock, engines/peers conferidos, origens/SRI aplicáveis verificados; bundled explicitamente diferenciadas |
| CP-1B.2 — auditoria B03 | **PASSED** | Serviço disponível, retorno 0, zero info/low/moderate/high/critical reportados; nenhum audit fix |
| CP-1B.3 — instalação B04 | **PASSED** | npm ci retorno 0, 216 pacotes adicionados em aproximadamente 10 s, scripts bloqueados e sem download de navegador |
| CP-1B.4 — validação básica local | **PASSED** | 28/28 diretas idênticas, npm ls aprovado, lock preservado, CLIs/imports/nativos disponíveis sem script adicional; não valida build/testes frontend/Playwright |
| CP-1B.5 — baseline Python e B05 | **INCOMPLETE** | Inventário/requisitos/código/testes preservados e pip check aprovado; execução obrigatória da suíte não concluiu |
| **CP-1B consolidado** | **INCOMPLETE** | Falta validação complementar dos 921 testes nesta rodada; não declarar aprovação integral |

**B05 observado:** uma execução da suíte, 57 pontos de aprovação e nenhum resumo final. Interrupção após 30 s sem nova saída; SIGINT sem término em 5 s, seguido de kill. **35.914 s**, retorno real do pytest **-9**. A saída -q não identificou o teste ativo; não se afirma como observado que era test_health. O coletor retornou 0 por persistir a evidência, sem aprovar o pytest. A causa raiz permanece **não confirmada**, sem atribuição conclusiva a sandbox, asyncio ou AnyIO. Nenhuma asserção/teste/código foi modificado e nenhuma reexecução ocorreu.

**Solicitação ao operador:** realizar validação complementar da suíte no terminal nativo, na mesma baseline, e fornecer saída, duração e retorno. A aprovação anterior do CP-0 não é convertida em resultado desta execução. Comando sugerido para execução humana, com limite explícito (NÃO executado pelo agente como nova tentativa):

```bash
timeout 120s env PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider
```

**Recomendação:** não abrir CP-2 enquanto CP-1B estiver INCOMPLETE. Aguardar a validação complementar e decisão humana sobre o encerramento, seguida de autorização específica para CP-2. Nenhum CP-2/CP-3/CP-4/CP-5/I6 foi iniciado.


#### Integridade e estado final observados

- **Diretas:** 12 de produção + 16 de desenvolvimento aprovadas e instaladas exatamente; matriz aprovada versus instalada persistida acima. Não foram atualizadas/substituídas/adicionadas diretas.
- **Resolução versus instalação:** 257 entradas incluindo raiz, 256 de pacotes (28 diretas + 228 transitivas); 47 opcionais, 40 com restrições de plataforma. 34 caminhos não instalados; 222 manifestos de caminhos do lock presentes, incluindo 6 bundled; npm ci informou 216 adicionados. Não confundir contadores. Conteúdo integral de npm ls e inventário por caminho estão registrados.
- **Lockfile:** SHA-256 **`b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a`**, inalterado após npm ci e verificações. Package.json permanece byte a byte igual ao bloco CP-1A aprovado. 250 tarballs HTTPS registry.npmjs.org com SRI SHA-512; 6 entradas bundled vinculadas ao tarball pai, sem origem independente inesperada. Integridade não é garantia absoluta de autenticidade/segurança.
- **Auditoria:** retorno 0, nenhuma vulnerabilidade reportada no momento; não é garantia de ausência de falhas. whatwg-encoding@3.1.1 é a única depreciação encontrada e foi registrada sem substituição não aprovada.
- **Lifecycle:** todos bloqueados por --ignore-scripts. Lock identificou fsevents@2.3.3 opcional Darwin, não instalado; 55 manifestos instalados contêm scripts de lifecycle/publicação identificáveis, listados acima, nenhum habilitado. Carregamentos básicos não exigiram script adicional e não houve rebuild.
- **Python:** 122 pacotes de nomes/versões idênticos ao CP-0 após a suíte interrompida; `pip check` retorno 0, `No broken requirements found.`. Requisitos idênticos ao HEAD; código/testes/versionamento intactos.
- **Hashes:** **69/70 preservados**; **.gitignore é 1 diferença autorizada esperada**, com prefixo original integral e seis exclusões adicionais, não apresentado como hash preservado. Hash atual: `7ea25a049fbdad11dbd18e6d5bbdd523ac76a4084c1c7123057ca1404df00009`. Prefixos históricos da autorização e relatório conferidos por tamanho/SHA-256 registrados na abertura CP-1B.
- **Arquivos intencionais criados:** frontend/package.json, frontend/package-lock.json e frontend/node_modules/ (artefato local ignorado). **Modificados:** .gitignore e os dois documentos de autorização/relatório do I5b. Os dois planos não rastreados já existiam e permanecem intactos. Nenhuma aplicação, página, componente, fixture ou configuração de build criada.
- **Git:** main, HEAD `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`, versão 0.5.0, stage vazio; git diff --check e git diff --check HEAD retorno 0. Nenhum commit/fetch/pull/push. Os seis padrões de artefatos frontend foram conferidos com caminhos fictícios; package.json/lockfile são elegíveis ao Git, sem stage.
- **Limitações operacionais:** resolução inicial falhou EAI_AGAIN; acesso apropriado foi solicitado para o registro aprovado e a repetição funcionou. O verificador B02 inicial marcou conservadoramente as seis bundled como ausência de origem; a classificação correta foi documentada sem modificar lock/dependências. Pip avisou cache não gravável, mas pip check passou. Nenhum script ou alteração ambiental foi usado para contornar as limitações.
- **Escopo:** nenhum dado privado, gravação, sensor, captura, FFmpeg/FFprobe, análise adicional, treinamento, controle ou navegação. `experimental_evaluation = not_evaluated` preservado. Playwright/Chrome, build e testes frontend efetivos permanecem não executados.

**git status --short --untracked-files=all observado ao final:**

```text
 M .gitignore
?? docs/I5B_AUTHORIZATION.md
?? docs/I5B_IMPLEMENTATION_REPORT.md
?? docs/I5B_PLAN.md
?? docs/I5B_PLAN_draft.md
?? frontend/package-lock.json
?? frontend/package.json
```

**Conferência das exclusões (somente caminhos fictícios, sem criar esses artefatos):**

```text
.gitignore:80:/frontend/node_modules/	frontend/node_modules/react/package.json
.gitignore:81:/frontend/dist/	frontend/dist/ficticio.js
.gitignore:82:/frontend/.vite/	frontend/.vite/ficticio
.gitignore:83:/frontend/coverage/	frontend/coverage/ficticio
.gitignore:84:/frontend/playwright-report/	frontend/playwright-report/ficticio
.gitignore:85:/frontend/test-results/	frontend/test-results/ficticio
```


**Higiene documental final:** 9 destinos de links relativos existentes nos dois registros; arquivos versionáveis alterados/criados sem espaços/tabs finais, CRLF ou ausência de quebra final. Nenhuma verificação obrigatória pendente foi promovida a PASSED.


## CP-1B — Evidências complementares do operador e encerramento documental

**Data:** 2026-12-11. **Autorização humana desta etapa:** exclusivamente acrescentar as evidências complementares a este relatório e encerrar documentalmente o CP-1B, preservando integralmente os registros anteriores e todos os demais arquivos. Não reexecutar pytest, npm install, npm ci ou npm audit. CP-2 permanece não autorizado.

### Evidências fornecidas pelo operador humano

**Origem:** execução no terminal nativo do Ubuntu, informada por Felipe Sembay; os comandos abaixo **não foram executados ou reproduzidos pelo Codex nesta consolidação**.

| Verificação do operador | Resultado fornecido | Retorno fornecido |
| --- | --- | --- |
| Suíte Python completa | **921 passed in 8.82s** | **0** |
| `npm --prefix frontend ls --depth=0` | **28/28 dependências diretas instaladas nas versões aprovadas no CP-1A** | **0** |
| SHA-256 de `frontend/package-lock.json` | `b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a`, idêntico ao registrado após npm ci | Não informado separadamente |
| `git diff --check HEAD` | Sem saída | Não informado separadamente |
| HEAD | `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274` | Não informado separadamente |

**Comando exato da suíte fornecido pelo operador:**

```bash
timeout 120s env PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider
```

**Estado Git fornecido pelo operador:**

```text
 M .gitignore
?? docs/I5B_AUTHORIZATION.md
?? docs/I5B_IMPLEMENTATION_REPORT.md
?? docs/I5B_PLAN.md
?? docs/I5B_PLAN_draft.md
?? frontend/
```

Esses resultados complementam as verificações originais de resolução, auditoria, instalação e integridade observadas pelo Codex, preservadas nas seções anteriores. Não se apresentam resultados do operador como execução do agente.

### Decisão arquitetural expressa do operador

| Categoria / subetapa | Veredito consolidado | Alcance da decisão |
| --- | --- | --- |
| Execução original do pytest pelo Codex | **INCOMPLETE** | Permanece exatamente como registrada: saída parcial, interrupção e código -9; não convertida em aprovação |
| Validação complementar do operador | **PASSED** | Suíte completa com 921 aprovações em 8.82s e retorno 0; demais evidências complementares acima |
| CP-1B.0 — pré-instalação | **PASSED** | Evidências originais preservadas |
| CP-1B.1 — resolução e B01/B02 | **PASSED** | Evidências originais preservadas |
| CP-1B.2 — auditoria B03 | **PASSED** | Evidências originais preservadas; não repetida nesta consolidação |
| CP-1B.3 — instalação B04 | **PASSED** | Evidências originais preservadas; não repetida nesta consolidação |
| CP-1B.4 — validação básica | **PASSED** | Evidências originais preservadas e npm ls complementar do operador |
| **CP-1B.5 consolidado** | **PASSED** | Preservação da baseline já verificada e suíte complementar aprovada pelo operador |
| **CP-1B consolidado** | **PASSED** | Encerramento documental aprovado pelo operador; **B01–B05 atendidos** |

**CP-1B encerrado documentalmente como PASSED por decisão humana.** A causa raiz da interrupção do Codex permanece **não confirmada**, sem atribuição conclusiva ao sandbox, asyncio, AnyIO ou outro componente. **Nenhuma correção adicional necessária**, conforme decisão do operador, e nenhuma correção de código, teste, dependência ou ambiente foi realizada nesta consolidação.

Todos os bytes e evidências das seções anteriores, incluindo o veredito INCOMPLETE então vigente e a solicitação de validação complementar, permanecem como histórico integral. Esta seção posterior registra o novo veredito consolidado; não reescreve o resultado original do agente.

### Recomendação para checkpoints futuros e gate humano

**Recomendação:** quando o executor for o Codex, planejar a execução da suíte Python completa pelo operador no terminal nativo, com resultados, comando, duração e retorno persistidos e sua origem explicitamente identificada. Isso considera o histórico observado de execuções incompletas sem presumir causa confirmada. **A recomendação não altera automaticamente autorizações futuras, requisitos de validação, critérios de aceitação ou a necessidade de decisão humana em cada checkpoint.** Não constitui dispensa geral de testes nem autorização permanente para execução fora do ambiente do agente.

**CP-2 continua não autorizado.** O encerramento PASSED do CP-1B satisfaz o checkpoint anterior, mas não autoriza abrir CP-2 ou posteriores. Aguardar autorização humana específica. Build efetivo, testes frontend, integração estática e Playwright/Chrome continuam reservados aos checkpoints apropriados; a disponibilidade dos executáveis e os carregamentos básicos anteriores não são comprovação integral dessas funcionalidades.

Nenhum pytest, instalação, auditoria npm, script, browser ou etapa de implementação foi executado nesta consolidação. Package.json, lockfile, dependências instaladas, código, testes, planejamentos, autorização e configurações preservados; sem nova alteração ao .gitignore. Versão permanece **0.5.0**, HEAD **c641e562f3e42ca2d0ca48f87420d1d9e6f5e274** e **experimental_evaluation = not_evaluated**. Nenhum dado privado ou gravação real acessado; nenhum stage, commit, fetch, pull ou push.

### Conferência documental desta consolidação — observado pelo Codex

- Somente este relatório recebeu acréscimos; seu prefixo histórico de **338630 bytes** permanece integral, SHA-256 `34a78dea76d50a131d1099b7ef2ec3f31adaae6c7726014b213fd1c65098b241`.
- Os **70 arquivos da lista protegida, em seu estado inicial deste encerramento**, permaneceram idênticos; isso inclui o .gitignore com a alteração já autorizada no CP-1B, sem nova edição. A distinção histórica de 69 hashes CP-0 preservados + 1 diferença autorizada continua válida.
- Autorização, package.json, lockfile e **222 manifestos instalados correspondentes ao lockfile** conferidos por SHA-256 antes/depois, sem alterações nesta consolidação. Nenhum comando npm executado. Lockfile mantém SHA-256 `b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a`.
- `git diff --check HEAD`: retorno 0, sem saída; HEAD e versão preservados; stage vazio. Git mantém as mesmas entradas esperadas, com frontend/package.json e frontend/package-lock.json detalhados ao usar --untracked-files=all, equivalentes à apresentação agregada frontend/ informada pelo operador.
- Nenhum teste foi executado pelo agente; os resultados pytest e npm ls complementares registrados nesta seção são fornecidos pelo operador.


## CP-2 — Abertura antes de qualquer alteração de código (2026-12-11)

**Executor:** Claude Code. **Autorização vigente:** exclusivamente CP-2, acrescentada a [I5B_AUTHORIZATION.md](I5B_AUTHORIZATION.md) antes desta abertura. CP-3, CP-4, CP-5, AUDIT, CLOSE e I6 permanecem não autorizados.

**Fontes lidas:** AGENTS.md, plano definitivo integral, autorização, abertura e encerramento do CP-1B, `dashboard_api.py`, `dashboard_server.py`, `cli.py`, testes do dashboard e a observação de CSP de [I5A_FINAL_AUDIT.md](I5A_FINAL_AUDIT.md). Nenhum conflito entre a autorização e o plano. O estado descrito em AGENTS.md é anterior ao I5b; sua reconciliação pertence ao CLOSE (`D-I5B-08`).

### CP-2.0 — Baseline observada pelo agente

| Verificação | Resultado |
| --- | --- |
| `git branch --show-current` / `git rev-parse HEAD` | `main` / `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274` |
| `git status --short --untracked-files=all` | `.gitignore` modificado (CP-1B); não rastreados: quatro documentos I5b, `frontend/package.json`, `frontend/package-lock.json` |
| Stage; `git diff --check`; `git diff --check HEAD` | vazio; retorno 0; retorno 0 |
| `__version__`; Python; Node.js; npm | `0.5.0`; `3.12.3`; `22.18.0`; `10.9.3` |
| SHA-256 de `frontend/package-lock.json` | `b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a` (igual ao aprovado) |
| `pip check`; `pip list --format=json` | sem conflitos; 122 pacotes (SHA-256 da saída `59f9cac096c66ebe7bdb44251442968aa4ab6a5564c4ecfdb4c56423eceee9d2`) |
| 70 hashes do CP-0 | 69 iguais; única diferença `.gitignore`, autorizada no CP-1B |
| `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider` | **`921 passed in 8.69s`**, retorno 0 (executado com `timeout 120s`) |

**Prefixos históricos a preservar:** autorização, 14153 bytes, SHA-256 `3372d5f876c0d4153072b6c8f6564c07dfef427a229f1c731620abc4c7fb16b0`; relatório, 345369 bytes, SHA-256 `4f61f22ddc264d6f376e8b75c898faa35e08b237604469919c30956be57465b7`.

**Módulos autorizados, antes da alteração:** `dashboard_api.py` `6cc3f9669e25bec6b19676b3e368758937f44e62b24a21ae1c20cf0b130df762`; `dashboard_server.py` `dc4a204ad3dc6bbdbf34b750c48f1c360aea64c44c2d00e5d76f27f5b4a914c2`; `cli.py` `40e70b919b5e472a0e97b1dd6895706c1feff6a914b5883b1c8c4a53da446209`.

#### Arquivos protegidos — snapshot SHA-256 do CP-2 (todos os arquivos elegíveis ao Git, exceto os cinco modificáveis)

| Arquivo | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11e6bbac19b16a75b7ea407b3f3f0dd5545acc21626496220f477cbd76126ada` |
| `configs/i1.example.json` | `7937954af55aff6a0593f9515055b9bc8babbd8736c025accf3cb1a6190fbcca` |
| `docs/ARCHITECTURE.md` | `9d7b47a8edb73ecb78f359d5747394a4c4c8ce63f9ac4c3fce7bad7177e7d8f5` |
| `docs/DEVELOPMENT_LOG.md` | `9d3894d10ba36c0fafcc2f8132773534d757f7371b35ae37eb32b5bb18f30355` |
| `docs/I1_REVIEW_FIXES.md` | `ee2b9211a97824ffd6eeb3ad9a7d1c83959cac896e50cf93a735c1a1a46143f8` |
| `docs/I2_REVIEW_FIXES.md` | `633ada0fd390f434f0a81ed73cd1d6e744a728423efe9f25b73da4b4bf6485e0` |
| `docs/I3_REVIEW_FIXES.md` | `0bb7743a5ee7c58a77c145990e1e273629dbe86bfb1491f356f00274077f1f56` |
| `docs/I4A_AUDIT.md` | `a5a05a5f36db8acf16ba1ec855a24506adbf4eb5b154b9e8a17f949dd0ddda31` |
| `docs/I4A_FINAL_AUDIT.md` | `a40c989b2e5e243dc97a94ef59a5b84b321fe1f9a8adaa0bb64716357891f994` |
| `docs/I4A_REVIEW_FIXES.md` | `d8053003f1589acb12983f645764e564a5e79ac110298a61184c6dea91251745` |
| `docs/I4B_AUDIT.md` | `23041a6942c9ffcaad54c94f9af671e6e32251e15ae446ace75ba3396488c0ed` |
| `docs/I4B_AUTHORIZATION.md` | `fc9329dc8dd74d405e9d791ee14991180063029fb537266379ff0c64b23ac060` |
| `docs/I4B_FINAL_AUDIT.md` | `8db294a1248b3ba5469beda6fb367b586ff0be4e8aaff8abb5644db515132a0c` |
| `docs/I4B_IMPLEMENTATION_REPORT.md` | `b6b26aa26c7d2963ddbbed31d6e0c282d4efebf13546f0c1d39d628ca9eb45b2` |
| `docs/I4B_PLAN_draft.md` | `3f2f0c718ee9b07868e71f12663aa5d416d857aedc9636b925e6c5db03c735fd` |
| `docs/I4B_PLAN.md` | `817ae9937a379fccf431250a54b9135c83d381528af44dfb01b7e9dda85674c9` |
| `docs/I4B_REVIEW_FIXES.md` | `af358e5fcadd0329e2fd4424d47e257bb6ee5cb8568a73ff94f2338f26c68a02` |
| `docs/I5A_AUDIT.md` | `dc39195c080b70c550b63b185246ee28fee8fe5681b49f18c435d1ada5c038a1` |
| `docs/I5A_FINAL_AUDIT.md` | `12938d0cedaecc5f9f6086af9ea8dcafdbbf4e0ddaf56cb43a689678fbc1fbb5` |
| `docs/I5A_HARDENING_AUTHORIZATION.md` | `7daa9675c4337d44dcf5e7c524e969030f825970aab3df17d220feae01d48e68` |
| `docs/I5A_IMPLEMENTATION_REPORT.md` | `dcebc0d999f5620fae8ed8479ea87777aa5bc1ae28fddf9965c6976691018843` |
| `docs/I5A_REVIEW_FIXES.md` | `b138a54f3adaecdd6fee6398ce12b34b0baeea7d967cc755e4c644e143056dae` |
| `docs/I5_AUTHORIZATION.md` | `ae846108b45cffc77f19e6101c18d86476521a38a31323c63ecd83e5c4fa3519` |
| `docs/I5B_PLAN_draft.md` | `7784911b562f31a8d9ccf73e4ddffa697dabab016f5b436a9b8bab3f8b7247c8` |
| `docs/I5B_PLAN.md` | `d37ed0f72d99e6dab91f95bca04386e345483591cd5c7d6578de5adc5e0712df` |
| `docs/I5_PLAN_draft.md` | `5feda02b574fe2b23c2522e336db8191ef0020fec1299150409e06ba92f055f6` |
| `docs/I5_PLAN.md` | `b0cc6807b7860f902becc0d7d4e5a7992972c215f1bfa805b2926053b3498c03` |
| `docs/REQUIREMENTS.md` | `d5caab2c74ded2813b5e48d6ff2284cc4952b2d206d667749d1381c315429023` |
| `frontend/package.json` | `a1f13b6bbde211f163c3bb44232e5a6cb52953e3b560525ec8ddf43b84ab826a` |
| `frontend/package-lock.json` | `b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a` |
| `.gitignore` | `7ea25a049fbdad11dbd18e6d5bbdd523ac76a4084c1c7123057ca1404df00009` |
| `pytest.ini` | `881ca64cdd6e0b0506824123f6a40f760705a7deb77df4c455253dfab25ccb71` |
| `README.md` | `d7823184995f807be844d285076e8aca4f0539d4dc3e2ef5b54316f96e439f88` |
| `requirements-dashboard.txt` | `562538142fa0c4a79f64cd42568a1a6aa0dc8c3cb2f6bf3217ffa9de66812329` |
| `requirements.txt` | `e80abf64f95c89a7c2835209d5f009ccf752aed5eca9d8d8a6573e14c4bd0688` |
| `ROADMAP.md` | `5ba7844363cec340c081db1ba4d5a88f56d2cf93462f184a9834b1aacba9bea0` |
| `scripts/i4a_synthetic_validation.py` | `411ae3768422bd57b5e0bd4c670727e0b1582eebf9cee80838c6413b940dd047` |
| `src/neuropilot_local/config.py` | `1b30570cc9956d641fdaf80d32b5f74a80e533125ffb247fd86faecdaa899818` |
| `src/neuropilot_local/dashboard_schemas.py` | `1fb199a5949138c65c47379246b015dd3cfcbed416911f9f32fc32367e10e5b5` |
| `src/neuropilot_local/dashboard_service.py` | `ad197c218d49bbdfbc72c21402b47303a7501fed583d9fbf31b982641cbd9e78` |
| `src/neuropilot_local/errors.py` | `d73e37674ed2a8503f13eb0fa2aadc2efdc900310cf31f77a3f9eae5a5ed0584` |
| `src/neuropilot_local/__init__.py` | `be38ad2e9783a1aa6802917e998866f0055996e1517f4e96584b9d943ad0baad` |
| `src/neuropilot_local/json_io.py` | `77d14313db43da73378d4a1be640a911f5b248f461ccb7d4d72c6e263e3e9b5e` |
| `src/neuropilot_local/__main__.py` | `11bb7ba347b5205feee038321cacf4c06b35a05127cf4ebd766f290b4d4a9706` |
| `src/neuropilot_local/manifest.py` | `1f567fbd833ac9bb79c18b3aa61b7874d679755e118c2189cb1900fa9b7dd094` |
| `src/neuropilot_local/paths.py` | `8a59ecf8e7aaa579a36a8781e4426551a2de6d99db08ed5bdc018ddce38d6954` |
| `src/neuropilot_local/quality.py` | `e0bb32254bb5e8d396c38732fd2a69cc6bed7fd6a76e007f3a357b508ef364ed` |
| `src/neuropilot_local/recorder.py` | `1e6486443e8f6a7afbeff21724f11cd4be929a0faa41ca9de169aa035d6e1c12` |
| `src/neuropilot_local/report.py` | `0b58b5b385030a1366735bd1576096ceb7148263610c22b2760db82426679599` |
| `src/neuropilot_local/resources.py` | `321a1ba5726d32d0770149e0d19049be2efe7702ea7e0c9d769d5c9df466505a` |
| `src/neuropilot_local/session.py` | `6cf34661ace1088b64f47d34fbcd2fe8237f4f14c22d8fe908c6d29df5ad7be3` |
| `src/neuropilot_local/storage.py` | `8f6cf8bf0776a08c5758c802a53b5abb5ae73421ae07f0f6de59611576ffa675` |
| `tests/conftest.py` | `900f77e427daf93d7ff40fef844d7bd6cc6413440fd8535fb6e4480bbc34545f` |
| `tests/test_cli.py` | `cff1905f3b8ea91584ba362897ca4423d30d8450ca2772f2080348f7dee41916` |
| `tests/test_config.py` | `063f5f31da9824bf590813c3d905d1e178ea243d0fa853937302080f19397ad4` |
| `tests/test_dashboard_api.py` | `ca4b78b39f0366313abacbf34f9e0cfe533abb24bf5cef3959d1ad9378f0fd4b` |
| `tests/test_dashboard_cli.py` | `7f2ece8722fa10390ab9eee670940d3547e09e971ede48f8316d329563939625` |
| `tests/test_dashboard_hardening.py` | `0b241258fb63006c2aeae25244ec37d8d6953b4ec8e1673335e11d04d7886301` |
| `tests/test_dashboard_service.py` | `7534cbcf485eb88d165c4f9a41e2fc68f71b89d40e2333094888a2019406ac91` |
| `tests/test_hardening.py` | `b751b7bd6798da45cad304d87f0afa719765781c8bba4d109565ab151c24916f` |
| `tests/test_monitoring_lifecycle.py` | `3890ca665ddc4e043b36cafe170b78d8a43d86b552315ed8806d8748f28134b9` |
| `tests/test_quality_hardening.py` | `fa42c446e764d49574527e895289c69cdffca02139f9121753aef2d43398dbb9` |
| `tests/test_quality.py` | `5e87bee5c0dcb143920db7e86a7ebd7963fe506c95dcde19895dae1976d26902` |
| `tests/test_r01.py` | `3320dc3f4d4a300f5e7f25c311249f54b49504a17dabd5656197cf0c7b8c7856` |
| `tests/test_recording.py` | `538e9d971f590d07e1ac16ad756f599e5924898b201b89a9f73e7366d9fcf29f` |
| `tests/test_report_hardening.py` | `ff4e2227c1aec9062ab53e8ed97d0b687d7852c4b494321832cf15191d8c2679` |
| `tests/test_report.py` | `04257e4d0d72ca8ba607c0d7eb369fb8f7d34043c496f3c90d6e94ce6a9420bf` |
| `tests/test_resources.py` | `4b59ff02f488ac87c555497961d8a2960f5840c5c763f4c0497278d3ecaff0f3` |
| `tests/test_storage.py` | `8a5d5dd9340cceede06dd2b465ec33579576e9ea98f247cee7e3c4a46445e0ff` |

### CP-2.1 — RED (antes de qualquer alteração de código)

Criado `tests/test_dashboard_static.py` com fixtures sintéticas genéricas (um `index.html` escrito à mão e arquivos mínimos em `assets/`, em `tmp_path`). As três CSPs esperadas foram transcritas da seção 9.1 do plano.

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider tests/test_dashboard_static.py
```

| Passada | Resultado | Natureza |
| --- | --- | --- |
| 1 — código original | `20 failed, 13 passed, 78 errors in 1.75s` (111 casos) | Todas as falhas/erros por interface inexistente: `static_dir` não aceito por `create_app` e `validate_server_config`, ausente em `ServerConfig`, e `--static-dir` desconhecido na CLI |
| 2 — cópia no diretório temporário com esqueleto que aceita e ignora os parâmetros (`-o pythonpath=<cópia>`; o repositório não foi alterado) | `40 failed, 71 passed in 2.14s` | Falhas de comportamento: rotas da interface e assets não servidos, diretórios inválidos aceitos, CSPs por rota ausentes, CLI sem validação nem redação do diretório |

Os casos aprovados antes da implementação são guardas (comportamento do I5a sem `static_dir`) e, na passada 2, recusas trivialmente verdadeiras enquanto nada é servido. Eles não são evidência da funcionalidade.

### CP-2.2 — GREEN

- `dashboard_api.py`: `create_app(..., static_dir=None)`; `validate_static_dir`; rotas da interface em allowlist; `/assets/{asset_path}` confinado; CSP por rota; leitura limitada.
- `dashboard_server.py`: `ServerConfig.static_dir` opcional, validado em `validate_server_config` e repassado; o socket é fechado se a montagem da aplicação falhar.
- `cli.py`: `--static-dir` opcional, sem padrão; o diretório também é redigido das mensagens de erro.

Resultado: `111 passed in 2.03s`; suíte completa `1032 passed in 10.34s`.

### CP-2.3 — REFACTOR

- Revisão encontrou um defeito: `/files//`, `/integrity//` e `/sessions/{id}//` respondiam `307` (redirecionamento do roteador) em vez de `404`. Testes acrescentados e confirmados em falha (`assert 307 == 404`) antes da correção. A lista de grafias com barra final foi substituída por rotas `404` abaixo de cada prefixo da interface, sem curinga global. A quarta falha dessa passada (`//`) era artefato do cliente HTTP, que lê `//` como URL sem esquema; o caminho real já respondia `404` e passou a ser testado diretamente via ASGI.
- Mensagem de `404` unificada em uma função; porta efetiva atribuída uma única vez em `DashboardServer`; quebras de linha.
- Suíte completa três vezes: `1037 passed` em cada (`10.41s`, `10.59s`, `10.44s`).

### CP-2.4 — Validação final (observado diretamente pelo agente)

| Verificação | Resultado |
| --- | --- |
| Novos testes (`tests/test_dashboard_static.py`) | **`116 passed in 2.25s`** |
| 921 anteriores (`--ignore=tests/test_dashboard_static.py`) | **`921 passed in 8.73s`** |
| Suíte completa (`-W error -p no:cacheprovider`) | **`1037 passed in 10.54s`** |
| `sha256sum -c` dos 69 arquivos protegidos | todos iguais, incluindo testes anteriores, módulos protegidos, requisitos, planos, `.gitignore` e frontend |
| `frontend/package-lock.json` | `b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a` |
| `frontend/package.json` | `a1f13b6bbde211f163c3bb44232e5a6cb52953e3b560525ec8ddf43b84ab826a` (inalterado) |
| Manifestos `package.json` em `node_modules/` | 240 hashes idênticos antes e depois |
| `pip check`; inventário Python | sem conflitos; 122 pacotes, saída idêntica byte a byte |
| `git diff --check HEAD`; `git diff --check` | retorno 0; retorno 0 |
| HEAD; stage; `__version__` | `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`; vazio; `0.5.0` |
| `src/controller/`, `src/dataset/` | vazios |

Hashes finais: `dashboard_api.py` `d090e30e3c4d68460a24a227fae8e83ee8835538a5d35b5fe4c4652f6fe622bf`; `dashboard_server.py` `f06960c8bf9dd92042233e35db743b3c6e942e78bf97b7f08c464e188e49a606`; `cli.py` `8a62420e4a109cbe7f1d3e75a49f6d816a253e2564582277f60112f59d70ff22`; `test_dashboard_static.py` `20f1f472552eee5ad2139b3f8c39b802f504f19a0a534ddbf3719d5b67b9cedf`.

Nenhum comando npm de instalação, auditoria ou rebuild, nenhum navegador e nenhum build foram executados. Nenhuma execução do pytest precisou ser interrompida nesta rodada.

### CP-2.5 — Decisões técnicas

1. **CSP por rota com allowlist no middleware:** a rota pede a política pelo cabeçalho e o middleware aceita somente as duas políticas conhecidas (interface e mídia); qualquer outro valor recebe a política estrita. Validação de `Host`, `Origin`, `Sec-Fetch-Site`, métodos, WebSocket e CORS não mudou.
2. **CSP de mídia (`media-src 'self'`) somente com `static_dir`:** concilia a tabela 9.1 com a exigência de comportamento idêntico ao I5a sem o diretório. Erros de mídia mantêm a política estrita.
3. **Confinamento por abertura componente a componente** (`openat` com `O_NOFOLLOW`, `O_NONBLOCK`, `S_ISREG`), após `reject_symlinks`. Substitui o `resolved.is_relative_to(root)` citado na seção 9.2: nenhum caminho é resolvido, e segmentos vazios, ocultos, `.` e `..` são recusados antes da abertura.
4. **Recusas de arquivo estático são `404 not_found`**, sem revelar se o arquivo existe; excesso do limite de 16 MiB (aplicado também a `index.html`) é `500 response_too_large`. Nenhum código de erro novo (schemas protegidos).
5. Assets: extensões `.js`, `.css`, `.svg`, `.png`, `.woff2`, `.ico` em minúsculas; até 8 níveis dentro de `assets/`.
6. Arquivos estáticos são lidos a cada requisição, sem cache (`no-store`, `D-I5B-07`).

### CP-2.6 — Desvios, limitações e débitos técnicos

- **Desvios do escopo:** nenhum. Único ponto de mecanismo diferente do texto do plano: decisão 3 acima, para conferência.
- **CSP não validada em navegador real**; build React, acessibilidade e Playwright **não** validados (CP-3 a CP-5). `style-src 'self'` pode bloquear estilos inline de Radix/Recharts; decisão reservada ao CP-5 (`D-I5B-03`).
- Na raiz do diretório estático só `index.html` é servido: arquivos de `public/` copiados para a raiz do build (por exemplo `favicon.ico`) respondem `404`; o CP-3 deve mantê-los sob `assets/`. Outros tipos (`.map`, `.json`, `.woff`, `.webp`) também não são servidos.
- Rotas da API com barra final continuam respondendo `307`, como no I5a.
- Não se verifica sobreposição entre o diretório estático e a raiz de sessões; links físicos dentro de `assets/` seriam servidos (exigem escrita local prévia). Resta a janela entre a checagem dos ancestrais e a abertura.
- A página mínima sem `--static-dir` continua dizendo que a interface ainda não foi implementada (preservada de propósito).
- README e demais documentos vigentes não mencionam `--static-dir`; reconciliação pertence ao CLOSE.

### CP-2.7 — Veredito e gate humano

**CP-2: PASSED** (verificações do agente; não é parecer de auditoria independente).

Arquivos criados: `tests/test_dashboard_static.py`. Modificados: `dashboard_api.py`, `dashboard_server.py`, `cli.py`, `docs/I5B_AUTHORIZATION.md`, `docs/I5B_IMPLEMENTATION_REPORT.md`. Nenhum stage, commit, fetch, pull ou push. Nenhum dado privado, gravação, sensor, captura ou FFmpeg/FFprobe. `experimental_evaluation = not_evaluated` preservado.

**Recomendação:** o CP-2 não deixa bloqueio para o CP-3. No CP-3, gerar o build com base `/` e saídas em `assets/`, sem scripts inline, e conferir same-origin com `dashboard --root <raiz sintética> --static-dir frontend/dist`. **CP-3 permanece não autorizado**; aguardar autorização humana específica.


## CP-2 — Esclarecimentos técnicos e encerramento arquitetural (2026-12-11)

**Autorização desta etapa:** exclusivamente acrescentar a este relatório os esclarecimentos, as decisões do operador e o encerramento. Sem novos testes, sem alterações de código, planejamento, dependências ou configurações, sem hardening, sem CP-3 e sem operações de versionamento. **Prefixo histórico preservado:** 362449 bytes, SHA-256 `4da3cf67070255e3b53fedfd52abe15cc1c17c24c563b8df9a468602379456ca`.

Os esclarecimentos abaixo consolidam a resposta dada ao operador em etapa somente de leitura. Distinguem fatos observados no código de inferências; nenhum dos cenários de limitação foi testado ou experimentado, e nenhum arquivo privado ou gravação real foi usado.

### CP2-01 — Abertura por descritores com `O_NOFOLLOW`

**Fatos observados:**

- [`validate_static_dir`](../src/neuropilot_local/dashboard_api.py#L93-L103): na inicialização aplica `normalize_root`, `reject_symlinks` e exige `index.html` regular.
- [`_read_static`](../src/neuropilot_local/dashboard_api.py#L110-L133): a cada requisição aplica `reject_symlinks` ao diretório, abre-o e abre cada componente relativo ao descritor anterior (`dir_fd`) com `O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK`; exige `S_ISREG` e lê até o limite.
- [Rota de assets](../src/neuropilot_local/dashboard_api.py#L344-L349): valida extensão, profundidade e cada segmento antes da abertura; segmentos vazios, ocultos, `.` e `..` são recusados.

**Justificativa (raciocínio de projeto, não medido):** `resolve()` seguido de `is_relative_to` segue links, confere o resultado e depois abre por caminho, permitindo troca entre a conferência e a abertura; também aceitaria um link apontando para dentro da raiz, quando o requisito é recusar links.

**Correspondência com a [seção 9.2 do plano](I5B_PLAN.md#L234):** `normalize_root`, `reject_symlinks`, `O_NOFOLLOW | O_NONBLOCK`, `S_ISREG` e a recusa sanitizada (sempre `404`) estão implementados. `resolved.is_relative_to(root)` **não** foi implementado literalmente; foi substituído pela abertura por descritores. A avaliação de proteção equivalente ou mais forte é inferência do implementador.

**Testes do CP-2 que sustentam o comportamento** ([test_dashboard_static.py](../tests/test_dashboard_static.py)): travessia literal e codificada (linhas 225–243); links simbólicos, FIFO e diretório (246–256); `assets/` trocado por link após o início (259–264); `index.html` removido ou trocado por link (285–294); diretórios inválidos, incluindo link no próprio diretório ou em ancestral (297–356).

### CP2-02 — Diretório estático e raiz de sessões

- **Planejamento:** o [plano](I5B_PLAN.md) não documenta expressamente a separação entre diretório estático e raiz de sessões, nem menciona sobreposição ou hard links. O exemplo da [seção 8](I5B_PLAN.md#L213) (raiz sintética e `frontend/dist`) sugere a separação sem exigi-la.
- **Sobreposição — fato:** [`validate_server_config`](../src/neuropilot_local/dashboard_server.py#L41-L59) valida a raiz e o diretório estático independentemente, sem compará-los. **Inferência:** havendo sobreposição, a rota estática exporia `index.html` e arquivos sob `assets/` com extensão `.js`, `.css`, `.svg`, `.png`, `.woff2` ou `.ico`; os artefatos usuais de sessão (`.json`, `.jsonl`, `.md`, `.mkv`) estão fora da allowlist, mas outro arquivo privado com extensão permitida seria servido.
- **Hard links — fato:** `_read_static` não verifica `st_nlink`; um hard link satisfaz `O_NOFOLLOW` e `S_ISREG`. **Inferência:** um hard link em `assets/` com nome permitido, apontando para arquivo privado, entregaria esse conteúdo. Exige permissão de escrita no diretório estático.

### Decisões arquiteturais do operador

**CP-2: APPROVED WITH DOCUMENTED LIMITATIONS.** O resultado **PASSED** do implementador permanece preservado. **A auditoria independente ainda não foi realizada.**

| Tema | Decisão |
| --- | --- |
| CP2-01 | Aceita a abordagem por descritores com `O_NOFOLLOW` como **divergência textual autorizada** do planejamento |
| CP2-02 | Estabelecida a premissa operacional obrigatória abaixo |
| Limitações (ancestrais, concorrência, sobreposição, hard links) | Preservadas explicitamente e encaminhadas à auditoria independente do I5b |
| Garantias | Não declarar segurança além das evidências disponíveis |
| Favicon | Tratar no CP-3 |
| CSP em navegador real | Validar nos checkpoints previstos |
| README | Atualizar no CLOSE |

### Premissa operacional obrigatória

> O diretório informado em `--static-dir` deve conter exclusivamente artefatos públicos de build, ser separado da raiz de sessões e não conter arquivos privados nem vínculos com dados privados.

O cumprimento é responsabilidade do operador: **o código atual não verifica** a separação nem a presença de hard links.

### Limitações aceitas e pendências para a auditoria independente

1. **Ancestrais do diretório estático:** `O_NOFOLLOW` na abertura do diretório cobre somente o último componente; os ancestrais dependem de `reject_symlinks`, com janela entre a checagem e a abertura. Abaixo do diretório aberto, a navegação é feita por descritores.
2. **Concorrência:** nenhum teste exercita troca concorrente, nem a troca do próprio diretório estático por link depois do início.
3. **Sobreposição** entre diretório estático e raiz de sessões: não verificada nem testada.
4. **Hard links:** não detectados nem testados.

Pendências com destino definido: favicon sob `assets/` (CP-3); CSP em navegador real, incluindo estilos inline (CP-5, `A04`, `D-I5B-03`); menção a `--static-dir` no README (CLOSE). Build React, acessibilidade e Playwright continuam não validados.

### Baseline aceita pelo operador no encerramento

Resultados obtidos na execução do CP-2; **nada foi reexecutado nesta etapa**.

- 921 testes anteriores preservados e 116 novos; **1037 aprovados em 10.54s**.
- 69 arquivos protegidos com hashes preservados.
- 122 pacotes Python preservados; 28 dependências diretas frontend preservadas; lockfile intacto (`b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a`).
- Versão `0.5.0`; `experimental_evaluation = not_evaluated`.

### Encerramento

**CP-2 encerrado arquiteturalmente como APPROVED WITH DOCUMENTED LIMITATIONS, por decisão humana.** CP-3 e checkpoints posteriores permanecem não autorizados; aguardar autorização humana específica.


## CP-3 — Abertura antes de qualquer arquivo frontend (2026-12-11)

**Executor:** Claude Code. **Autorização vigente:** exclusivamente CP-3 (fundação UI/UX), acrescentada a [I5B_AUTHORIZATION.md](I5B_AUTHORIZATION.md) antes desta abertura. CP-4, CP-5, AUDIT, CLOSE e I6 permanecem não autorizados.

**Fontes lidas:** AGENTS.md, plano definitivo integral, autorização (CP-2 e CP-3), seções CP-2 e encerramento arquitetural deste relatório, `frontend/package.json`, `dashboard_schemas.py` (contratos) e trechos de `dashboard_api.py` pertinentes à integração estática (CSP, `INTERFACE_ROUTES`, `ASSET_TYPES`, `ASSET_SEGMENT`, rota `/api/v1/sessions`).

**Conferência autorização × plano:** sem conflito bloqueante. Pontos de interpretação registrados para o operador: (1) o plano lista `ChartCard` entre os componentes de domínio do CP-3 e a autorização proíbe gráficos neste checkpoint: `ChartCard` será somente contêiner com alternativa tabular obrigatória, sem Recharts; (2) o plano reserva `frontend/src/pages/**` ao CP-4: as rotas recebem um único componente de espaço reservado fora de `pages/`; (3) o seletor de tema terá três opções (claro, escuro, sistema), compatível com a seção 4 do plano (`prefers-color-scheme` + `localStorage`).

### CP-3.0 — Baseline observada pelo agente

| Verificação | Resultado |
| --- | --- |
| `git branch --show-current` / `git rev-parse HEAD` | `main` / `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274` |
| `git status --short --untracked-files=all` | modificados: `.gitignore`, `cli.py`, `dashboard_api.py`, `dashboard_server.py`; não rastreados: quatro documentos I5b, `frontend/package.json`, `frontend/package-lock.json`, `tests/test_dashboard_static.py` |
| Stage; `git diff --check`; `git diff --check HEAD` | vazio; retorno 0; retorno 0 |
| `__version__`; Python; Node.js; npm | `0.5.0`; `3.12.3`; `v22.18.0`; `10.9.3` |
| SHA-256 de `frontend/package-lock.json` | `b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a` (igual ao aprovado) |
| `pip check`; `pip list --format=json` | `No broken requirements found.`; 122 pacotes (SHA-256 da saída `59f9cac096c66ebe7bdb44251442968aa4ab6a5564c4ecfdb4c56423eceee9d2`, igual ao CP-2) |
| Manifestos `package.json` em `frontend/node_modules/` | 240 arquivos; SHA-256 da lista de hashes `27164f9b8cd3343cb7afdc19d84b86c502dc34083c4d3bc9d72144bdd82fbd4d` |
| Backend do CP-2 | `dashboard_api.py`, `dashboard_server.py`, `cli.py` e `test_dashboard_static.py` com os hashes finais registrados no CP-2.4 |
| `src/controller/`, `src/dataset/` | vazios |
| `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider` | **`1037 passed in 10.41s`**, retorno 0 (executado com `timeout 300s`) |

**Prefixos históricos a preservar:** autorização, 21255 bytes, SHA-256 `47409bb27d164f45264f03f5f68ca2b3919d7619d36490898fb8fc8679e4b37b`; relatório, 368975 bytes, SHA-256 `3b56760fabff5a01674256f9afb33fc48b414743ccce54b7bcd1d2ab0da96a13`.

#### Arquivos protegidos — snapshot SHA-256 do CP-3 (todos os arquivos elegíveis ao Git, exceto os dois documentos modificáveis)

| Arquivo | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11e6bbac19b16a75b7ea407b3f3f0dd5545acc21626496220f477cbd76126ada` |
| `configs/i1.example.json` | `7937954af55aff6a0593f9515055b9bc8babbd8736c025accf3cb1a6190fbcca` |
| `docs/ARCHITECTURE.md` | `9d7b47a8edb73ecb78f359d5747394a4c4c8ce63f9ac4c3fce7bad7177e7d8f5` |
| `docs/DEVELOPMENT_LOG.md` | `9d3894d10ba36c0fafcc2f8132773534d757f7371b35ae37eb32b5bb18f30355` |
| `docs/I1_REVIEW_FIXES.md` | `ee2b9211a97824ffd6eeb3ad9a7d1c83959cac896e50cf93a735c1a1a46143f8` |
| `docs/I2_REVIEW_FIXES.md` | `633ada0fd390f434f0a81ed73cd1d6e744a728423efe9f25b73da4b4bf6485e0` |
| `docs/I3_REVIEW_FIXES.md` | `0bb7743a5ee7c58a77c145990e1e273629dbe86bfb1491f356f00274077f1f56` |
| `docs/I4A_AUDIT.md` | `a5a05a5f36db8acf16ba1ec855a24506adbf4eb5b154b9e8a17f949dd0ddda31` |
| `docs/I4A_FINAL_AUDIT.md` | `a40c989b2e5e243dc97a94ef59a5b84b321fe1f9a8adaa0bb64716357891f994` |
| `docs/I4A_REVIEW_FIXES.md` | `d8053003f1589acb12983f645764e564a5e79ac110298a61184c6dea91251745` |
| `docs/I4B_AUDIT.md` | `23041a6942c9ffcaad54c94f9af671e6e32251e15ae446ace75ba3396488c0ed` |
| `docs/I4B_AUTHORIZATION.md` | `fc9329dc8dd74d405e9d791ee14991180063029fb537266379ff0c64b23ac060` |
| `docs/I4B_FINAL_AUDIT.md` | `8db294a1248b3ba5469beda6fb367b586ff0be4e8aaff8abb5644db515132a0c` |
| `docs/I4B_IMPLEMENTATION_REPORT.md` | `b6b26aa26c7d2963ddbbed31d6e0c282d4efebf13546f0c1d39d628ca9eb45b2` |
| `docs/I4B_PLAN_draft.md` | `3f2f0c718ee9b07868e71f12663aa5d416d857aedc9636b925e6c5db03c735fd` |
| `docs/I4B_PLAN.md` | `817ae9937a379fccf431250a54b9135c83d381528af44dfb01b7e9dda85674c9` |
| `docs/I4B_REVIEW_FIXES.md` | `af358e5fcadd0329e2fd4424d47e257bb6ee5cb8568a73ff94f2338f26c68a02` |
| `docs/I5A_AUDIT.md` | `dc39195c080b70c550b63b185246ee28fee8fe5681b49f18c435d1ada5c038a1` |
| `docs/I5A_FINAL_AUDIT.md` | `12938d0cedaecc5f9f6086af9ea8dcafdbbf4e0ddaf56cb43a689678fbc1fbb5` |
| `docs/I5A_HARDENING_AUTHORIZATION.md` | `7daa9675c4337d44dcf5e7c524e969030f825970aab3df17d220feae01d48e68` |
| `docs/I5A_IMPLEMENTATION_REPORT.md` | `dcebc0d999f5620fae8ed8479ea87777aa5bc1ae28fddf9965c6976691018843` |
| `docs/I5A_REVIEW_FIXES.md` | `b138a54f3adaecdd6fee6398ce12b34b0baeea7d967cc755e4c644e143056dae` |
| `docs/I5_AUTHORIZATION.md` | `ae846108b45cffc77f19e6101c18d86476521a38a31323c63ecd83e5c4fa3519` |
| `docs/I5B_PLAN_draft.md` | `7784911b562f31a8d9ccf73e4ddffa697dabab016f5b436a9b8bab3f8b7247c8` |
| `docs/I5B_PLAN.md` | `d37ed0f72d99e6dab91f95bca04386e345483591cd5c7d6578de5adc5e0712df` |
| `docs/I5_PLAN_draft.md` | `5feda02b574fe2b23c2522e336db8191ef0020fec1299150409e06ba92f055f6` |
| `docs/I5_PLAN.md` | `b0cc6807b7860f902becc0d7d4e5a7992972c215f1bfa805b2926053b3498c03` |
| `docs/REQUIREMENTS.md` | `d5caab2c74ded2813b5e48d6ff2284cc4952b2d206d667749d1381c315429023` |
| `frontend/package.json` | `a1f13b6bbde211f163c3bb44232e5a6cb52953e3b560525ec8ddf43b84ab826a` |
| `frontend/package-lock.json` | `b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a` |
| `.gitignore` | `7ea25a049fbdad11dbd18e6d5bbdd523ac76a4084c1c7123057ca1404df00009` |
| `pytest.ini` | `881ca64cdd6e0b0506824123f6a40f760705a7deb77df4c455253dfab25ccb71` |
| `README.md` | `d7823184995f807be844d285076e8aca4f0539d4dc3e2ef5b54316f96e439f88` |
| `requirements-dashboard.txt` | `562538142fa0c4a79f64cd42568a1a6aa0dc8c3cb2f6bf3217ffa9de66812329` |
| `requirements.txt` | `e80abf64f95c89a7c2835209d5f009ccf752aed5eca9d8d8a6573e14c4bd0688` |
| `ROADMAP.md` | `5ba7844363cec340c081db1ba4d5a88f56d2cf93462f184a9834b1aacba9bea0` |
| `scripts/i4a_synthetic_validation.py` | `411ae3768422bd57b5e0bd4c670727e0b1582eebf9cee80838c6413b940dd047` |
| `src/neuropilot_local/cli.py` | `8a62420e4a109cbe7f1d3e75a49f6d816a253e2564582277f60112f59d70ff22` |
| `src/neuropilot_local/config.py` | `1b30570cc9956d641fdaf80d32b5f74a80e533125ffb247fd86faecdaa899818` |
| `src/neuropilot_local/dashboard_api.py` | `d090e30e3c4d68460a24a227fae8e83ee8835538a5d35b5fe4c4652f6fe622bf` |
| `src/neuropilot_local/dashboard_schemas.py` | `1fb199a5949138c65c47379246b015dd3cfcbed416911f9f32fc32367e10e5b5` |
| `src/neuropilot_local/dashboard_server.py` | `f06960c8bf9dd92042233e35db743b3c6e942e78bf97b7f08c464e188e49a606` |
| `src/neuropilot_local/dashboard_service.py` | `ad197c218d49bbdfbc72c21402b47303a7501fed583d9fbf31b982641cbd9e78` |
| `src/neuropilot_local/errors.py` | `d73e37674ed2a8503f13eb0fa2aadc2efdc900310cf31f77a3f9eae5a5ed0584` |
| `src/neuropilot_local/__init__.py` | `be38ad2e9783a1aa6802917e998866f0055996e1517f4e96584b9d943ad0baad` |
| `src/neuropilot_local/json_io.py` | `77d14313db43da73378d4a1be640a911f5b248f461ccb7d4d72c6e263e3e9b5e` |
| `src/neuropilot_local/__main__.py` | `11bb7ba347b5205feee038321cacf4c06b35a05127cf4ebd766f290b4d4a9706` |
| `src/neuropilot_local/manifest.py` | `1f567fbd833ac9bb79c18b3aa61b7874d679755e118c2189cb1900fa9b7dd094` |
| `src/neuropilot_local/paths.py` | `8a59ecf8e7aaa579a36a8781e4426551a2de6d99db08ed5bdc018ddce38d6954` |
| `src/neuropilot_local/quality.py` | `e0bb32254bb5e8d396c38732fd2a69cc6bed7fd6a76e007f3a357b508ef364ed` |
| `src/neuropilot_local/recorder.py` | `1e6486443e8f6a7afbeff21724f11cd4be929a0faa41ca9de169aa035d6e1c12` |
| `src/neuropilot_local/report.py` | `0b58b5b385030a1366735bd1576096ceb7148263610c22b2760db82426679599` |
| `src/neuropilot_local/resources.py` | `321a1ba5726d32d0770149e0d19049be2efe7702ea7e0c9d769d5c9df466505a` |
| `src/neuropilot_local/session.py` | `6cf34661ace1088b64f47d34fbcd2fe8237f4f14c22d8fe908c6d29df5ad7be3` |
| `src/neuropilot_local/storage.py` | `8f6cf8bf0776a08c5758c802a53b5abb5ae73421ae07f0f6de59611576ffa675` |
| `tests/conftest.py` | `900f77e427daf93d7ff40fef844d7bd6cc6413440fd8535fb6e4480bbc34545f` |
| `tests/test_cli.py` | `cff1905f3b8ea91584ba362897ca4423d30d8450ca2772f2080348f7dee41916` |
| `tests/test_config.py` | `063f5f31da9824bf590813c3d905d1e178ea243d0fa853937302080f19397ad4` |
| `tests/test_dashboard_api.py` | `ca4b78b39f0366313abacbf34f9e0cfe533abb24bf5cef3959d1ad9378f0fd4b` |
| `tests/test_dashboard_cli.py` | `7f2ece8722fa10390ab9eee670940d3547e09e971ede48f8316d329563939625` |
| `tests/test_dashboard_hardening.py` | `0b241258fb63006c2aeae25244ec37d8d6953b4ec8e1673335e11d04d7886301` |
| `tests/test_dashboard_service.py` | `7534cbcf485eb88d165c4f9a41e2fc68f71b89d40e2333094888a2019406ac91` |
| `tests/test_dashboard_static.py` | `20f1f472552eee5ad2139b3f8c39b802f504f19a0a534ddbf3719d5b67b9cedf` |
| `tests/test_hardening.py` | `b751b7bd6798da45cad304d87f0afa719765781c8bba4d109565ab151c24916f` |
| `tests/test_monitoring_lifecycle.py` | `3890ca665ddc4e043b36cafe170b78d8a43d86b552315ed8806d8748f28134b9` |
| `tests/test_quality_hardening.py` | `fa42c446e764d49574527e895289c69cdffca02139f9121753aef2d43398dbb9` |
| `tests/test_quality.py` | `5e87bee5c0dcb143920db7e86a7ebd7963fe506c95dcde19895dae1976d26902` |
| `tests/test_r01.py` | `3320dc3f4d4a300f5e7f25c311249f54b49504a17dabd5656197cf0c7b8c7856` |
| `tests/test_recording.py` | `538e9d971f590d07e1ac16ad756f599e5924898b201b89a9f73e7366d9fcf29f` |
| `tests/test_report_hardening.py` | `ff4e2227c1aec9062ab53e8ed97d0b687d7852c4b494321832cf15191d8c2679` |
| `tests/test_report.py` | `04257e4d0d72ca8ba607c0d7eb369fb8f7d34043c496f3c90d6e94ce6a9420bf` |
| `tests/test_resources.py` | `4b59ff02f488ac87c555497961d8a2960f5840c5c763f4c0497278d3ecaff0f3` |
| `tests/test_storage.py` | `8a5d5dd9340cceede06dd2b465ec33579576e9ea98f247cee7e3c4a46445e0ff` |

### CP-3.1 — RED (antes de qualquer código de produção frontend)

Criados primeiro apenas a infraestrutura de testes (`frontend/tsconfig.json`, `frontend/vitest.config.ts`, `frontend/tests/setup.ts`, `tests/a11y.ts`, `tests/render.tsx`, `tests/fixtures/api.ts`, `tests/contracts/backend.ts`) e 14 arquivos de teste (unidade, componentes, layout, rotas, acessibilidade, contraste e contratos). As barreiras da suíte bloqueiam `fetch` (rede) e simulam `matchMedia`; as fixtures são sintéticas (UUIDs `00000000-0000-4000-8000-…`).

| Passada | Comando | Resultado | Natureza |
| --- | --- | --- | --- |
| 1 | `npm test` (`vitest run`) | `Test Files 14 failed (14)`, `Tests no tests` | 13 arquivos por importação inexistente (`@/api/client`, `@/lib/format`, `@/lib/guards`, `@/hooks/*`, `@/components/ui/*`, `@/App`, `../../vite.config`); 1 por erro de infraestrutura do próprio teste (`TypeError: The URL must be of scheme file`) |
| 2 | `npm test` após corrigir a infraestrutura | `Test Files 14 failed (14)`, `Tests no tests` | 13 por importação inexistente; 1 por `ENOENT …/src/styles/globals.css` (tokens ainda inexistentes) |
| — | `npm run typecheck` (`tsc --noEmit`) | 44 linhas `error TS` | módulos inexistentes (`TS2307`) e parâmetros sem tipo inferível em consequência |

**Correção de infraestrutura entre as passadas (não é código de produção):** no ambiente jsdom o `URL` global é o do jsdom, que resolve `new URL("../x", import.meta.url)` como `http://localhost:3000/x` (observado com um teste-sonda temporário, removido em seguida). Os testes passaram a usar `import.meta.dirname` com `node:path`.

Todas as falhas desta fase decorrem da ausência da implementação; nenhuma asserção foi executada, portanto o RED é de interface (como a passada 1 do CP-2). A evidência comportamental é dada pela GREEN subsequente sobre os mesmos testes, sem afrouxá-los.

### CP-3.2 — GREEN

Código de produção criado contra os testes do RED, sem afrouxar asserções:

- `src/api/` — `types.ts` (contratos espelhando `dashboard_schemas.py`), `client.ts` (GET same-origin, `AbortSignal`, `ErrorEnvelope`, classes de erro `http`/`network`/`aborted`/`invalid_response`/`invalid_request`), `validate.ts` (forma mínima e constantes de cada resposta), `endpoints.ts` (somente as rotas existentes do I5a).
- `src/lib/` — `format.ts` (`null` ≠ `0`), `guards.ts` (UUID v4 canônico, `search`, `limit`, `offset`), `navigation.ts` (allowlist de rotas, seções, trilha), `utils.ts` (`cn`).
- `src/hooks/` — `useQuery.ts`, `useTheme.tsx`, `useSessionParams.ts`.
- `src/styles/globals.css` — tokens claro/escuro e Tailwind v4.
- `src/components/ui/` — `button`, `card`, `badge`, `input`, `select`, `dialog`, `tooltip`, `skeleton`, `table`.
- `src/components/domain/` — `NullableValue`, `StatusBadge`, `ExperimentalBanner`, `LoadingState`, `EmptyState`, `ErrorState`, `ChartCard`, `ErrorBoundary`, `RoutePlaceholder` (com `NotFoundState`).
- `src/components/layout/` — `AppShell`, `Sidebar`, `Brand`, `NavList`, `MobileNav`, `Breadcrumbs`, `ThemeSelect`, `SkipLink`, `PageHeader`.
- `src/App.tsx`, `src/main.tsx`, `index.html`, `vite.config.ts`, `public/assets/favicon.svg`.

Durante a GREEN, duas correções foram motivadas por falhas reais dos testes (não por ajuste dos testes):

| Falha observada | Causa | Correção |
| --- | --- | --- |
| axe `region (moderate)`: marca e rodapé da barra lateral fora de landmarks (22 páginas + menu móvel) | barra lateral era `div` | barra lateral passou a `<aside aria-label="Barra lateral">` |
| axe `html-has-lang (serious)` | o documento do jsdom não carrega o `index.html` | o setup espelha `lang="pt-BR"`; o teste de contratos confere o atributo no `index.html` real |

Ajustes de infraestrutura de teste, sem alterar asserções: o arquivo de contratos roda em ambiente `node` (docblock `@vitest-environment node`), porque importa `vite.config.ts`, que usa `new URL(…, import.meta.url)`; o setup passou a proteger as partes que dependem de DOM.

| Verificação | Resultado |
| --- | --- |
| `npm test` (`vitest run`) | `Test Files 14 passed (14)`, **`Tests 321 passed (321)`** |
| `npm run typecheck` (`tsc --noEmit`) | retorno 0, sem erros |
| `npm run build` (`tsc --noEmit && vite build`) | retorno 0; `dist/index.html` 0,69 kB; `dist/assets/index-B4qm_R7r.css` 24,63 kB; `dist/assets/index-CN0s-7Wj.js` 356,39 kB (gzip 114,42 kB); `dist/assets/favicon.svg` |

### CP-3.3 — REFACTOR

Comportamento preservado; os 321 testes foram reexecutados após cada passo.

- **Cabeçalho responsivo (motivado por inspeção visual, ver CP-3.6):** em 360 px os selos e o tema ocupavam três linhas; em 640 px e 1024 px quebravam desalinhados. Abaixo de 768 px, menu, símbolo e tema ficam na primeira linha e os selos em linha própria; rótulos do tema visíveis a partir de 1280 px (sempre presentes como texto acessível); cabeçalho fixo somente a partir de 640 px.
- `Brand` ganhou modo `compact`, eliminando o símbolo duplicado no `AppShell`.
- Importações duplicadas em `endpoints.ts` unificadas; `useSessionParams.setFilters` deixou de normalizar a busca duas vezes.
- `tsconfig.json` deixou de incluir `scripts/` (somente `.mjs`, fora do programa TypeScript).

### CP-3.4 — Validação final (observado diretamente pelo agente)

| Verificação | Resultado |
| --- | --- |
| `npm test` (duas execuções finais) | `Test Files 14 passed (14)`, **`Tests 321 passed (321)`** (6,59 s; 6,36 s) |
| `npm run typecheck` | retorno 0, sem erros |
| `npm run build` | retorno 0; `dist/index.html` 0,69 kB; `assets/index-BRojE5I4.css` 24,77 kB; `assets/index-BdPrArbZ.js` 356,20 kB (gzip 114,44 kB); `assets/favicon.svg` 423 B |
| `node scripts/inspect-dist.mjs` | retorno 0, `verdict: PASSED`, `failures: []`; ocorrências textuais classificadas abaixo |
| Suíte Python completa (`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider`) | **`1037 passed in 10.33s`** (921 anteriores + 116 do CP-2; nenhum teste Python criado ou alterado no CP-3) |
| `sha256sum -c` dos 73 arquivos protegidos do CP-3.0 | todos iguais (inclui backend do CP-2, testes Python, requisitos, planos, `.gitignore`, `frontend/package.json` e lockfile) |
| `frontend/package-lock.json` / `frontend/package.json` | `b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a` / `a1f13b6bbde211f163c3bb44232e5a6cb52953e3b560525ec8ddf43b84ab826a` (inalterados) |
| Manifestos `package.json` em `node_modules/` | 240 arquivos; SHA-256 da lista igual ao CP-3.0 (`27164f9b…bd4d`) |
| `pip check`; inventário Python | sem conflitos; 122 pacotes, saída idêntica (`59f9cac0…e9d2`) |
| HEAD; stage; `git diff --check`; `git diff --check HEAD` | `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`; vazio; retorno 0; retorno 0 |
| `__version__`; `src/controller/`, `src/dataset/` | `0.5.0`; vazios |
| `git check-ignore` | `frontend/dist/` e `frontend/node_modules/` (inclui o cache `.vite`) ignorados pelas regras do CP-1B |
| Arquivos novos | 66, sem espaços finais, com quebra de linha final, sem CR |

Nenhum `npm install`, `npm ci`, `npm rebuild`, instalação de navegador, captura, sensor, FFmpeg/FFprobe, dado privado ou gravação real. Nenhum stage, commit, fetch, pull ou push.

#### Contagem frontend por arquivo (separada da suíte Python)

| Arquivo | Testes |
| --- | --- |
| `tests/unit/format.test.ts` | 19 |
| `tests/unit/guards.test.ts` | 27 |
| `tests/unit/client.test.ts` | 27 |
| `tests/unit/endpoints.test.ts` | 15 |
| `tests/unit/useQuery.test.tsx` | 6 |
| `tests/unit/useSessionParams.test.tsx` | 6 |
| `tests/unit/theme.test.tsx` | 7 |
| `tests/unit/contrast.test.ts` | 58 |
| `tests/components/ui.test.tsx` | 12 |
| `tests/components/domain.test.tsx` | 30 |
| `tests/components/layout.test.tsx` | 21 |
| `tests/components/routes.test.tsx` | 13 |
| `tests/components/a11y.test.tsx` | 24 |
| `tests/contracts/contracts.test.ts` | 56 |
| **Total** | **321** |

#### Inspeção estática do bundle (A05, primeira parte)

`scripts/inspect-dist.mjs` lê as regras do próprio `dashboard_api.py` (`ASSET_TYPES`, `ASSET_SEGMENT`, `MAX_ASSET_DEPTH`) e verifica estrutura, `index.html`, CSS e ocorrências textuais de URLs. Resultado: na raiz só `index.html`; em `assets/` só `.js`, `.css` e `.svg`; nenhum link simbólico, mapa de código-fonte, script inline, estilo inline ou manipulador `on*`; todo `src`/`href` de `index.html` aponta para `/assets/`; CSS sem `@import` e sem `url()` externo. O JavaScript gerado não contém `fetch(`, `XMLHttpRequest`, `WebSocket`, `EventSource` nem `sendBeacon` (as páginas reservadas não importam o cliente da API, eliminado por *tree-shaking*).

**Ocorrências textuais de `http(s)://` encontradas (nenhuma é referência de recurso):**

| Arquivo | Texto | Ocorr. | Contexto observado |
| --- | --- | --- | --- |
| `favicon.svg`, JS | `http://www.w3.org/2000/svg`, `…/1998/Math/MathML`, `…/1999/xlink`, `…/XML/1998/namespace` | 1 + 19 | identificadores de namespace XML (`createElementNS`), nunca buscados |
| JS | `https://react.dev/errors/` | 2 | texto montado por `formatProdErrorMessage` do React em mensagens de erro |
| JS | `https://reactrouter.com/en/main/routers/picking-a-router.` | 2 | texto de mensagem de erro do React Router (`… must be used within a data router. See …`) |
| CSS | `https://tailwindcss.com` | 1 | comentário de licença `/*! tailwindcss v4.3.5 \| MIT License \| … */` |

Essas strings vêm das dependências aprovadas e não podem ser removidas sem pós-processar o bundle ou alterar bibliotecas. **A inspeção estática não comprova ausência de conexões em tempo de execução** (verificação em navegador real: CP-5, A05).

#### Compatibilidade com a integração estática do CP-2 (servidor real, raiz sintética vazia)

`dashboard --root <scratchpad>/synthetic_root_cp3 --static-dir frontend/dist --port <livre>` em `127.0.0.1`, sondado com `curl`:

| Caminho | Resultado |
| --- | --- |
| `/`, `/files`, `/about`, `/sessions/{id}`, `/integrity`, `/integrity/{id}`, `/resources`, `/resources/{id}`, `/playback`, `/playback/{id}` | `200 text/html`, corpo idêntico a `dist/index.html`, CSP da interface (`script-src 'self'; style-src 'self'; …`), `no-store` |
| `/assets/index-*.js`, `/assets/index-*.css`, `/assets/favicon.svg` | `200` com tipos corretos, corpo idêntico ao build, CSP estrita (`default-src 'none'`), `no-store` |
| `/favicon.ico`, `/files/`, `/rota-inexistente`, `/assets/missing.js` | `404 application/json`, `no-store` |
| `/api/v1/health` | `200 application/json` |
| `Origin: http://example.invalid` em `/`; `Host: example.invalid` em `/files` | `403`; `400` |
| Raiz sintética antes × depois | inalterada (SHA-256 da listagem) |

Nenhuma alteração de backend foi necessária. A premissa obrigatória do CP-2 foi respeitada: `frontend/dist` contém apenas artefatos públicos de build, separado da raiz de sessões.

### CP-3.5 — Design System e decisões

**Identidade:** "NeuroPilot — Local Observability Studio" (título do documento, marca da barra lateral, `aria-label` do símbolo). Fontes do sistema (`system-ui`; `ui-monospace` para códigos), `tabular-nums` em tabelas e `.numeric`, ícones Lucide com `aria-hidden`, sem gradientes; sombra apenas em diálogos e menus flutuantes.

**Tokens semânticos** em `globals.css` (`:root` claro, `[data-theme="dark"]` escuro), mapeados para utilitários Tailwind v4 (`bg-background`, `text-muted-foreground`, `bg-success-subtle` etc.). Paleta escura de referência preservada literalmente: `--bg #0b1120`, `--surface #111827`, `--primary #6366f1`, `--success #22c55e`, `--warning #f59e0b`, `--danger #ef4444` (conferido por teste).

**Ajustes de tonalidade para contraste (documentados conforme a autorização):**

| Uso | Referência | Ajuste | Motivo (calculado pela fórmula WCAG no teste) |
| --- | --- | --- | --- |
| Botão primário com texto branco (ambos os temas) | `#6366f1` | `--primary-solid #4f46e5` | branco sobre `#6366f1` ≈ 4,47:1 (< 4,5); sobre `#4f46e5` ≈ 6,3:1 |
| Links no escuro | `#6366f1` | `--link #a5b4fc` | `#6366f1` sobre `#0b1120` ≈ 4,2:1 |
| Anel de foco no escuro | `#6366f1` | `--focus-ring #818cf8` | maior visibilidade (≈ 6,3:1 sobre o fundo); `#6366f1` fica como cor de marca |
| Texto de status no escuro | `#22c55e`/`#f59e0b`/`#ef4444` | `#4ade80`/`#fbbf24`/`#f87171` sobre fundos `-950` | pares texto/fundo de selo ≥ 4,5:1; as cores de referência permanecem como tokens `--success`/`--warning`/`--danger` |
| Botão destrutivo | `#ef4444` | `--danger-solid #b91c1c` | branco sobre `#ef4444` < 4,5:1 |
| Bordas de campos | — | `--input-border` `#64748b` (claro) / `#6b7280` (escuro) | componentes de interface ≥ 3:1; bordas decorativas de cartões não são exigidas |

Tema claro equivalente: fundo `#f8fafc`, superfície `#ffffff`, primário `#4f46e5`, sucesso/aviso/erro `#16a34a`/`#d97706`/`#dc2626` com textos de selo `-800` sobre fundos `-100`.

**Outras decisões:**

1. **Tema:** três opções (claro, escuro, sistema) como grupo de botões de opção nativos (setas do teclado); preferência gravada somente em `localStorage` (`neuropilot.theme`, valores validados; "sistema" remove a chave); `data-theme` em `<html>`; antes do JavaScript, `prefers-color-scheme` evita clarão branco. Nenhum script inline.
2. **Navegação:** seção ativa derivada da rota (`/sessions/{id}` → Sessões; `/integrity/{id}` → Integridade) com `aria-current="page"`; trilha de navegação com `aria-current`; identificador fora do padrão UUID v4 nunca é ecoado (aparece "Identificador inválido"); troca de rota atualiza `document.title` e move o foco para `<main>`; menu móvel modal (foco preso, Esc, foco ao conteúdo após navegar).
3. **Landmarks:** link de salto, `<aside aria-label="Barra lateral">` com `<nav aria-label="Navegação principal">`, `<header>`, `<nav aria-label="Trilha de navegação">`, `<main id="conteudo-principal" tabindex="-1">`; um único `h1` por rota.
4. **Cliente HTTP:** só caminhos relativos `/api/v1/…` validados por expressão regular (sem barra final, `..`, consulta embutida ou barra invertida); `GET`, `credentials: same-origin`, `cache: no-store`, `redirect: error`, `referrerPolicy: no-referrer`; validação leve de forma e de `experimental_evaluation = not_evaluated`; `getSessionDetail` recusa resposta de outra sessão; parâmetros inválidos recusados antes da rede.
5. **`null` ≠ `0`:** formatadores devolvem `null` para ausência; `NullableValue` exibe "—" + "Indisponível" + motivo em texto; zero sempre exibido com unidade.
6. **`ChartCard`:** contêiner com alternativa tabular obrigatória, sem Recharts (gráficos proibidos neste checkpoint).
7. **Rotas:** exatamente a allowlist `INTERFACE_ROUTES` do CP-2 (conferida por teste contra o código-fonte), com espaço reservado mínimo que não consulta a API nem exibe números; rota `*` só para navegação interna.
8. **Build:** `base: "/"`, `outDir: "dist"`, `assetsDir: "assets"`, `assetsInlineLimit: 0`, `sourcemap: false`, `modulePreload.polyfill: false`; favicon em `public/assets/favicon.svg` → `dist/assets/favicon.svg` (pendência do CP-2); servidor de desenvolvimento em `127.0.0.1` sem proxy (A02).
9. **Testes:** `fetch` bloqueado por padrão; `matchMedia`, `ResizeObserver` e APIs de ponteiro simuladas; axe-core falha diante de **qualquer** violação (não só críticas/sérias), com `color-contrast` desativada no jsdom e substituída pelo teste de tokens.

### CP-3.6 — Acessibilidade: automatizado × manual

**Automatizado (jsdom, axe-core 4.14.1 e Testing Library):**

- axe sem violações nas 10 rotas da allowlist + rota desconhecida, em tema claro e escuro (22 casos), com o menu móvel aberto e em vitrines de componentes; regras de página (`region`, `landmark-one-main`, `page-has-heading-one`, `bypass`) ativas nas páginas completas.
- Contraste calculado pela fórmula WCAG 2.1 para 21 pares de texto (≥ 4,5:1) e 6 pares de interface/foco (≥ 3:1) em cada tema (58 testes).
- Teclado: link de salto como primeiro foco; navegação por Enter; foco movido ao `<main>`; diálogo com foco preso, Esc e devolução de foco; dica aberta por foco; seleção Radix pelo teclado; tema por setas.
- Rótulos acessíveis, `aria-current`, `aria-invalid`/`aria-describedby`, `role="status"`/`aria-live`, `role="alert"`, semântica de tabela (`scope="col"`, legenda, região rolável focalizável).
- Presença da regra `prefers-reduced-motion: reduce` e de fontes do sistema em `globals.css`.

**Manual (agente, Chrome 150.0.7871.186 existente, headless, perfil temporário no scratchpad, `--host-resolver-rules="MAP * ~NOTFOUND, EXCLUDE 127.0.0.1"`):** capturas do build servido pelo `DashboardServer` real em 360, 640, 768, 1024, 1280 e 1366 px, temas claro e escuro. Observado: sem rolagem horizontal, conteúdo legível em 360 px, hierarquia consistente; a primeira rodada revelou o problema do cabeçalho corrigido no REFACTOR. O registro do console do Chrome não mostrou mensagens nessas cargas iniciais. As capturas ficaram fora do repositório.

**Não verificado (não declarar conformidade):** foco visível e contraste medidos no navegador, estados de *hover*/sobreposições translúcidas, menu móvel e diálogos em navegador real, leitor de tela, zoom de 200 %, preferência de movimento reduzido aplicada pelo navegador. **WCAG 2.1 AA permanece objetivo de projeto, sem declaração de conformidade.**

### CP-3.7 — Desvios, limitações e débitos técnicos

1. **Pendente de decisão humana — URLs textuais no bundle:** o plano lista "aparecimento de URLs externas no bundle" como condição de interrupção do CP-3 e pede "zero URLs externas (`http(s)://`)" na inspeção estática. Há 25 ocorrências **textuais** (namespaces XML, mensagens de erro do React/React Router, comentário de licença do Tailwind) e **nenhuma referência de recurso**. Não foi feito pós-processamento nem alteração de bibliotecas. Opções: (a) aceitar a classificação como conforme ao objetivo da A05 (nenhum recurso externo), mantendo a verificação de runtime no CP-5; (b) autorizar etapa de build que remova comentários de licença e reescreva as mensagens de erro, com custo de manutenção e de rastreabilidade de licenças. **Recomendação do implementador: (a).**
2. **CSP não validada em navegador real para interações.** Fatos do código das dependências: o `Dialog` (menu móvel) usa `react-remove-scroll`/`react-style-singleton`, que cria elementos `<style>`; o `Select` do Radix injeta `<style>` por `dangerouslySetInnerHTML` (ausente do bundle atual). **Inferência:** com `style-src 'self'`, esses estilos seriam bloqueados (bloqueio de rolagem do fundo e ocultação da barra de rolagem). Decisão reservada ao CP-5 (`D-I5B-03`, A04). A política `script-src 'self'` não é afetada.
3. O cliente da API ainda não está no bundle (nenhuma página o importa); a inspeção estática dele ocorrerá após o CP-4.
4. Testes de contrato leem como texto `dashboard_api.py`, `dashboard_schemas.py` e `dashboard_service.py` para detectar divergência; mudanças de formatação desses arquivos exigirão ajustar as expressões regulares.
5. `tsconfig.json` único inclui tipos do Node também no código do navegador (simplificação; `package.json` protegido fixa `tsc --noEmit` sem referências de projeto).
6. O servidor responde `404` JSON para caminhos fora da allowlist; a página "não encontrada" do cliente só aparece em navegação interna.
7. A página mínima do backend sem `--static-dir` continua afirmando que a interface não foi implementada (limitação do CP-2, preservada; backend não alterado).
8. As limitações do CP-2 (ancestrais, concorrência, sobreposição, hard links) seguem inalteradas e encaminhadas à auditoria.
9. Contagem de dependências diretas: 28, todas aprovadas no CP-1B; `recharts`, `react-is` e `@playwright/test` permanecem instalados e não usados neste checkpoint.

### CP-3.8 — Veredito e gate humano

**CP-3: INCOMPLETE — pendente de decisão humana sobre um único critério** (item 1 do CP-3.7). Todas as demais verificações do agente foram aprovadas: 321 testes frontend, 1037 testes Python, typecheck, build, inspeção estrutural, compatibilidade com o CP-2, hashes protegidos, dependências e lockfile. Não é parecer de auditoria independente.

**Arquivos criados (66, em `frontend/`):** `index.html`, `tsconfig.json`, `vite.config.ts`, `vitest.config.ts`, `public/assets/favicon.svg`, `scripts/inspect-dist.mjs`; `src/` (41): `main.tsx`, `App.tsx`, `api/{types,client,validate,endpoints}.ts`, `hooks/{useQuery.ts,useTheme.tsx,useSessionParams.ts}`, `lib/{format,guards,navigation,utils}.ts`, `styles/globals.css`, 9 primitivos em `components/ui/`, 9 componentes em `components/domain/`, 9 em `components/layout/`; `tests/` (19): `setup.ts`, `a11y.ts`, `render.tsx`, `fixtures/api.ts`, `contracts/{backend.ts,contracts.test.ts}`, 5 arquivos em `components/`, 8 em `unit/`. **Modificados:** `docs/I5B_AUTHORIZATION.md`, `docs/I5B_IMPLEMENTATION_REPORT.md` (somente acréscimos). Artefatos ignorados gerados: `frontend/dist/`, cache em `frontend/node_modules/.vite/`.

**Recomendação para o CP-4:** após decidir o item 1, as páginas podem compor `PageHeader`, `useQuery` + `endpoints`, `LoadingState`/`EmptyState`/`ErrorState`, `NullableValue`, `StatusBadge`, `Table` e `useSessionParams` sem nova dependência. Priorizar no CP-4 a substituição de `RoutePage`/`RoutePlaceholder` por páginas reais e, antes do CP-5, decidir se o `Select` do Radix é necessário (ou se um `<select>` nativo basta), reduzindo o risco de CSP do item 2. **CP-4 permanece não autorizado; aguardar autorização humana específica.**

## CP-3 — Encerramento arquitetural (2026-12-11)

**Autorização desta etapa:** exclusivamente acrescentar a este relatório a resolução da pendência, as decisões do operador, a baseline aceita, as limitações e o encerramento. Sem alterações de código, testes, componentes, dependências, configurações ou planejamento; sem reexecução de testes ou build; sem CP-4; sem versionamento. **Prefixo histórico preservado:** 401330 bytes, SHA-256 `17620cadc49476e67bf677d7cd0b013667b7d46183fd978f1ca4d74a77edb742`.

### Resolução da pendência (CP-3.7, item 1)

O veredito original do implementador, **INCOMPLETE — pendente de decisão humana sobre um único critério**, permanece preservado. A pendência (25 ocorrências textuais de `http(s)://` no bundle, nenhuma referência de recurso) foi **resolvida arquiteturalmente pelo operador** conforme CP3-D01 a CP3-D03.

### Decisões do operador

| ID | Decisão |
| --- | --- |
| CP3-D01 | Aceitar as 25 URLs textuais identificadas no bundle, considerando a classificação reportada (namespaces XML, mensagens de diagnóstico e aviso de licença) |
| CP3-D02 | Não realizar pós-processamento para remover essas strings |
| CP3-D03 | Manter a verificação de conexões externas em runtime como pendência obrigatória do CP-5; a inspeção estática não comprova ausência de conexões externas |
| CP3-D04 | Preservar a CSP atual, sem flexibilização preventiva; compatibilidade dos componentes com a CSP permanece pendente de validação |
| CP3-D05 | Recomendar `<select>` nativo para filtros administrativos simples no CP-4, sem remover componentes existentes nem alterar dependências |
| CP3-D06 | Reavaliar o bundle após a incorporação efetiva do cliente HTTP no CP-4 |
| CP3-D07 | Preservar todas as limitações documentadas do CP-2 para a auditoria independente |
| CP3-D08 | Encerrar arquiteturalmente o CP-3 |

### Baseline aceita pelo operador

Resultados da execução do CP-3; **nada foi reexecutado nesta etapa**.

- Python: **1037 aprovados em 10.33s**; frontend: **321 aprovados**; 1358 no total, contabilizados separadamente por tecnologia.
- Typecheck e build aprovados.
- 73 hashes protegidos preservados; 122 pacotes Python; 28 dependências diretas frontend; lockfile intacto (`b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a`).
- Versão `0.5.0`; HEAD `c641e56`; `experimental_evaluation = not_evaluated`.

### Limitações e validações futuras

1. **CP-5 (A05, CP3-D03):** verificação de requisições externas em runtime no navegador real.
2. **CP-5 (A04, D-I5B-03, CP3-D04):** CSP em navegador real, incluindo os `<style>` criados por `react-remove-scroll`/`react-style-singleton` (Dialog) e pelo Select do Radix.
3. **CP-4 (CP3-D06):** nova inspeção estática do bundle com o cliente HTTP incorporado.
4. **CP-4 (CP3-D05):** preferência por `<select>` nativo em filtros simples.
5. **Acessibilidade:** foco e contraste medidos em navegador, leitor de tela, zoom 200 %, movimento reduzido e menu móvel em navegador real permanecem não verificados.
6. **Auditoria independente (CP3-D07):** limitações do CP-2 (ancestrais, concorrência, sobreposição, hard links) e demais itens do CP-3.7.

Não se declara conformidade integral WCAG 2.1 AA, segurança integral da CSP nem ausência comprovada de conexões externas em runtime.

### Encerramento

**CP-3 encerrado arquiteturalmente como APPROVED WITH DOCUMENTED LIMITATIONS, por decisão humana.** Resultado INCOMPLETE do implementador preservado. **A auditoria independente ainda não foi realizada.** CP-4 e checkpoints posteriores permanecem não autorizados; aguardar autorização humana específica.

## CP-4 — Abertura antes de qualquer alteração frontend (2026-12-11)

**Executor:** Claude Code. **Autorização vigente:** exclusivamente CP-4 (páginas administrativas), acrescentada a [I5B_AUTHORIZATION.md](I5B_AUTHORIZATION.md) antes desta abertura. CP-5, AUDIT, CLOSE e I6 permanecem não autorizados.

**Fontes lidas:** AGENTS.md, plano definitivo (seções 1–12), autorização (CP-3 e CP-4), seções CP-3 e encerramento arquitetural deste relatório, `frontend/package.json`. Consultas seletivas posteriores: contratos de `dashboard_schemas.py`/`dashboard_service.py`, código do CP-3 em `frontend/src/` e testes pertinentes.

**Prefixos históricos a preservar:** autorização antes do acréscimo do CP-4, 30090 bytes, SHA-256 `869cf3e5a214c2247c05902f376bee9704316c92e707709500295852e804d552`; relatório antes desta seção, 405016 bytes, SHA-256 `b73f02aca5909f4d7b84a42460a4f6ef6b7506eab353eebaf5a67c02bbe5fcec`.

**Nota de transcrição:** ao acrescentar a autorização, a última linha foi inicialmente transcrita como "…específica para CP-4."; corrigida imediatamente para o texto fornecido ("…específica para CP-5."), com o prefixo histórico reconferido (`cmp`) após a correção.

### CP-4.0 — Baseline observada pelo agente

| Verificação | Resultado |
| --- | --- |
| `git branch --show-current` / `git rev-parse HEAD` | `main` / `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274` |
| `git status --short --untracked-files=all` | modificados: `.gitignore`, `cli.py`, `dashboard_api.py`, `dashboard_server.py`; não rastreados: quatro documentos I5b, `tests/test_dashboard_static.py` e 68 arquivos elegíveis em `frontend/` (66 do CP-3 + `package.json` + `package-lock.json`) |
| Stage; `git diff --check`; `git diff --check HEAD` | vazio; retorno 0; retorno 0 |
| `__version__`; Python; Node.js; npm | `0.5.0`; `3.12.3`; `v22.18.0`; `10.9.3` |
| SHA-256 `frontend/package-lock.json` / `frontend/package.json` | `b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a` (igual ao aprovado) / `a1f13b6bbde211f163c3bb44232e5a6cb52953e3b560525ec8ddf43b84ab826a` |
| `pip check`; `pip list --format=json` | `No broken requirements found.`; 122 pacotes, SHA-256 da saída `59f9cac096c66ebe7bdb44251442968aa4ab6a5564c4ecfdb4c56423eceee9d2` (igual ao CP-3) |
| Manifestos `package.json` em `frontend/node_modules/` | 240 arquivos; SHA-256 da lista `27164f9b8cd3343cb7afdc19d84b86c502dc34083c4d3bc9d72144bdd82fbd4d` (igual ao CP-3) |
| `sha256sum -c` dos 73 arquivos protegidos do CP-3.0 | todos iguais; o conjunto coincide com todos os arquivos elegíveis ao Git fora de `frontend/`, exceto os dois documentos modificáveis, mais `frontend/package.json` e o lockfile |
| Arquivos frontend do CP-3 (68 elegíveis) | snapshot SHA-256 registrado fora do repositório para identificar modificações (SHA-256 da listagem `b027e2c4c9e60d4dbd865139f77ea4c3b6678863a3792cbe3a504a32d2b9acbf`) |
| `src/controller/`, `src/dataset/` | vazios |
| `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider` | **`1037 passed in 9.40s`**, retorno 0 (`timeout 300s`) |
| `npm test` | `Test Files 14 passed (14)`, **`Tests 321 passed (321)`** (avisos do jsdom `HTMLCanvasElement's getContext()` já presentes no CP-3, sem falha) |
| `npm run typecheck` | retorno 0, sem erros |

Os 73 hashes protegidos são os da tabela do CP-3.0 acima, inalterados; não são repetidos aqui.

### CP-4.0a — Conflito identificado e decisão humana (antes de qualquer código)

**Conflito observado pelo agente:** os 10 casos parametrizados de `frontend/tests/components/routes.test.tsx` (`it.each(routes)("%s renderiza título, aviso de espaço reservado e nenhuma requisição")`) exigem, em cada rota da allowlist, o texto "Conteúdo em preparação" e `fetch` nunca chamado. As páginas do CP-4 substituem o espaço reservado e consultam a API, de modo que esses 10 casos não podem continuar aprovados sem alteração, enquanto a autorização pede a preservação dos 321 testes anteriores.

**Decisão do operador (resposta registrada nesta conversa):** "Adaptar 10 casos (Recomendado)" — reescrever somente os 10 casos do `it.each` para o novo comportamento (mesma allowlist, mesmo `h1` por rota, sem espaço reservado, `fetch` apenas para `/api/v1/*`), registrando o desvio com diff e contagem (311 preservados sem alteração + 10 adaptados). Os demais testes do CP-3 não são alterados; o cabeçalho UX-01 deve ser resolvido sem alterar testes.

### CP-4.1 — RED (antes de qualquer código de produção do CP-4)

Criados primeiro somente a infraestrutura e os testes: `tests/fixtures/server.ts` (duplo de `fetch` por caminho `/api/v1/*`, com registro de chamadas, métodos e `AbortSignal`, resposta pendente cancelável e `404 not_found` para caminhos não registrados), `tests/fixtures/pages.ts` (payloads sintéticos: visão geral completa/vazia, catálogo com entradas válidas, inválidas e nome fora do padrão, detalhes v3 completo, v2 sem relatório, v1 sem vídeo, sessão ativa, manifesto inválido e relatório sem seções) e nove arquivos em `tests/pages/` (visão geral, catálogo, detalhes, integridade, recursos, reprodução, sobre, cabeçalho UX-01 e axe). Os 10 casos de `tests/components/routes.test.tsx` foram adaptados conforme CP-4.0a (diff registrado na seção de arquivos).

| Comando | Resultado | Natureza |
| --- | --- | --- |
| `npx vitest run` | `Test Files 10 failed \| 13 passed (23)`; **`Tests 145 failed \| 312 passed (457)`** | 135 dos 136 testes novos falham por ausência das páginas (elementos não encontrados: tabelas, regiões, rótulos, alertas); 1 teste novo aprovado já no RED (`header`: "os rótulos não consultam a API"), porque a rota desconhecida não consulta a API desde o CP-3; os 10 casos adaptados falham (ainda há espaço reservado); os outros 311 testes do CP-3 seguem aprovados |
| `npm run typecheck` | 0 linhas `error TS` | os testes compilam contra a API e os componentes do CP-3 |

Diferentemente do RED do CP-3, este RED é comportamental: as asserções executam e falham contra a interface existente (espaços reservados).

**Correção de registro (CP-4.1):** a contagem de arquivos de teste da RED foi inicialmente transcrita como `10 failed | 14 passed (24)` sem conferência da linha `Test Files`; a saída persistida da execução registra `Test Files 10 failed | 13 passed (23)` (14 arquivos do CP-3 + 9 novos). A contagem de testes (`145 failed | 312 passed (457)`) não mudou.

### CP-4.2 — GREEN

Código de produção criado contra os testes do RED, sem afrouxar asserções:

- `src/pages/` — `OverviewPage`, `SessionsPage`, `SessionDetailPage`, `IntegrityPage`, `ResourcesPage`, `PlaybackPage`, `AboutPage`, `NotFoundPage`; `App.tsx` passa a mapear cada padrão de `ROUTE_PATTERNS` (allowlist do CP-2) para sua página por um registro tipado.
- `src/components/domain/` — `SectionCard` (seção nomeada pelo título, região acessível), `UnavailableState` (indisponibilidade, distinta de erro e vazio), `Notice`, `QueryView` + `RefreshButton` (estados consistentes de leitura, UX-04), `FieldList`/`FieldValue` (apresentação fiel de campos projetados: nome técnico do campo, `null` → "Indisponível", `*_bytes` → unidade binária + bytes exatos, proporções conhecidas → percentual), `SessionViews` (navegação entre as visões da sessão; estados de manifesto inválido e relatório indisponível), `SessionPicker` (`<select>` nativo + botão "Abrir").
- `src/components/layout/EnvironmentStatus.tsx` — selos amigáveis do cabeçalho (UX-01); `AppShell` passa a usá-lo e reduz espaçamentos verticais abaixo de 640 px (UX-03).
- `src/components/domain/StatusBadge.tsx` — passa a exportar `statusLabel` (mesmo mapeamento de rótulos, reutilizado em `<option>` e rótulos acessíveis); comportamento do selo inalterado.

Uma falha real apareceu na primeira passada GREEN e foi corrigida no código, não no teste:

| Falha observada | Causa | Correção |
| --- | --- | --- |
| `paginação usa offset e has_more do servidor`: botão "Próxima página" capturado antes do clique continuava habilitado | `QueryView` alternava entre dois ramos com estruturas diferentes (dados × dados esmaecidos), e o React remontava a página de resultados: o elemento antigo ficava desanexado e o foco do teclado se perderia | estrutura única para `keepPrevious` (mesmo contêiner com e sem leitura em curso; `aria-busy` e anúncio de carregamento apenas durante a leitura) |

| Verificação | Resultado |
| --- | --- |
| `npx vitest run` | `Test Files 23 passed (23)`, **`Tests 473 passed (473)`**; nenhuma ocorrência de `not wrapped in act`, `Warning:` ou rejeição não tratada na saída |
| `npm run typecheck` | retorno 0, sem erros |
| `npm run build` | retorno 0; `dist/index.html` 0,69 kB; `assets/index-DP7daGRK.css` 28,00 kB; `assets/index-DzDl7GJF.js` 462,16 kB (gzip 143,73 kB) |

**Composição dos 473 casos:** 321 casos do CP-3 (311 inalterados + 10 adaptados conforme CP-4.0a) + 136 casos novos em `tests/pages/` + **16 casos gerados automaticamente** pelo teste parametrizado do CP-3 `tests/contracts/contracts.test.ts › código-fonte sem rede externa nem HTML bruto`, que aplica as mesmas verificações (sem URL externa, sem `dangerouslySetInnerHTML`, sem `eval`, sem `sessionStorage`, sem CDN) a cada arquivo de `src/` — 41 arquivos no CP-3, 57 agora (8 páginas + 8 componentes novos). O arquivo de teste não foi alterado.

### CP-4.3 — REFACTOR

Refatorações sem mudança de comportamento observável nos testes, seguidas de ajustes visuais motivados por inspeção em navegador (CP-4.4):

- Extração de utilitários duplicados entre páginas: `src/lib/json.ts` (`asObject`, `asNumber`, `asString`, `asStrings` — leitura defensiva de campos projetados, sem coerção de ausência para zero), `src/lib/checks.ts` (`CHECK_LABELS`, rótulos das verificações de integridade) e `src/hooks/useSessionDetail.ts` (consulta do detalhe com o cliente, validador e `useQuery` do CP-3, compartilhada por detalhe, integridade, recursos e reprodução).
- Remoção de código morto: a função `RoutePlaceholder` (e o ícone importado só por ela) deixou de ser usada pelo roteador; `NotFoundState`, no mesmo arquivo, permanece.
- Ajustes visuais (somente classes utilitárias, sem novos tokens): ícones dos selos do cabeçalho ocultos abaixo de 640 px (`max-sm:hidden`), para manter os três selos em uma linha a 360 px; `FieldList` aninhada com colunas proporcionais (`2fr/3fr`), pois a coluna de valores era esmagada; tabela do catálogo com largura mínima (`min-w-[52rem]`), texto de erro limitado (`max-w-56`) e links de visões em lista vertical; indicadores da visão geral em 2 colunas no celular (`grid-cols-2 sm:grid-cols-3 xl:grid-cols-5`).

| Verificação (após REFACTOR e ajustes) | Resultado |
| --- | --- |
| `npm run typecheck` | retorno 0, sem erros |
| `npm test` | `Test Files 23 passed (23)`, **`Tests 476 passed (476)`** |
| `npm run build` | `dist/index.html` 0,69 kB; `assets/index-CzjV80i5.css` 28,30 kB; `assets/index-Dk9VRKjY.js` 462,16 kB (gzip 143,65 kB) |

Os 3 casos adicionais (473 → 476) são do mesmo teste parametrizado de contrato, aplicado aos três arquivos novos (`json.ts`, `checks.ts`, `useSessionDetail.ts`): 60 arquivos de `src/` no total.

### CP-4.4 — Integração estática básica, navegador e inspeção do bundle

**Raiz sintética.** Criada em diretório temporário fora do repositório, somente com o comando administrativo `create` (sem captura, FFmpeg ou FFprobe) e manifestos escritos à mão: 4 entradas — 2 sessões v1 válidas (`created`, sem relatório nem vídeo), 1 diretório UUID com `manifest.json` inválido e 1 entrada não UUID (`entrada-sintetica`). Lista de hashes da raiz antes do uso: SHA-256 `8061211bdcea6c3dad92ccc6c16bd0457d22d3b0507e9863c551e28dec4d400e`; após encerrar o servidor: **idêntica** (`diff` sem diferenças). O caminho da raiz não é reproduzido aqui por ser local e temporário.

**Servidor.** `PYTHONPATH=src neuropilot/bin/python -m neuropilot_local dashboard --root <raiz sintética> --static-dir frontend/dist --port <porta efêmera em 127.0.0.1>`, em segundo plano, encerrado pelo agente ao fim (porta confirmada fechada).

| Verificação com `curl` em loopback | Resultado observado |
| --- | --- |
| 10 rotas da allowlist (`/`, `/files`, `/sessions/{id}`, `/integrity`, `/integrity/{id}`, `/resources`, `/resources/{id}`, `/playback`, `/playback/{id}`, `/about`) | 200 `text/html`, corpo idêntico a `dist/index.html` |
| `assets/favicon.svg`, CSS e JS do build | 200, bytes idênticos aos de `dist/` |
| `/favicon.ico`, `/files/`, `/rota-inexistente`, `/assets/missing.js` | 404 `application/json` (contrato do CP-2 preservado; nenhuma página HTML para 404 JSON) |
| `/sessions/nao-uuid` | 200 HTML (validação do identificador é da SPA, que mostra erro) |
| Cabeçalhos da SPA | CSP do CP-2 (`default-src 'self'; script-src 'self'; style-src 'self'; …; form-action 'none'`) e `Cache-Control: no-store` |
| Projeções `health`, `about`, `overview`, `sessions`, detalhe válido e detalhe inválido | nenhuma ocorrência do caminho da raiz, do diretório temporário nem de `sessions_root`; visão geral com 4 entradas (2 válidas, 2 inválidas); reprodução bloqueada com motivo `sessão sem vídeo registrado` |

**Navegador headless** (Google Chrome já instalado no sistema, perfil temporário, resolução de nomes externa desativada por `--host-resolver-rules`, rede de fundo desativada; nada instalado): `--dump-dom` das 10 páginas exibiu o `h1` esperado em cada uma, nenhuma mensagem "Resposta fora do contrato", nenhum carregamento preso, o estado de erro somente em `/sessions/nao-uuid`, "Exibindo 1–4 de 4 entradas" no catálogo, estados de manifesto inválido, relatório ausente e reprodução indisponível, e nenhum caminho local no DOM. Capturas de tela a 360, 768 e 1280 px, temas claro e escuro, motivaram os ajustes do CP-4.3; após eles, novas capturas confirmaram: cabeçalho a 360 px com os três selos em uma linha (duas linhas no total, contra três antes), `FieldList` aninhada legível e tabela do catálogo com rolagem horizontal em região focável (`tabIndex=0`) a 1280 px. O `--dump-dom` foi feito no build anterior aos ajustes visuais, que alteraram apenas classes. Esta verificação é inspeção visual do agente, não validação integrada completa (reservada ao CP-5); console do navegador e violações de CSP em tempo de execução **não** foram coletados.

**Inspeção estática do bundle** (`node scripts/inspect-dist.mjs`, script do CP-3 inalterado, SHA-256 `8a69edfc…88e6`): 4 arquivos em `dist/` (`index.html` 691 B, `favicon.svg` 423 B, CSS 28.309 B, JS 462.164 B), todas as extensões aceitas pelo backend, sem *source maps*. Ocorrências textuais de URL: as **25 aceitas no CP-3** (mesmas categorias e contagens) e **1 nova**:

| Arquivo | Texto | Classificação do agente |
| --- | --- | --- |
| `assets/index-Dk9VRKjY.js` | `https://github.com/ungap/url-search-params.` | link de documentação em mensagem de erro do React Router (invariante de `useSearchParams`: "…we recommend you load a polyfill such as …"); não é buscado. Entrou no bundle porque o hook `useSessionParams` do CP-3, que usa `useSearchParams`, passou a ser usado pelo catálogo. |

Como o classificador do script não conhece essa string, o script retorna **`verdict: "FAILED"`** com a falha `URL externa não classificada`. O script não foi alterado (não é indispensável às páginas e pertence ao CP-3); a classificação acima é manual e fica para decisão humana (ver CP-4.7). Buscas complementares no JS: um único `fetch(` (cliente do CP-3, `GET`, `credentials: same-origin`, com `signal`); literais de rota somente `/api/v1/about`, `/api/v1/health`, `/api/v1/overview`, `/api/v1/sessions` e `/api/v1/sessions/${…}`; zero ocorrências de `WebSocket`, `EventSource`, `sendBeacon`, `XMLHttpRequest`, `importScripts` e `new Worker`; `localStorage` somente na preferência de tema do CP-3; nenhum caminho local (`/home/`, `/tmp/`). A inspeção é estática e **não comprova ausência de conexões externas em tempo de execução**.

### CP-4.5 — Validação final observada pelo agente (2026-12-11)

| Verificação | Resultado |
| --- | --- |
| `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider` | **`1037 passed in 8.80s`** (baseline preservada; nenhum teste Python criado ou alterado) |
| `npm run typecheck` | retorno 0, sem erros |
| `npm test` | **`Test Files 23 passed (23)`, `Tests 476 passed (476)`**; sem avisos de `act`, `Warning:` ou rejeições não tratadas |
| `npm run build` | retorno 0; hashes de saída idênticos aos do CP-4.3 (build reprodutível) |
| Arquivos protegidos (73 hashes registrados no CP-3.0/CP-4.0) | 73/73 OK |
| `frontend/package-lock.json` | `b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a` (inalterado) |
| `frontend/package.json` | `a1f13b6b…826a` (inalterado) |
| Manifestos `package.json` em `frontend/node_modules/` | 240 arquivos; SHA-256 da lista `27164f9b8cd3343cb7afdc19d84b86c502dc34083c4d3bc9d72144bdd82fbd4d` (inalterado) |
| `pip check` / inventário Python | `No broken requirements found.`; 122 pacotes, lista JSON idêntica byte a byte (SHA-256 `59f9cac0…e9d2`) |
| `git diff --check HEAD` | retorno 0 |
| Espaços finais, CR e quebra de linha final nos arquivos não rastreados de `frontend/` e nos dois documentos | nenhuma ocorrência |
| `git check-ignore` | `frontend/dist`, `frontend/node_modules`, `frontend/node_modules/.vite` ignorados |
| HEAD / versão / stage | `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`; `0.5.0`; stage vazio |
| `git status` fora de `frontend/` | idêntico à baseline do CP-4.0 (modificações do CP-2 em `.gitignore`, `cli.py`, `dashboard_api.py`, `dashboard_server.py`, preexistentes; documentos do I5b e `tests/test_dashboard_static.py` não rastreados) |
| `src/controller/`, `src/dataset/` | vazios |

**Contagem frontend:** 476 = **321 casos do CP-3** (311 inalterados + 10 adaptados, CP-4.0a) + **136 casos novos** em `tests/pages/` (visão geral 15, sessões 24, detalhe 16, integridade 16, recursos 12, reprodução 11, sobre 9, cabeçalho 5, acessibilidade 28) + **19 casos gerados** pelo teste parametrizado de contrato do CP-3 para os 19 arquivos novos de `src/`. Comparação com a lista de hashes do CP-3: dos 68 arquivos do CP-3 em `frontend/`, exatamente 5 mudaram (`src/App.tsx`, `src/components/layout/AppShell.tsx`, `src/components/domain/StatusBadge.tsx`, `src/components/domain/RoutePlaceholder.tsx`, `tests/components/routes.test.tsx`).

**Acessibilidade — evidência automatizada:** `tests/pages/a11y.test.tsx` executa axe-core 4.14.1 (jsdom, página inteira) em 13 cenários × 2 temas (visão geral; catálogo com e sem filtros; detalhe completo, com relatório indisponível e com manifesto inválido; seletor de integridade; integridade; recursos completo e indisponível; reprodução disponível e bloqueada; sobre) + catálogo vazio + erro tipado: 28/28 sem violações. Os testes de página verificam ainda rótulos de `<select>` nativos, nomes de tabelas por `<caption>`, regiões nomeadas, `aria-describedby` da busca, anúncios `role=alert`/`status`, navegação "Paginação do catálogo" e `aria-current` nas visões. Os 58 testes de contraste do CP-3 continuam aprovados (nenhum token novo). **Não verificado:** leitor de tela real, navegação completa por teclado em navegador, zoom de 200–400%, modo de alto contraste e contraste de elementos sobrepostos. **Não se declara conformidade WCAG.**

### CP-4.6 — Arquivos

**Criados (30, em `frontend/`):** `src/pages/{OverviewPage,SessionsPage,SessionDetailPage,IntegrityPage,ResourcesPage,PlaybackPage,AboutPage,NotFoundPage}.tsx`; `src/components/domain/{SectionCard,UnavailableState,Notice,QueryView,FieldList,SessionViews,SessionPicker}.tsx`; `src/components/layout/EnvironmentStatus.tsx`; `src/hooks/useSessionDetail.ts`; `src/lib/{json,checks}.ts`; `tests/fixtures/{server,pages}.ts`; `tests/pages/{overview,sessions,sessionDetail,integrity,resources,playback,about,header,a11y}.test.tsx`.

**Modificados (frontend do CP-3):** `src/App.tsx`, `src/components/layout/AppShell.tsx`, `src/components/domain/StatusBadge.tsx`, `src/components/domain/RoutePlaceholder.tsx`, `tests/components/routes.test.tsx` (10 casos, decisão CP-4.0a). **Documentos (somente acréscimos):** `docs/I5B_AUTHORIZATION.md`, `docs/I5B_IMPLEMENTATION_REPORT.md`. Nenhum arquivo de backend, teste Python, dependência, configuração de build, plano ou auditoria anterior alterado. Artefatos ignorados regenerados: `frontend/dist/` e cache em `frontend/node_modules/.vite/`.

### CP-4.7 — Desvios, limitações e dívidas

**Desvios registrados:**

1. Adaptação de 10 casos de `tests/components/routes.test.tsx` (decisão do operador, CP-4.0a); nome do `describe` mantido.
2. O script do CP-3 `scripts/inspect-dist.mjs` retorna `FAILED` por uma ocorrência textual nova não classificada (`https://github.com/ungap/url-search-params.`), classificada manualmente no CP-4.4 como link de documentação em mensagem de erro do React Router. O script e o bundle não foram alterados para contornar a verificação.
3. Primeiras transcrições incorretas no próprio registro (última linha da autorização; contagem de arquivos da RED) corrigidas e documentadas.

**Limitações:**

- Gráficos: as páginas usam somente tabelas e indicadores numéricos dos valores consolidados; Recharts (dependência aprovada) não foi usado, para não sugerir séries temporais que a API não fornece.
- `ExperimentalBanner` (CP-3) deixou de ser usado no cabeçalho, substituído por `EnvironmentStatus`; continua coberto pelos testes do CP-3. `experimental_evaluation = not_evaluated` é exibido no selo "Não avaliado", no detalhe da sessão e em Sobre.
- Os valores técnicos dos selos aparecem no *tooltip* (foco/ponteiro) e em texto para leitores de tela; em toque, o *tooltip* não abre, mas os valores estão em Sobre.
- Reprodução: controles nativos do `<video>`, sem faixa de legendas (gravações sem áudio, I2); compatibilidade de codec/contêiner depende do navegador e só é informada pelo `compatibility_note` do servidor.
- Catálogo em 1280 px com barra lateral exige rolagem horizontal da tabela (região focável).
- Ordem do catálogo é a do servidor (lexicográfica), apresentada como tal.
- Componentes Radix (Dialog, Select, Tooltip) sob `style-src 'self'` não foram exercitados em navegador real com coleta de violações de CSP; a CSP não foi flexibilizada.
- Verificação de ausência de conexões externas em tempo de execução, navegação por teclado em navegador e verificação manual de acessibilidade permanecem para o CP-5.
- Limitações do CP-2 e do CP-3 preservadas sem alteração.

**Dívidas técnicas (sem implementação):** decidir se o classificador de `inspect-dist.mjs` deve aceitar a nova categoria; remover `ExperimentalBanner` se continuar sem uso; barra lateral recolhível (UX-07, fora de escopo).

### CP-4.8 — Parecer do agente

**`PASSED`**, com os desvios e limitações do CP-4.7. Critérios cumpridos: seis grupos de páginas sobre os contratos existentes, sem endpoint novo nem alteração de backend; TDD com RED comportamental (145 falhas) → GREEN → REFACTOR; 1037 testes Python e 321 casos do CP-3 preservados (311 inalterados + 10 adaptados por decisão humana); 155 casos novos (136 + 19 gerados); typecheck e build aprovados; 73 arquivos protegidos, lockfile, `package.json`, `node_modules`, inventário Python, HEAD, versão 0.5.0 e stage preservados. O `FAILED` do script de inspeção vem de uma ocorrência textual documentada e cabe à decisão humana.

**Recomendação para o CP-5** (não iniciado; aguarda autorização específica): validação integrada em navegador real com coleta de console, violações de CSP e requisições de rede (comprovação em tempo de execução de que só há tráfego same-origin); exercitar Dialog/Select/Tooltip sob a CSP; navegação completa por teclado e leitor de tela; zoom e 360 px em dispositivo; decidir a classificação da nova ocorrência no `inspect-dist.mjs`; reprodução com vídeo sintético gerado em CPU apenas se autorizado.

## CP-4 — Encerramento arquitetural (decisão humana, 2026-12-11)

**Fonte:** decisão do operador humano, transcrita sem reexecução de testes ou build. Os resultados abaixo são as evidências observadas pelo agente no CP-4.5, aceitas pelo operador; não foram reproduzidas neste registro.

**Decisão:** CP-4 **`APPROVED WITH DOCUMENTED LIMITATIONS`**. Preservam-se o parecer `PASSED` original do implementador (CP-4.8) e o resultado `FAILED` do script `scripts/inspect-dist.mjs` (CP-4.4); a execução da ferramenta não é reclassificada retroativamente.

### Resolução arquitetural da ressalva do bundle

A ocorrência textual nova `https://github.com/ungap/url-search-params.` em `assets/index-Dk9VRKjY.js` é aceita conforme a classificação reportada (link de documentação em mensagem de erro do React Router, não buscado). O script permanece inalterado e seu resultado `FAILED` fica registrado como observado; a revisão do classificador é pendência do CP-5.

### Decisões

| ID | Decisão |
| --- | --- |
| CP4-D01 | Confirmada a adaptação autorizada dos dez testes de rotas (CP-4.0a). |
| CP4-D02 | Aceita a nova ocorrência textual de URL do React Router, conforme a classificação reportada. |
| CP4-D03 | Revisão do classificador de `inspect-dist.mjs` mantida como pendência do CP-5; script não alterado neste encerramento. |
| CP4-D04 | Aceita a apresentação por tabelas, sem exigir gráficos. |
| CP4-D05 | Documentada a limitação do *tooltip* em telas de toque. |
| CP4-D06 | Rolagem horizontal do catálogo a ser avaliada durante a validação de UX. |
| CP4-D07 | Preservadas a CSP atual e a pendência de validação em navegador. |
| CP4-D08 | Barra lateral recolhível mantida fora do escopo. |
| CP4-D09 | `ExperimentalBanner` sem uso registrado como dívida técnica não bloqueante. |
| CP4-D10 | CP-4 encerrado arquiteturalmente. |

### Baseline aceita

| Item | Valor |
| --- | --- |
| Testes Python | 1037 aprovados em 8.80s |
| Testes frontend | 476 aprovados: 311 preservados sem alteração + 10 adaptados mediante autorização + 136 novos + 19 casos parametrizados adicionais |
| Total | 1513 testes |
| Typecheck | aprovado |
| Build | aprovado e reprodutível nas duas execuções reportadas |
| axe-core | 28 cenários sem violações detectadas |
| Arquivos protegidos | 73 hashes preservados |
| Dependências | 122 pacotes Python; 28 dependências diretas frontend; lockfile intacto |
| HEAD / versão | `c641e56` / 0.5.0 |

### Limitações e etapas futuras

| Limitação | Etapa |
| --- | --- |
| Classificador de `inspect-dist.mjs` não reconhece a nova ocorrência (`FAILED` preservado) | CP-5 (CP4-D03) |
| Ausência de conexões externas em tempo de execução não comprovada (inspeção apenas estática) | CP-5 |
| CSP sem validação em navegador real; Radix (Dialog, Select, Tooltip) não exercitado sob a política | CP-5 (CP4-D07) |
| Rolagem horizontal do catálogo a 1280 px | validação de UX no CP-5 (CP4-D06) |
| *Tooltip* dos selos não abre em toque; valores técnicos disponíveis em Sobre e para leitores de tela | documentada (CP4-D05) |
| Apresentação por tabelas, sem gráficos | aceita (CP4-D04) |
| `ExperimentalBanner` sem uso | dívida técnica não bloqueante (CP4-D09) |
| Barra lateral recolhível | fora do escopo (CP4-D08) |
| Acessibilidade verificada apenas por testes automatizados; leitor de tela, teclado em navegador e zoom não verificados | CP-5 |
| Limitações do CP-2 e do CP-3 | preservadas integralmente |

Não se declara conformidade integral WCAG, segurança integral da CSP nem ausência comprovada de conexões externas em tempo de execução. A auditoria independente permanece pendente.

### Encerramento

CP-4 arquiteturalmente encerrado em 2026-12-11 (CP4-D10). CP-5, AUDIT, CLOSE e I6 permanecem não autorizados; aguarda-se autorização humana específica para o CP-5. Nenhum código, teste, script, configuração, dependência ou planejamento foi alterado neste registro; nenhuma operação de versionamento realizada.

## CP-5 — Validação integrada autorizada (2026-12-11)

### CP-5.0 — Abertura e baseline

Autorização do operador registrada antes da execução das suítes. `main` em `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`, acompanhando `origin/main` conforme a referência local. Alterações preexistentes em `.gitignore`, `cli.py`, `dashboard_api.py` e `dashboard_server.py`; quatro documentos do I5b, frontend e `tests/test_dashboard_static.py` ainda não rastreados. Node v22.18.0, npm 10.9.3, Chrome 150.0.7871.186. SHA-256 observado do lockfile igual ao aprovado. Resultados e snapshots locais em `/tmp/neuropilot-cp5`.

A execução única de pytest com o comando autorizado, sob `timeout -k 5s 45s`, parou após 57 marcadores de aprovação e terminou com código 124, sem resumo. Mesma posição histórica anterior a `test_health`, sem diagnóstico causal conclusivo. Resultado **INCOMPLETE**. Execução complementar solicitada ao operador no terminal nativo.

A suíte frontend existente passou em 23 arquivos, 476 testes (15,65 s). Typecheck passou. Inventário inicial com 122 pacotes Python e 28 dependências diretas frontend; `pip check` retornou `No broken requirements found.` e `npm --offline --ignore-scripts ls --all --json` retornou 0.

### CP-5.1 — Bundles e classificador

Dois builds iniciais com `npm --offline --ignore-scripts run build` retornaram 0 e produziram listas SHA-256 idênticas. A execução inicial do classificador retornou 1, `FAILED`, exclusivamente pelo diagnóstico do polyfill do React Router já aceito em CP4-D02. Esse resultado e os registros históricos continuam preservados.

A revisão restringe o reconhecimento por URL literal, tipo de artefato e contexto da ocorrência. O agrupamento inclui a classificação, de modo que repetir a mesma URL em outro contexto continue produzindo falha. O detector passou a reconhecer esquemas explícitos com endereços locais e IPs. Assim apareceram duas bases `http://localhost` já existentes no código do React Router, classificadas apenas nos contextos de resolução de URL observados. Os testes locais do classificador passaram 13/13. O executor isolado padrão do Node e o subprocesso do primeiro desenho de teste receberam bloqueio do sandbox; a regressão final usa a função de inspeção do próprio script, em processo único, sobre diretórios temporários.

### CP-5.2 a CP-5.4 — Impedimentos de execução

O Chrome existente, iniciado por Playwright com perfil temporário, encerrou com SIGTRAP. O Crashpad informou `setsockopt: Operation not permitted (1)`. Independentemente, `socket.socket(AF_INET, SOCK_STREAM)` retornou `PermissionError: [Errno 1] Operation not permitted`, antes do bind. Uma tentativa real de executar o teste Playwright de `/about` confirmou essa falha na construção de `DashboardServer`, antes de abrir a página. A autorização vigente exige trabalho no sandbox. Não houve escalonamento.

Artefatos disponíveis em `/tmp/neuropilot-cp5/`: logs de build, typecheck, Vitest, pytest, listagem e tentativa Playwright, lançamento Chrome e JSON de inspeção antes/depois. A tentativa E2E produziu contexto de erro, sem capturas de tela ou observações de runtime.

### CP-5.1 — Resultado final observado

**PASSED.** Dois builds finais, após a preparação dos testes, reproduziram os quatro artefatos byte a byte e coincidiram com a primeira dupla. O scanner Tailwind chegou a gerar uma regra adicional a partir do valor literal da configuração Playwright. Um escape na configuração do teste preservou o valor recebido pelo Playwright e o CSS original. Nenhum arquivo funcional ou configuração de build foi alterado.

| Artefato | Bytes | SHA-256 |
| --- | ---: | --- |
| `index.html` | 691 | `830bc22a99309339c18618099f87ff7f5e6f9b83c91af2588fafefdcd69ff0a2` |
| `assets/favicon.svg` | 423 | `75b13c063fa610e5b73f3bc7950e2aef12eba367a793b8787718e6a228f21732` |
| `assets/index-CzjV80i5.css` | 28.309 | `89b0011427d63be79c82d3b3f1b028b7fcdcac375c660c96f252af5008e22d4d` |
| `assets/index-Dk9VRKjY.js` | 462.164 | `56fe780b4c883154b1be123a1c87f9345d0945f82ddd7a5c11bda8929a6782fe` |

O CSS deu 6,72 kB gzip e o JS 143,65 kB gzip na saída do Vite. `node frontend/scripts/inspect-dist.mjs` retornou 0. Os 4 arquivos passaram pela allowlist. O build observado não contém scripts inline, *source maps* públicos ou referências de carregamento externo identificadas pelo script. Foram listadas 28 ocorrências textuais classificadas: 20 identificadores XML, 2 diagnósticos React, 3 diagnósticos React Router, 1 licença Tailwind e 2 bases locais para resolução de URL do React Router. As categorias de biblioteca dependem do texto e contexto concreto do build. A ferramenta busca literais e não cobre URLs construídas dinamicamente nem toda atividade de rede.

### CP-5.2 a CP-5.4 — Cobertura disponível e lacunas

A verificação manual em processo com os módulos reais confirmou três grupos de invariantes sintéticas: (1) dois manifestos administrativos válidos e um inválido, filtros e paginação por `DashboardService`; (2) ausência de relatório e mídia bloqueada com motivo “sessão sem vídeo registrado”, `experimental_evaluation = not_evaluated` e os três manifestos íntegros após a leitura; (3) dez padrões configurados e leitura confinada dos quatro artefatos com `_read_static`. Diretórios de sessões e estáticos estavam separados; os quatro arquivos públicos eram regulares, cada um com um único hard link. Essas observações foram realizadas sem servidor HTTP ou navegador. Evidência em `smoke.log` e reprodutor sintético local em `smoke.py`, no diretório temporário do CP-5.

A listagem Playwright encontrou 31 casos em um arquivo. A suíte preparada cobre início direto e recarga das dez rotas, navegação, catálogo, filtros e paginação, respostas de erro/ausência/contrato inválido, observação de cancelamento, contratos HTTP, temas, Tooltip, Dialog móvel, foco, movimento reduzido, medidas de transbordamento, reflow a 320 px CSS e 12 execuções planejadas de axe-core no catálogo. Ela usa a API real em loopback e interceptações sintéticas pontuais para simular estados do cliente. O filtro administrativo usa `<select>` nativo. O Radix Select não aparece na interface operacional examinada. A validação de zoom nativo, a leitura de tela com Orca (executável instalado), a matriz visual renderizada, o contraste em navegador e a rolagem por teclado continuam pendentes. O reflow a 320 px CSS planejado aproxima a largura disponível com zoom, mas não exercita zoom nativo.

A instrumentação preparada registra console, exceções, eventos `securitypolicyviolation`, requests, falhas, respostas e conclusões. Intercepta HTTP e WebSocket fora da origem aprovada, com eventos distintos para tentativa e bloqueio; os eventos de conclusão são independentes. Uma violação CSP pode ocorrer antes da interceptação de rede. A instrumentação de página/contexto não cobre por si só DNS, tráfego de fundo do navegador, extensões, conexões de outros processos ou todas as atividades internas do Chrome. Service Workers ficam bloqueados no contexto de teste. Nenhuma página foi carregada nesta execução. Contagens de requisições externas **tentadas, bloqueadas e concluídas: indisponíveis**. Eventos de CSP, console e exceções: indisponíveis. Os contratos Host, Origin, Sec-Fetch-Site, GET/HEAD e no-store foram preservados no código e têm casos E2E preparados, sem observação HTTP nesta etapa. Nenhuma conclusão ampla de segurança ou WCAG é emitida.

A tentativa Playwright está em `/tmp/neuropilot-cp5/playwright-attempt.log` e no contexto de erro em `/tmp/neuropilot-cp5/playwright/`. A configuração final anexa JSON e capturas sintéticas ao relatório Playwright em `NEUROPILOT_E2E_OUTPUT`. Nenhuma captura foi produzida aqui. Sem fixture genérica de mídia previamente autorizada, a reprodução efetiva permanece não validada. A interface de mídia indisponível também não chegou a ser renderizada neste sandbox.

| Impedimento ou achado | Impacto | Reprodução |
| --- | --- | --- |
| Sandbox recusa socket IPv4 | Bloqueador de validação CP-5.2–CP-5.4 | `socket.socket(AF_INET, SOCK_STREAM)` ou teste Playwright de `/about`; falha antes do bind |
| Chrome encerra no Crashpad com SIGTRAP | Bloqueador de validação CP-5.2–CP-5.4 | `chromium.launch` com `executablePath: "/usr/bin/google-chrome"` no sandbox; log `chrome-probe.log` |
| Pytest interrompido após 57 aprovações | Bloqueador da reprodução CP-5.0 | comando autorizado sob timeout de 45 s; caso 58 na coleta é `tests/test_dashboard_api.py::test_health` |
| Regra Tailwind adicionada durante preparo dos testes | Impacto baixo no artefato intermediário, resolvido em configuração de teste | build com valor literal da política de Service Workers na configuração; comparação CSS em arquivos do diagnóstico `scan-probe` |

Nenhum defeito funcional do dashboard foi confirmado pelo navegador. A ausência de evidência de runtime mantém em aberto possíveis incompatibilidades de CSP ou UX.

### CP-5.5 — Consolidação e veredito

| Área | Resultado |
| --- | --- |
| CP-5.0 | **INCOMPLETE**. Git, versões, inventários, typecheck e frontend conferidos. Python coletou 1037, com execução parcial de 57 marcadores de aprovação. |
| CP-5.1 | **PASSED**. Build final reproduzível em duas execuções, bytes do build inicial preservados, classificador final aprovado. |
| CP-5.2 | **INCOMPLETE**. Playwright e DashboardServer bloqueados antes de uma página executar. |
| CP-5.3 | **INCOMPLETE**. CSP preservada, instrumentação preparada e sem evidência de runtime. |
| CP-5.4 | **INCOMPLETE**. Sem axe-core em Chrome, capturas ou verificação visual/assistiva. |
| CP-5.5 | **INCOMPLETE**. Preservação documental, hashes, dependências, Git e verificação manual das fixtures conferidos. Pós-condições integradas dependem da execução complementar. |
| **CP-5 geral** | **INCOMPLETE** |

Contagem sem duplicação: **Python** 1037 coletados, 57 aprovações parciais, suíte incompleta; **frontend** 476 aprovados em 23 arquivos, incluindo os 28 cenários axe-core preexistentes em jsdom; **classificador** 13 aprovados, executados com `node frontend/scripts/inspect-dist.test.mjs`; **Playwright** 31 descobertos, 1 tentativa bloqueada em preparação, 0 aprovados; **axe-core em Chrome** 12 cenários previstos, 0 executados; **verificações manuais de integração sem HTTP** 3 grupos de invariantes descritos acima. A coleta isolada usou `--collect-only` e retornou `1037 tests collected`. Nenhuma das reexecuções de build foi contabilizada como testes.

`HEAD` permaneceu em `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`, branch `main`, versão 0.5.0. Stage vazio e `git diff --check HEAD` com retorno 0. Os 73 hashes protegidos históricos conferiram; a comparação antes/depois inclui ainda o frontend funcional e os testes preexistentes. Os snapshots e inventários de 122 pacotes Python e 240 manifestos Node ficaram idênticos entre início e fim. `npm ls` offline e `pip check` aprovados. `package.json` preservado em `a1f13b6bbde211f163c3bb44232e5a6cb52953e3b560525ec8ddf43b84ab826a`, lockfile preservado em `b2bd0ea538fc12a17eb1f14e6314b955f42b6e65731a7850ae7ed2bac6f5ef3a`. O `dist/` e o ambiente Node permanecem ignorados. As tentativas de servidor e Chrome terminaram, a suíte Python limitada encerrou e as raízes temporárias de sessões foram limpas. Os logs e snapshots permanecem em `/tmp/neuropilot-cp5/`.

Arquivos modificados nesta etapa: `docs/I5B_AUTHORIZATION.md`, `docs/I5B_IMPLEMENTATION_REPORT.md`, `frontend/scripts/inspect-dist.mjs`. Arquivos criados: `frontend/scripts/inspect-dist.test.mjs`, `frontend/playwright.config.ts`, `frontend/tests/e2e/dashboard.spec.ts`, `frontend/tests/e2e/dashboard_fixture.py`. Nenhuma instalação ou operação de versionamento.

Para complemento sob decisão humana no terminal nativo:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 neuropilot/bin/python -m pytest -q -W error -p no:cacheprovider
cd frontend
NEUROPILOT_E2E_OUTPUT="$(mktemp -d /tmp/neuropilot-cp5-native.XXXXXX)" npm --offline --ignore-scripts run test:e2e
```

Recomenda-se encaminhar o conjunto à auditoria independente após consolidar as evidências complementares e obter a autorização específica. Este registro encerra a execução do agente no CP-5 e aguarda decisão humana.

## CP-5 — Consolidação da execução nativa do operador

**Veredito nativo: FAILED.** O resultado **INCOMPLETE** da execução original no sandbox permanece registrado. Nesta consolidação, o agente inspecionou exclusivamente as evidências sintéticas existentes e não reexecutou testes ou build. Fonte do Playwright: `/tmp/neuropilot-cp5-native.EQOMT0/results.json`, seus anexos e os 12 `error-context.md` referenciados.

| Grupo | Resultado | Proveniência |
| --- | --- | --- |
| Python | 1.037/1.037, 9,18 s, retorno 0 | Operador |
| Frontend | 476/476 | Operador. Inclui os testes axe-core preexistentes em jsdom. |
| Classificador | 13/13 | Operador |
| Playwright funcional e contratos | 19/19 | Anexos da execução nativa. Dez rotas com acesso direto e atualização, catálogo e navegação, carregamento e cancelamento, quatro respostas simuladas, contratos HTTP e 404, tema do sistema e Tooltip, valores ausentes, manifesto inválido e reflow a 320 px CSS. |
| Playwright UX/CSP/axe-core | 0/12. Seis falhas CSP e seis falhas axe-core. | Anexos da execução nativa. O axe-core executou nos 12 cenários, com seis listas vazias e seis com uma violação `serious`. |
| Playwright total | 19 aprovados, 12 falhos, 28,2 s, retorno 1 | Contagem e duração confirmadas em `results.json`. Retorno fornecido pelo operador. |
| Total acumulado | **1.545 aprovados de 1.557 casos executados** | Os cenários axe-core já integram seus respectivos grupos de testes. |

### Eventos observados e achados

Os 31 anexos `observacao.json` registram 226 eventos de requisição, 218 de resposta (216 × 200, 1 × 404, 1 × 503), 196 de conclusão e 10 de falha (9 × `ERR_ABORTED` e 1 × `ERR_FAILED` no cenário offline induzido). São contagens de eventos distintos. Houve **zero requisições externas tentadas, zero bloqueadas e zero concluídas na instrumentação registrada**, e zero exceções JavaScript `pageerror` registradas. Houve nove mensagens de console de nível erro: seis violações de CSP, uma falha de rede induzida e as respostas 404 e 503 exercitadas pelos testes.

- **CP5-F01 — CSP, bloqueador de validação.** Seis eventos idênticos `style-src-elem`, `blocked: inline`, `disposition: enforce`, um por cenário de 360, 640 e 768 px em ambos os temas, nos casos que exercitam o menu móvel. O console confirma o bloqueio pela política `style-src 'self'`. O menu aparece aberto na captura inspecionada de 360 px em tema escuro. Os anexos não identificam o elemento ou a origem do estilo com precisão suficiente para atribuí-lo a Radix. A associação permanece hipótese. Recomenda-se, mediante autorização, isolar a operação que insere o estilo e corrigir a incompatibilidade preservando a CSP.
- **CP5-F02 — Nome acessível, impacto `serious` segundo axe-core.** A regra `label-content-name-mismatch` identificou um nó por cenário em 1024, 1280 e 1366 px, em ambos os temas. O alvo é o link da identidade visual da barra lateral com `href="/"`. Os contextos exibem os textos “NeuroPilot” e “Local Observability Studio” e o nome acessível declarado “NeuroPilot — Local Observability Studio: ir para a visão geral”. O diagnóstico do axe aponta que o texto do elemento não está incluído no nome conforme a regra. Recomenda-se, mediante autorização, alinhar o nome ao texto visível e revalidar a regra e a navegação por teclado.

### Dimensões e capturas

Medidas em pixels CSS, iguais nos dois temas em cada largura. A coluna tabela mede sua extensão rolável e a coluna região mede a área que a contém.

| Viewport | Página | Tabela | Região | Excedente local |
| ---: | ---: | ---: | ---: | ---: |
| 360 | 360 | 992 | 286 | 706 |
| 640 | 640 | 992 | 550 | 442 |
| 768 | 768 | 992 | 678 | 314 |
| 1024 | 1024 | 992 | 662 | 330 |
| 1280 | 1280 | 992 | 918 | 74 |
| 1366 | 1366 | 1004 | 1004 | 0 |

A página não apresentou transbordamento horizontal nas medidas registradas. A rolagem ficou localizada na região da tabela de 360 a 1280 px. As 24 capturas PNG estão incorporadas em `results.json`, incluindo 12 catálogos, seis menus móveis abertos, quatro estados de resposta, mídia indisponível e reflow. A inspeção visual pontual confirmou a gaveta escura a 360 px e o catálogo escuro a 1024 px. `layout.json` registra `reduce: true` nos 12 cenários. Nos três casos desktop rotulados Escuro, as cores computadas do `body` coincidem com as do tema Claro. A captura desktop escura examinada mostra a interface escura. Assim, a amostra de cores do `body` não representa com segurança os elementos renderizados. Permanece pendente uma verificação abrangente de contraste, além de zoom nativo, leitor de tela e reprodução efetiva de mídia.

### Limites e vereditos atualizados

A observação cobre os eventos de página e contexto registrados e as interceptações configuradas. DNS, tráfego de fundo do navegador, extensões, outros processos e atividades internas do Chrome ficam fora dessa evidência. Um bloqueio CSP pode ocorrer antes de surgir um evento de rede. As contagens não demonstram segurança integral ou conformidade WCAG. As respostas observadas pelo navegador não incluem os controles HTTP exercitados diretamente pelo cliente do teste de contratos. A integridade das fixtures ao fim da execução nativa não tem snapshot independente anexado à evidência autorizada.

| Subcheckpoint | Veredito consolidado |
| --- | --- |
| CP-5.0 | **PASSED**. Reprodução Python fornecida pelo operador completa a baseline antes parcial. |
| CP-5.1 | **PASSED**. Mantida a evidência anterior de build reproduzível e inspeção aprovada. |
| CP-5.2 | **PASSED** para o conjunto funcional executado. Reprodução efetiva de mídia permanece não validada. |
| CP-5.3 | **FAILED** por CP5-F01. Contratos HTTP exercitados passaram. |
| CP-5.4 | **FAILED** por CP5-F02. As seis execuções móveis também falharam por CSP. |
| CP-5.5 | **PASSED** para a consolidação documental dos resultados e limites disponíveis. |
| **CP-5 geral** | **FAILED** na execução nativa. |

Recomenda-se decisão humana sobre a autorização de uma rodada limitada aos achados e posterior revalidação direcionada, seguida da matriz completa do CP-5. Nesta consolidação, somente este relatório recebeu um acréscimo. HEAD `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`, versão 0.5.0 e stage vazio foram preservados. AUDIT, CLOSE e I6 aguardam autorização específica.

## CP-5H — Consolidação documental

O [relatório de hardening](I5B_HARDENING_REPORT.md) registra a correspondência do hash do estilo bloqueado, as correções presentes e a classificação dos erros induzidos. Neste registro intermediário, o CP-5H estava **INCOMPLETE** e aguardava validação final no terminal nativo. O resultado final consta na seção seguinte. Os vereditos anteriores do CP-5 foram preservados.

## Estado vigente — CLOSE documental do I5b

**I5b encerrado documentalmente, versão 0.5.0. CP-5H final: PASSED. Auditoria independente: APPROVED**, aceita pelo operador. O CP-5 no sandbox (**INCOMPLETE**), a execução nativa pré-hardening (**FAILED**, 19/31) e a consolidação intermediária CP-5H (**INCOMPLETE**) continuam registrados acima.

O auditor reproduziu diretamente **1.530 testes**: Python **1.037/1.037**, frontend **480/480** e classificador **13/13**. O operador executou **32/32 Playwright** em Chrome, em 14,006 s, com artefatos inspecionados pelo auditor. O executável Chrome estava indisponível no sandbox da auditoria. **Total acumulado: 1.562 aprovações**, sem duplicação dos cenários axe-core. Typecheck, inspeção estática e reprodutibilidade de quatro artefatos foram verificados pelo auditor.

Na execução pós-hardening, o auditor confirmou a resolução de CP5-F01 e CP5-F02 e a classificação de CP5-F03. Nos 32 casos nativos observados, houve zero violações CSP, zero exceções JavaScript e zero tentativas, bloqueios ou conclusões externas registrados. Os três erros de console foram intencionais (falha de rede induzida, HTTP 503 sintético e rota inexistente 404). Os 13 cenários axe-core em Chrome não detectaram violações no escopo exercitado.

**Limitações aceitas:** cronologia TDD parcialmente documentada; Playwright inspecionado pelo auditor sem reprodução no seu sandbox; reprodução efetiva de mídia sem validação; leitor de tela e zoom nativo sem validação integral; amostragem parcial de contraste renderizado; nenhuma declaração de conformidade integral WCAG. A instrumentação de contexto não cobre integralmente DNS, tráfego de fundo e outras atividades fora do contexto Playwright. O diretório indicado em `--static-dir` deve conter exclusivamente artefatos públicos do build, ficar separado da raiz de sessões e estar livre de arquivos privados e de vínculos com eles. Permanecem as limitações de ancestrais/TOCTOU, sobreposição e hard links do CP-2.

A reconciliação documental resolve I5B-01. I5B-02 e I5B-03 ficam como dívidas técnicas aceitas, e as limitações de I5B-04 e premissas de I5B-05 ficam preservadas. `experimental_evaluation` permanece `not_evaluated`. O versionamento aguarda autorização humana específica; I6 permanece fora da autorização. [Decisão humana](I5B_AUTHORIZATION.md#decisão-humana--close-documental-do-i5b) · [Auditoria](I5B_AUDIT.md).

**Verificação do CLOSE:** 329 caminhos relativos e 29 fragmentos Markdown conferidos nos onze documentos. Os 73 hashes do snapshot histórico conferiram antes das edições. Sete pertencem a documentos autorizados no CLOSE e os outros 66 permaneceram idênticos. A comparação da árvore de trabalho antes e depois confirmou 167 arquivos elegíveis inalterados e somente os onze documentos autorizados modificados nesta etapa. Os quatro artefatos do build existente conferiram com os hashes da auditoria. `git diff --check HEAD` passou, o stage permaneceu vazio e `main` conservou HEAD `c641e562f3e42ca2d0ca48f87420d1d9e6f5e274`. Os resultados de testes mantêm as atribuições ao auditor e ao operador registradas acima.

## Metadados finais 0.6.0 do I5b

A versão vigente dos metadados na árvore de trabalho é **0.6.0**, conforme a [decisão humana](I5B_AUTHORIZATION.md#decisão-humana--metadados-finais-060-do-i5b). O CLOSE e os resultados auditados acima registram a baseline histórica **0.5.0**. A atualização altera somente os campos de versão da aplicação e do projeto frontend, sem release em Git.

A execução dirigida de `tests/test_report.py::test_v3_completed_session_produces_canonical_json_and_derived_markdown` retornou **1 falha** na asserção literal de 0.5.0, pois o gerador acompanha a versão vigente 0.6.0. O teste foi preservado conforme a autorização. As 1.562 aprovações pertencem à baseline auditada 0.5.0. A verificação dos metadados 0.6.0 confirmou que o lockfile mudou somente na versão raiz e na versão do pacote raiz, preservando todos os demais bytes.

Em autorização posterior, o operador aprovou atualizar exclusivamente a expectativa literal desse teste para **0.6.0** como consequência do versionamento. A asserção tripla continua exigindo que `execution.generator_version`, `__version__` e o literal da versão vigente sejam iguais. A mesma execução dirigida em fixture sintética passou: **`1 passed in 0.18s`**, retorno 0. O código funcional e os resultados históricos permaneceram preservados.
