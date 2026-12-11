/**
 * Contratos TypeScript espelhando `src/neuropilot_local/dashboard_schemas.py` (I5a/I5a.1).
 * A conferência automática com o código-fonte do backend está em `tests/contracts/contracts.test.ts`.
 * Valores indisponíveis permanecem `null`; nunca são convertidos em zero.
 */

export const ERROR_CODES = [
  "invalid_session_id",
  "session_not_found",
  "artifact_unreadable",
  "read_limit_exceeded",
  "response_too_large",
  "security_violation",
  "session_active",
  "report_inconsistent",
  "range_not_satisfiable",
  "method_not_allowed",
  "invalid_parameter",
  "host_not_allowed",
  "origin_not_allowed",
  "not_found",
  "media_not_available",
  "internal_error",
] as const;
export type ErrorCode = (typeof ERROR_CODES)[number];

export const SESSION_STATES = ["created", "recording", "stopping", "completed", "failed", "interrupted"] as const;
export type SessionState = (typeof SESSION_STATES)[number];

/** Filtro `state` de `/api/v1/sessions`: estados do manifesto mais `invalid` (manifesto ilegível). */
export const SESSION_STATE_FILTERS = [...SESSION_STATES, "invalid"] as const;
export type SessionStateFilter = (typeof SESSION_STATE_FILTERS)[number];

export const PAIR_STATUSES = [
  "absent",
  "missing_json",
  "missing_markdown",
  "invalid_json",
  "invalid_markdown",
  "mismatch",
  "consistent",
] as const;
export type PairStatus = (typeof PAIR_STATUSES)[number];

export const AVAILABILITIES = ["present", "absent", "unsafe", "unknown"] as const;
export type Availability = (typeof AVAILABILITIES)[number];

export const VERDICTS = ["passed", "failed", "inconclusive", "unavailable"] as const;
export type Verdict = (typeof VERDICTS)[number];

export const NOT_EVALUATED = "not_evaluated";
export type NotEvaluated = typeof NOT_EVALUATED;

export type JsonValue = string | number | boolean | null | JsonValue[] | { [key: string]: JsonValue };
export type JsonObject = { [key: string]: JsonValue };

export interface ErrorBody {
  code: ErrorCode;
  message: string;
}

export interface ErrorEnvelope {
  error: ErrorBody;
}

export interface Health {
  status: "ok";
  read_only: true;
  version: string;
  experimental_evaluation: NotEvaluated;
}

export interface ReadLimits {
  manifest_json_bytes: number;
  report_json_bytes: number;
  report_markdown_bytes: number;
}

export interface Limits {
  read_limits: ReadLimits;
  catalog_limits: { max_catalog_entries: number };
  response_limits: { max_response_bytes: number; applies_to: string };
  pagination: { default_limit: number; max_limit: number; note: string };
}

export interface SupportedSchemas {
  manifest: number[];
  quality: number;
  resources: number;
  report: number;
}

export interface About {
  version: string;
  python: string;
  read_only: true;
  schemas: SupportedSchemas;
  limits: Limits;
  known_limitations: string[];
  warnings_and_limitations: string[];
  experimental_evaluation: NotEvaluated;
}

export interface VerdictCounts {
  passed: number;
  failed: number;
  inconclusive: number;
  unavailable: number;
}

export interface Overview {
  total_entries: number;
  valid_entries: number;
  invalid_entries: number;
  catalog_truncated: boolean;
  max_catalog_entries: number;
  by_state: Record<string, number>;
  report_pair: Record<string, number>;
  reports_considered: number;
  inconsistencies_total: number;
  technical_integrity_only: true;
  technical_verdicts: Record<string, VerdictCounts>;
  note: string;
  experimental_evaluation: NotEvaluated;
}

export interface SessionItem {
  session_id: string;
  status: "valid" | "invalid";
  state: string | null;
  manifest_schema_version: number | null;
  created_at: string | null;
  stop_reason: string | null;
  report_pair_status: PairStatus | null;
  error: string | null;
}

export interface SessionPage {
  items: SessionItem[];
  total: number;
  limit: number;
  offset: number;
  has_more: boolean;
  catalog_truncated: boolean;
  experimental_evaluation: NotEvaluated;
}

export interface ManifestProjection {
  session_id: string;
  manifest_schema_version: number;
  state: string;
  created_at: string;
  configuration: JsonObject;
  versions: JsonObject;
  recording: JsonObject | null;
  monitoring: JsonObject | null;
}

export interface ArtifactState {
  status: Availability;
  reason: string | null;
}

export interface ArtifactsAvailability {
  manifest: ArtifactState;
  quality: ArtifactState;
  resources: ArtifactState;
  video: ArtifactState;
}

export interface ReportPairState {
  status: PairStatus;
  reason: string | null;
}

export interface ReportProjection {
  report_schema_version: number;
  report_digest: string;
  generator_version: string | null;
  provenance: JsonObject | null;
  artifacts: JsonObject | null;
  quality: JsonObject | null;
  resources: JsonObject | null;
  storage: JsonObject | null;
  missing_information: JsonObject[];
  inconsistencies: JsonObject[];
  warnings_and_limitations: string[];
  projection_notes: string[];
  execution: JsonObject;
  experimental_evaluation: NotEvaluated;
}

export interface MediaInfo {
  present: boolean;
  artifact_name: string | null;
  size_bytes: number | null;
  media_type: string | null;
  playable_allowed: boolean;
  blocked_reason: string | null;
  compatibility_note: string;
}

export interface SessionDetail {
  session_id: string;
  status: "valid" | "invalid";
  error: string | null;
  manifest: ManifestProjection | null;
  artifacts_availability: ArtifactsAvailability | null;
  report_pair: ReportPairState | null;
  report_projection: ReportProjection | null;
  report_unavailable_reason: string | null;
  fallback_note: string | null;
  media_info: MediaInfo | null;
  experimental_evaluation: NotEvaluated;
}

/** Consulta ao catálogo, já validada; `null`/vazio/padrões não são enviados. */
export interface SessionQuery {
  state: SessionStateFilter | null;
  reportStatus: PairStatus | null;
  search: string;
  limit: number;
  offset: number;
}
