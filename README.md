<div align="center">
  <p><strong>English</strong> · <a href="README.pt-BR.md" hreflang="pt-BR">Português (Brasil)</a></p>
  <img src="frontend/public/assets/favicon.svg" width="64" height="64" alt="NeuroPilot radar mark">
  <h1>NeuroPilot</h1>
  <p><strong>Local Observability Studio</strong></p>
  <p>Record, verify, and review manual simulator sessions on your machine.</p>
  <p>
    <img src="docs/assets/brand/version.svg" alt="Current version: 0.6.0">
    <a href="docs/I5B_AUDIT.md"><img src="docs/assets/brand/audit.svg" alt="Independent I5b audit: approved"></a>
    <a href="#quality-and-testing"><img src="docs/assets/brand/baseline.svg" alt="Audited 0.5.0 baseline: 1,562 passing tests"></a>
  </p>
  <p><a href="#quick-start">Quick start</a> · <a href="#architecture">Architecture</a> · <a href="#screenshots">Screenshots</a> · <a href="#documentation">Documentation</a> · <a href="#future-direction">Future direction</a></p>
  <img src="docs/assets/screenshots/catalog-dark.png" width="1000" alt="NeuroPilot dashboard in dark mode with session filters, a paginated catalog, and integrity and resource links for synthetic sessions">
  <p><sub>Dark theme · administrative catalog with synthetic fixtures from the audited 0.5.0 build.</sub></p>
</div>

## From capture to evidence

NeuroPilot keeps video, machine telemetry, and technical reports together for manually operated civilian sports simulators. Everything stays local, and the dashboard serves a read-only view on loopback.

| Workflow | What you can do |
| --- | --- |
| **Capture** | Record a confirmed X11 region and track CPU, RAM, GPU, and storage. |
| **Verify** | Check video integrity and completeness offline, and consolidate evidence in JSON and Markdown reports. |
| **Review** | Filter sessions, inspect resource and integrity results, and check media availability in the browser. |

## Quick start

Python **3.12.3** with `venv`, Node.js **22.18.0**, npm **10.9.3**, and a local browser. The dashboard can start with an empty catalog and needs no recording tools or GPU.

Run from the repository root. Skip environment creation if `neuropilot/` already exists. If dependencies and a build are already available, go straight to **Run**.

### Install

```bash
python3.12 -m venv neuropilot
neuropilot/bin/python -m pip install -r requirements-dashboard.txt
(
  cd frontend
  PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm ci --ignore-scripts --strict-peer-deps --engine-strict --no-audit --no-fund
)
```

### Build

```bash
npm --prefix frontend --offline --ignore-scripts run build
```

### Run

```bash
sessions_dir="$(mktemp -d)"
PYTHONPATH=src neuropilot/bin/python -m neuropilot_local dashboard \
  --root "$sessions_dir" \
  --static-dir frontend/dist
```

Open **<http://127.0.0.1:8765>** and select **Sessions** (`Sessões`). Stop with **Ctrl+C**. Keep `--static-dir` separate from the session root and limited to public build files, with no private data or links to it.

For the other CLI commands, run `PYTHONPATH=src neuropilot/bin/python -m neuropilot_local --help`.

## Screenshots

<div align="center">
  <img src="docs/assets/screenshots/catalog-light.png" width="690" alt="Light-theme session catalog showing filters and synthetic session rows">
  <img src="docs/assets/screenshots/mobile-navigation.png" width="170" alt="Dark-theme mobile dashboard with the navigation drawer open and the Sessions item selected">
</div>

Light-theme catalog and responsive navigation, captured from the same synthetic Playwright run as the hero. [Screenshot inventory](docs/assets/README.md)

## Architecture

```mermaid
flowchart LR
    CLI["Python CLI"] --> Capture["Capture and resource sampling"]
    CLI --> Analyze["Offline integrity checks"]
    CLI --> Reports["Report builder"]
    Capture --> Files[("Local session folders")]
    Analyze -->|Reads video and writes quality evidence| Files
    Reports -->|Reads evidence and writes reports| Files
    Files -->|Read-only session data| API["FastAPI on loopback"]
    Build["Compiled frontend"] -->|Explicit static directory| API
    API -->|Same-origin UI and API| UI["Browser dashboard"]
```

**Backend:** Python, FastAPI, Pydantic, and Uvicorn. **Frontend:** React, TypeScript, Vite, and Tailwind CSS. Session folders hold MKV media, versioned JSON and JSONL, and Markdown reports. FFmpeg, FFprobe, psutil, and `nvidia-smi` supply capture, inspection, and telemetry. The server applies origin checks, a restrictive CSP, and `Cache-Control: no-store`. [Architecture reference](docs/ARCHITECTURE.md)

## Quality and testing

**1,562 passing tests on the audited 0.5.0 baseline**, before the move to 0.6.0. The auditor reproduced **1,530** (1,037 Python, 480 frontend, and 13 classifier tests) and inspected **32 Playwright tests** run by the operator in Chrome.

Python tests use pytest. Frontend checks use Vitest, React Testing Library, axe-core, and Playwright. The I5b audit was **APPROVED** with **0 critical, 0 high, 0 medium, 3 low, and 2 informational** findings. [Audit scope and limitations](docs/I5B_AUDIT.md)

## Engineering methodology

```mermaid
flowchart LR
    A["Human authorization"] --> B["Architecture"]
    B --> C["Implementation"]
    C --> D["Testing"]
    D --> E["Independent audit"]
    E --> F["Human approval"]
```

The Harness Engineering workflow gives the developer control over scope and approval. ChatGPT supports planning, Claude Code and Codex handle scoped delivery tasks, and Gemini has served as an independent reviewer. [Development record](docs/DEVELOPMENT_LOG.md)

## Future direction

**Proposed direction: Local Machine Learning Observability & Experimentation Platform.** The session and evidence model could support forecasting, regression, classification, recommendations, LLM evaluation, and statistical experimentation. MLflow integration remains a proposal. [Roadmap](ROADMAP.md)

## Documentation

| Document | What it covers |
| --- | --- |
| [Roadmap](ROADMAP.md) | Delivered increments and project direction |
| [Architecture](docs/ARCHITECTURE.md) | Components, storage contracts, and security boundaries |
| [Requirements](docs/REQUIREMENTS.md) | Approved MVP scope and acceptance criteria |
| [Development log](docs/DEVELOPMENT_LOG.md) | Decisions, evidence, and increment history |
| [I5b plan and authorization](docs/I5B_PLAN.md) · [Decisions](docs/I5B_AUTHORIZATION.md) | Dashboard checkpoints and operator approvals |
| [Implementation](docs/I5B_IMPLEMENTATION_REPORT.md) · [Hardening](docs/I5B_HARDENING_REPORT.md) · [Audit](docs/I5B_AUDIT.md) | Dashboard delivery, validation, and accepted findings |

## Limitations

- Recording targets Linux/X11 with FFmpeg and NVENC. Browser playback depends on container and codec support. Effective media playback was outside the audited browser validation.
- The dashboard displays technical evidence. Experimental evaluation remains `not_evaluated`.
- Screen-reader use, native browser zoom, and full WCAG conformance remain unverified. The network observations cover the instrumented browser context.

## Author

**Felipe Gustavo Sembay**
