/**
 * Payloads genéricos e sintéticos (A07) no formato dos contratos do I5a (`dashboard_schemas.py`).
 * Nenhum valor vem de gravação real; identificadores e números são deliberadamente artificiais.
 */
import type { About, ErrorEnvelope, Health, Overview, SessionDetail, SessionPage } from "@/api/types";

export const SYNTHETIC_SESSION_ID = "00000000-0000-4000-8000-000000000001";
export const SYNTHETIC_INVALID_SESSION_ID = "00000000-0000-4000-8000-0000000000ff";

export const health: Health = {
  status: "ok",
  read_only: true,
  version: "0.0.0-synthetic",
  experimental_evaluation: "not_evaluated",
};

export const about: About = {
  version: "0.0.0-synthetic",
  python: "3.x-synthetic",
  read_only: true,
  schemas: { manifest: [1, 2, 3], quality: 1, resources: 1, report: 1 },
  limits: {
    read_limits: { manifest_json_bytes: 1024, report_json_bytes: 2048, report_markdown_bytes: 4096 },
    catalog_limits: { max_catalog_entries: 10 },
    response_limits: { max_response_bytes: 8192, applies_to: "synthetic" },
    pagination: { default_limit: 50, max_limit: 200, note: "synthetic" },
  },
  known_limitations: ["synthetic limitation"],
  warnings_and_limitations: ["synthetic warning"],
  experimental_evaluation: "not_evaluated",
};

export const overview: Overview = {
  total_entries: 0,
  valid_entries: 0,
  invalid_entries: 0,
  catalog_truncated: false,
  max_catalog_entries: 10,
  by_state: {},
  report_pair: {},
  reports_considered: 0,
  inconsistencies_total: 0,
  technical_integrity_only: true,
  technical_verdicts: {},
  note: "synthetic",
  experimental_evaluation: "not_evaluated",
};

export const sessionPage: SessionPage = {
  items: [
    {
      session_id: SYNTHETIC_SESSION_ID,
      status: "valid",
      state: "completed",
      manifest_schema_version: 3,
      created_at: "2000-01-01T00:00:00Z",
      stop_reason: null,
      report_pair_status: "absent",
      error: null,
    },
    {
      session_id: SYNTHETIC_INVALID_SESSION_ID,
      status: "invalid",
      state: null,
      manifest_schema_version: null,
      created_at: null,
      stop_reason: null,
      report_pair_status: null,
      error: "synthetic error",
    },
  ],
  total: 2,
  limit: 50,
  offset: 0,
  has_more: false,
  catalog_truncated: false,
  experimental_evaluation: "not_evaluated",
};

export const sessionDetailFallback: SessionDetail = {
  session_id: SYNTHETIC_SESSION_ID,
  status: "valid",
  error: null,
  manifest: null,
  artifacts_availability: null,
  report_pair: { status: "absent", reason: null },
  report_projection: null,
  report_unavailable_reason: "synthetic reason",
  fallback_note: "synthetic fallback",
  media_info: null,
  experimental_evaluation: "not_evaluated",
};

export function errorEnvelope(code: string, message: string): ErrorEnvelope {
  return { error: { code, message } } as ErrorEnvelope;
}

/** Resposta HTTP sintética, sem rede. */
export function jsonResponse(body: unknown, status = 200, contentType = "application/json"): Response {
  return new Response(JSON.stringify(body), { status, headers: { "content-type": contentType } });
}
