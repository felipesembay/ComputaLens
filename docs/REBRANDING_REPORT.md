# ComputaLens public identity · 0.6.0

**Scope.** The public observability product is now ComputaLens. “Measure what performance costs.” is its tagline. Computational Observability & ML Efficiency is its research direction. The delivered dashboard reviews local simulator sessions. Generic experiment tracking, model comparison and MLflow integration remain proposals.

## Inventory and disposition

| Surface inspected | Files or records | Decision |
| --- | --- | --- |
| Public documentation | `README.md`, `README.pt-BR.md`, `ROADMAP.md`, `AGENTS.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`, `docs/assets/README.md`, this report | Bilingual product narrative and navigation. Historical checkpoint reports, development log and independent audits retain their original attribution. |
| Product artwork | Operator’s `frontend/public/assets/computalens-icon.svg` relocated to `docs/assets/brand/computalens-icon.svg`; `frontend/public/assets/favicon.svg` | Byte-identical official SVG served at the existing favicon URL and used by the dashboard. The public build contains one icon. |
| Presentation | `docs/assets/brand/{wordmark-horizontal,wordmark-dark,wordmark-light,hero}.svg`; `docs/assets/diagrams/{architecture,evidence,method,future}.svg` | Local artwork with system typography. Dashed boxes identify proposed ML capabilities. |
| Browser UI and metadata | `frontend/index.html`, `frontend/src/lib/navigation.ts`, `frontend/src/components/layout/Brand.tsx`, `frontend/src/pages/{AboutPage,ResourcesPage,PlaybackPage}.tsx`, `frontend/src/styles/globals.css` | New title, icon, accessible brand name, labels and updated source comments. Existing themes and palette retained. |
| Python presentation strings | `src/neuropilot_local/{cli,dashboard_api,resources,report}.py` | Updated CLI help, fallback page, API title and human-readable descriptions. The original schema-1 Markdown process-tree heading is retained because existing report pairs are verified by byte-for-byte re-rendering. |
| Public test expectations | `frontend/tests/components/layout.test.tsx`, `frontend/tests/contracts/contracts.test.ts`, `frontend/tests/pages/resources.test.tsx` | Only the expected public title, tagline and resource label changed. |
| Compatibility identifiers | `neuropilot_local`, `neuropilot/`, private npm package name, CLI commands, theme preference key, process-tree metric key, report kind and Markdown marker | Retained for existing sessions, tools and preferences. |
| Screenshots | Three existing PNGs under `docs/assets/screenshots/` | Real synthetic captures from 0.5.0, displayed with historical attribution pending native replacements. |

## Validation

Local typecheck and Vite build succeeded. Vitest passed **480/480** across 24 files, including brand, navigation, themes and accessibility regressions. The bundle inspector returned **PASSED**, the classifier passed **13/13**, and the synthetic Python report tests passed **128/128**. The restrictive CSP and version metadata were checked against HEAD. Local SVG parsing, rasterization, relative links, README anchors and `git diff --check HEAD` were checked separately.

The historical audit belongs to **0.5.0**. Its **1,562** approvals comprised **1,530** reproduced by the auditor and **32** native Playwright runs inspected by the auditor. The current validation above covers the branding change.

## Native screenshots needed

The existing Playwright dark-catalog case stopped during setup when the sandbox refused creation of the loopback socket (`PermissionError: [Errno 1] Operation not permitted`). Browser-rendered themes and CSP for this rebrand therefore await native verification. Please run the existing synthetic suite from the repository root with the local Chrome installation:

```bash
npm --prefix frontend --offline --ignore-scripts run build
capture_dir="$(mktemp -d /tmp/computalens-screenshots.XXXXXX)"
NEUROPILOT_E2E_OUTPUT="$capture_dir" npm --prefix frontend --offline --ignore-scripts run test:e2e
printf '%s\n' "$capture_dir/results.json"
```

Please supply the output JSON or the `catalogo.png` attachments from the 1366 × 900 light and dark cases and `menu.png` from the 360 × 900 dark case. Use these to replace the historical PNGs and update their captions after visual review.

**Suggested GitHub description:** Local computational observability for session telemetry, file integrity and reproducible technical reports.

**Suggested topics:** `computational-observability`, `resource-monitoring`, `reproducibility`, `local-first`, `python`, `fastapi`, `react`, `typescript`.
