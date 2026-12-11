<div align="center">
  <p><strong>English</strong> · <a href="README.pt-BR.md" hreflang="pt-BR">Português (Brasil)</a></p>
  <img src="frontend/public/assets/favicon.svg" width="64" height="64" alt="NeuroPilot radar mark">
  <h1>NeuroPilot</h1>
  <p><strong>Local Observability Studio</strong></p>
  <p>Record manual simulator sessions, monitor resource usage, and review technical evidence on your machine.</p>
  <p>
    <code>Version 0.6.0</code>
    <code>Local-first</code>
    <a href="docs/I5B_AUDIT.md"><code>Independent audit: Approved</code></a>
    <a href="#quality-and-testing"><code>Audited baseline: 1,562 tests</code></a>
  </p>
  <p><a href="#quick-start">Quick start</a> · <a href="#architecture">Architecture</a> · <a href="#documentation">Documentation</a> · <a href="#future-direction">Future direction</a></p>
  <img src="docs/assets/screenshots/catalog-dark.png" width="1000" alt="NeuroPilot dashboard in dark mode with session filters, a paginated catalog, and integrity and resource links for synthetic sessions">
  <p><sub>Dark theme · administrative catalog with synthetic fixtures from the audited 0.5.0 build.</sub></p>
</div>

## Overview

A video file captures what was on screen. Understanding a run also means knowing how it ended, whether the file can be decoded, and what the machine was doing while it ran. NeuroPilot keeps those records together so you can inspect a session and trace the evidence behind its report.

The current application supports manually operated civilian sports simulators. It stores versioned session manifests and artifacts locally and provides a read-only interface for reviewing them.

## Key features

| Capability | What you can do |
| --- | --- |
| Session management | Create administrative records, capture an explicitly confirmed X11 region, and browse sessions by state, report status, or ID. |
| Resource monitoring | Inspect sampled CPU, RAM, GPU, and storage metrics, including missing samples and storage guard decisions. |
| Technical file integrity | Analyze saved video offline for container, stream, decoding, and completeness checks. Missing evidence stays inconclusive. |
| Offline reports | Consolidate manifest, quality, and resource evidence into canonical JSON and derived Markdown. |
| Local dashboard | Review the catalog, session details, integrity, resources, and playback availability through a read-only web interface. |
| Security and privacy | Serve the dashboard on loopback with same-origin requests, a restrictive content security policy, and an explicit public build directory. |
| Reproducibility | Trace technical findings through versioned manifests, recorded settings, artifact checksums, and synthetic regression fixtures. |
| Independent review | Follow the evidence behind the I5b audit and its accepted limitations. [Audit report](docs/I5B_AUDIT.md) |

## Screenshots

<div align="center">
  <img src="docs/assets/screenshots/catalog-light.png" width="690" alt="Light-theme session catalog showing filters and synthetic session rows">
  <img src="docs/assets/screenshots/mobile-navigation.png" width="170" alt="Dark-theme mobile dashboard with the navigation drawer open and the Sessions item selected">
</div>

The desktop and mobile views come from the same synthetic Playwright evidence as the hero image. Overview, Integrity, Resources, and About captures are listed in the [asset inventory](docs/assets/README.md).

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

The CLI records and processes session artifacts. The dashboard reads them through the same local server that serves the compiled UI. The [architecture reference](docs/ARCHITECTURE.md) covers storage contracts, routing, and security boundaries.

### Technology stack

| Layer | Technologies |
| --- | --- |
| Backend | Python 3.12, FastAPI, Pydantic v2, Uvicorn |
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Storage | Local directories, versioned JSON and JSONL, Markdown, MKV media |
| Observability | FFmpeg and FFprobe, psutil, NVIDIA telemetry via `nvidia-smi` when available |
| Testing | pytest, Vitest, React Testing Library, axe-core, Playwright |
| Security | Loopback binding, read-only `GET` and `HEAD`, origin checks, CSP, and `Cache-Control: no-store` |

## Engineering methodology

The project uses a Harness Engineering workflow. The developer defines what an increment may change, and each checkpoint records the tests, evidence, and review needed to approve it.

```mermaid
flowchart LR
    A["Human authorization"] --> B["Architecture"]
    B --> C["Implementation"]
    C --> D["Testing"]
    D --> E["Independent audit"]
    E --> F["Human approval"]
```

ChatGPT supports requirements and architectural planning. Claude Code and Codex take scoped implementation, testing, or documentation tasks. Gemini has served as an independent reviewer. Roles vary by increment, with the audit assigned separately from implementation. The developer owns authorization, native validation, and acceptance. See the [development record](docs/DEVELOPMENT_LOG.md) for individual assignments and evidence.

## Quality and testing

The independent I5b audit returned **APPROVED** for the **0.5.0 baseline**, before the targeted move to 0.6.0.

| Suite | Passed | Evidence |
| --- | ---: | --- |
| Python | 1,037 | Reproduced by the auditor |
| Frontend | 480 | Reproduced by the auditor |
| Bundle classifier | 13 | Reproduced by the auditor |
| Playwright | 32 | Run by the operator in Chrome and inspected by the auditor |
| **Total** | **1,562** | **1,530** reproduced directly and **32** inspected from the native run |

The audit recorded **0 critical, 0 high, 0 medium, 3 low, and 2 informational** findings. The auditor could not reproduce Playwright in its sandbox because the Chrome executable was unavailable there. [Independent audit and scope](docs/I5B_AUDIT.md)

## Quick start

Open the read-only dashboard with an empty catalog. This walkthrough uses no recording tools or GPU.

### Prerequisites

- Python **3.12.3** with `venv` available.
- Node.js **22.18.0** and npm **10.9.3** to build the frontend.
- A local browser. A prebuilt frontend and installed dependencies let you skip installation and build.

### Install

Run these commands from the repository root. If `neuropilot/` already contains your project environment, skip the first line. The frontend install uses the lockfile and disables install scripts and browser downloads.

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

Open **<http://127.0.0.1:8765>** and select **Sessions** (`Sessões`). The catalog starts empty. Use **Ctrl+C** to stop the server. Keep `--static-dir` separate from the session root and limited to public build files, with no private data or links to it.

The public CLI also exposes `validate-config`, `create`, `list`, `show`, `record`, `analyze`, and `report`. Run `PYTHONPATH=src neuropilot/bin/python -m neuropilot_local --help` for command descriptions.

## Future direction

**Proposed product vision: Local Machine Learning Observability & Experimentation Platform.** The session and evidence model could generalize to forecasting, regression, classification, recommendation systems, LLM evaluation, and statistical experimentation. A future MLflow integration could complement the local evidence workflow. These workflows and the integration are proposals. [Roadmap](ROADMAP.md)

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
