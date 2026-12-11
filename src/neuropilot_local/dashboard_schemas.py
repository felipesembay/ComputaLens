"""I5a — typed presentation contracts of the local dashboard API (Pydantic v2).

Every response of the dashboard is one of these models. They describe a *projection*: allowlisted, sanitized
fields only, never the raw ``manifest.json`` / ``report.json``. Unavailable values stay ``None`` (``null``);
``experimental_evaluation`` is the constant ``"not_evaluated"``. This module imports Pydantic and is therefore
only imported by the ``dashboard`` code path (A01).
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, JsonValue

ErrorCode = Literal[
    "invalid_session_id", "session_not_found", "artifact_unreadable", "read_limit_exceeded",
    "response_too_large", "security_violation", "session_active", "report_inconsistent",
    "range_not_satisfiable", "method_not_allowed", "invalid_parameter", "host_not_allowed",
    "origin_not_allowed", "not_found", "media_not_available", "internal_error",
]
SessionState = Literal["created", "recording", "stopping", "completed", "failed", "interrupted"]
PairStatus = Literal["absent", "missing_json", "missing_markdown", "invalid_json", "invalid_markdown",
                     "mismatch", "consistent"]
Availability = Literal["present", "absent", "unsafe", "unknown"]
Verdict = Literal["passed", "failed", "inconclusive", "unavailable"]
NOT_EVALUATED = "not_evaluated"


class Model(BaseModel):
    """Strict, immutable response base: unknown fields are errors, never silently carried."""

    model_config = ConfigDict(extra="forbid", frozen=True)


class ErrorBody(Model):
    code: ErrorCode
    message: str


class ErrorEnvelope(Model):
    error: ErrorBody


class Health(Model):
    status: Literal["ok"] = "ok"
    read_only: Literal[True] = True
    version: str
    experimental_evaluation: Literal["not_evaluated"] = NOT_EVALUATED


class ReadLimits(Model):
    """Bytes read per file while the file is read (A06); not process memory limits."""

    manifest_json_bytes: int
    report_json_bytes: int
    report_markdown_bytes: int


class CatalogLimits(Model):
    max_catalog_entries: int


class ResponseLimits(Model):
    max_response_bytes: int
    applies_to: str


class PaginationLimits(Model):
    default_limit: int
    max_limit: int
    note: str


class Limits(Model):
    read_limits: ReadLimits
    catalog_limits: CatalogLimits
    response_limits: ResponseLimits
    pagination: PaginationLimits


class SupportedSchemas(Model):
    manifest: list[int]
    quality: int
    resources: int
    report: int


class About(Model):
    version: str
    python: str
    read_only: Literal[True] = True
    schemas: SupportedSchemas
    limits: Limits
    known_limitations: list[str]
    warnings_and_limitations: list[str]
    experimental_evaluation: Literal["not_evaluated"] = NOT_EVALUATED


class VerdictCounts(Model):
    passed: int = 0
    failed: int = 0
    inconclusive: int = 0
    unavailable: int = 0


class Overview(Model):
    total_entries: int
    valid_entries: int
    invalid_entries: int
    catalog_truncated: bool
    max_catalog_entries: int
    by_state: dict[str, int]
    report_pair: dict[str, int]
    reports_considered: int
    inconsistencies_total: int
    technical_integrity_only: Literal[True] = True
    technical_verdicts: dict[str, VerdictCounts]
    note: str
    experimental_evaluation: Literal["not_evaluated"] = NOT_EVALUATED


class SessionItem(Model):
    session_id: str
    status: Literal["valid", "invalid"]
    state: str | None = None
    manifest_schema_version: int | None = None
    created_at: str | None = None
    stop_reason: str | None = None
    report_pair_status: PairStatus | None = None
    error: str | None = None


class SessionPage(Model):
    items: list[SessionItem]
    total: int
    limit: int
    offset: int
    has_more: bool
    catalog_truncated: bool
    experimental_evaluation: Literal["not_evaluated"] = NOT_EVALUATED


class ManifestProjection(Model):
    session_id: str
    manifest_schema_version: int
    state: str
    created_at: str
    configuration: dict[str, JsonValue]
    versions: dict[str, JsonValue]
    recording: dict[str, JsonValue] | None
    monitoring: dict[str, JsonValue] | None


class ArtifactState(Model):
    status: Availability
    reason: str | None = None


class ArtifactsAvailability(Model):
    manifest: ArtifactState
    quality: ArtifactState
    resources: ArtifactState
    video: ArtifactState


class ReportPairState(Model):
    status: PairStatus
    reason: str | None = None


class ReportProjection(Model):
    report_schema_version: int
    report_digest: str
    generator_version: str | None
    provenance: dict[str, JsonValue] | None
    artifacts: dict[str, JsonValue] | None
    quality: dict[str, JsonValue] | None
    resources: dict[str, JsonValue] | None
    storage: dict[str, JsonValue] | None
    missing_information: list[dict[str, JsonValue]]
    inconsistencies: list[dict[str, JsonValue]]
    warnings_and_limitations: list[str]
    projection_notes: list[str]
    execution: dict[str, JsonValue]
    experimental_evaluation: Literal["not_evaluated"] = NOT_EVALUATED


class MediaInfo(Model):
    present: bool
    artifact_name: str | None
    size_bytes: int | None
    media_type: str | None
    playable_allowed: bool
    blocked_reason: str | None
    compatibility_note: str


class SessionDetail(Model):
    session_id: str
    status: Literal["valid", "invalid"]
    error: str | None = None
    manifest: ManifestProjection | None = None
    artifacts_availability: ArtifactsAvailability | None = None
    report_pair: ReportPairState | None = None
    report_projection: ReportProjection | None = None
    report_unavailable_reason: str | None = None
    fallback_note: str | None = None
    media_info: MediaInfo | None = None
    experimental_evaluation: Literal["not_evaluated"] = NOT_EVALUATED

