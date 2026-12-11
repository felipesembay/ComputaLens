<div align="center">
  <p><strong>English</strong> · <a href="README.pt-BR.md" hreflang="pt-BR">Português (Brasil)</a></p>
  <img src="docs/assets/brand/hero.svg" width="1000" alt="ComputaLens — Measure what performance costs. Computational Observability &amp; ML Efficiency.">
  <p>
    <img src="docs/assets/brand/version.svg" alt="Current version 0.6.0">
    <a href="docs/I5B_AUDIT.md"><img src="docs/assets/brand/audit.svg" alt="Independent I5b audit approved"></a>
    <img src="docs/assets/brand/baseline.svg" alt="1,562 passing tests on version 0.5.0">
  </p>
  <p><a href="#quick-start">Quick start</a> · <a href="#architecture">Architecture</a> · <a href="#research-direction">Research direction</a></p>
</div>

## What did that result cost?

Two models can reach the same accuracy while consuming different amounts of memory and compute time. For researchers and engineers choosing between experiments, the cost of a result and the ability to reproduce it matter alongside the score.

**ComputaLens 0.6.0** puts the measurement side of that vision to work today. Its current domain is manually operated civilian sports simulators. Each session has a local record of what ran, what the machine consumed, and which technical checks the artifacts passed. Open the read-only dashboard to explore that evidence.

![Historical dashboard with session filters, integrity links and report availability](docs/assets/screenshots/catalog-dark.png)

*Interface reference from the audited 0.5.0 build. The screenshot shows the former NeuroPilot branding and synthetic records.*

## What you can use today

- **Record a session.** Select and confirm an X11 region. The recorder writes MKV video, a versioned manifest, and resource samples for CPU, memory, GPU, and storage.
- **Inspect the evidence.** Offline checks examine the container, streams, decoding, and completeness. Missing evidence stays inconclusive.
- **Review a run.** Filter the catalog, inspect integrity and resource summaries, and check media availability. Exported JSON and Markdown reports bring the evidence together.

## Architecture

![Implemented architecture: local session folders feed the dashboard service, FastAPI and the browser UI](docs/assets/diagrams/architecture.svg)

The Python server serves the React/TypeScript build and its read-only API on the same loopback origin. The browser reads administrative projections. Files remain in the session directory.

![Resource sampling during recording, offline video checks and reports built from saved evidence](docs/assets/diagrams/evidence.svg)

FFmpeg and FFprobe handle video. psutil and available NVIDIA telemetry supply resource measurements. The report builder consolidates stored JSON and JSONL evidence without processing the video again.

## Engineering and independent review

![Human authorization, architecture, implementation, tests, independent audit and human acceptance](docs/assets/diagrams/method.svg)

The historical **0.5.0** administrative baseline received **APPROVED** before the metadata update to **0.6.0**. The auditor reproduced **1,530** tests (1,037 Python, 480 frontend, 13 bundle classifier) and inspected **32** operator-executed Playwright tests. **1,562 passed** in total. Findings comprised **0 critical, 0 high, 0 medium, 3 low and 2 informational**. [Independent audit](docs/I5B_AUDIT.md)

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

The existing `neuropilot_local` module and `neuropilot/` environment names are retained for compatibility.

## Gallery

Light theme and mobile navigation from the same historical synthetic run. Current-brand screenshots await a native capture.

<div align="center">
  <img src="docs/assets/screenshots/catalog-light.png" width="690" alt="Light-theme session catalog showing filters and synthetic session rows">
  <img src="docs/assets/screenshots/mobile-navigation.png" width="170" alt="Dark-theme mobile dashboard with the navigation drawer open and the Sessions item selected">
</div>

## Research direction

![Proposed ML workflow connecting task settings, outcomes, compute costs and optional MLflow integration](docs/assets/diagrams/future.svg)

**Proposed research scope.** Generic experiment tracking and model comparison could connect compute budgets to results in forecasting, regression, classification, recommendation systems, LLM evaluation, and statistical experiments. MLflow is a candidate for a future integration.

## Documentation

| Document | What it covers |
| --- | --- |
| [Roadmap](ROADMAP.md) | Delivered increments and project direction |
| [Architecture](docs/ARCHITECTURE.md) | Components, storage contracts, and security boundaries |
| [Requirements](docs/REQUIREMENTS.md) | Approved MVP scope and acceptance criteria |
| [Development log](docs/DEVELOPMENT_LOG.md) | Decisions, evidence, and increment history |
| [I5b plan and authorization](docs/I5B_PLAN.md) · [Decisions](docs/I5B_AUTHORIZATION.md) | Dashboard checkpoints and operator approvals |
| [Implementation](docs/I5B_IMPLEMENTATION_REPORT.md) · [Hardening](docs/I5B_HARDENING_REPORT.md) · [Audit](docs/I5B_AUDIT.md) | Dashboard delivery, validation, and accepted findings |

[Public identity and validation](docs/REBRANDING_REPORT.md)

## Current limits

- Recording targets Linux/X11 with FFmpeg and NVENC. Browser playback depends on container and codec support. Effective media playback was outside the audited browser validation.
- The dashboard displays technical evidence. Experimental evaluation remains `not_evaluated`.
- Screen-reader use, native browser zoom, and full WCAG conformance remain unverified. The network observations cover the instrumented browser context.

**Author:** Felipe Gustavo Sembay
