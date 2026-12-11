# README asset inventory

The README reuses the [NeuroPilot radar mark](../../frontend/public/assets/favicon.svg) directly from the frontend. The reference palette is background `#0B1120`, surface `#111827`, primary `#6366F1`, success `#22C55E`, warning `#F59E0B`, and error `#EF4444`. Keep the existing mark and rendered theme colors in screenshots.

## Included

| Asset | Size | Use |
| --- | --- | --- |
| [catalog-dark.png](screenshots/catalog-dark.png) | 1366 × 900 | Hero and dark-theme administrative catalog |
| [catalog-light.png](screenshots/catalog-light.png) | 1366 × 900 | Light-theme administrative catalog |
| [mobile-navigation.png](screenshots/mobile-navigation.png) | 360 × 900 | Responsive dark-theme navigation drawer |

The PNGs are unchanged attachments from the operator's native CP-5H Playwright run of the audited 0.5.0 build. They show synthetic administrative records. The [I5b audit](../I5B_AUDIT.md) records their provenance. The architecture and methodology diagrams are Mermaid blocks in the [README](../../README.md).

## Awaiting operator captures

Use an empty catalog or synthetic administrative fixtures for these views. Capture the page viewport without browser chrome, private paths, or stored recordings.

| Proposed file under `docs/assets/screenshots/` | Route | Recommended viewport |
| --- | --- | --- |
| `overview-dark.png` | `/` | 1366 × 900 |
| `overview-light.png` | `/` | 1366 × 900 |
| `integrity.png` | `/integrity/{synthetic-session-id}` | 1366 × 900 |
| `resources.png` | `/resources/{synthetic-session-id}` | 1366 × 900 |
| `about.png` | `/about` | 1366 × 900 |

Both language editions use local [version](brand/version.svg), [audit](brand/audit.svg), and [audited baseline](brand/baseline.svg) badges. Standalone diagram exports can go in `docs/assets/diagrams/` when needed.
