/**
 * Payloads genéricos e sintéticos (A07) para os testes das páginas do CP-4, no formato dos contratos do I5a
 * (`dashboard_schemas.py`, `REPORT_SPEC` de `dashboard_service.py`). Nenhum valor vem de gravação real:
 * identificadores, nomes, números e textos são deliberadamente artificiais.
 */
import type { MediaInfo, Overview, ReportProjection, SessionDetail, SessionItem, SessionPage } from "@/api/types";

export const SESSION_COMPLETE = "00000000-0000-4000-8000-00000000000a";
export const SESSION_FALLBACK = "00000000-0000-4000-8000-00000000000b";
export const SESSION_V1 = "00000000-0000-4000-8000-00000000000c";
export const SESSION_ACTIVE = "00000000-0000-4000-8000-00000000000d";
export const SESSION_BROKEN = "00000000-0000-4000-8000-0000000000ee";
export const NON_UUID_ENTRY = "entrada-sintetica";

const DIGEST_A = `sha256:${"a".repeat(64)}`;
const DIGEST_B = `sha256:${"b".repeat(64)}`;
const DIGEST_C = `sha256:${"c".repeat(64)}`;

export const overviewComplete: Overview = {
  total_entries: 47,
  valid_entries: 43,
  invalid_entries: 4,
  catalog_truncated: false,
  max_catalog_entries: 2000,
  by_state: { created: 0, recording: 2, stopping: 0, completed: 31, failed: 5, interrupted: 5, invalid: 4 },
  report_pair: { absent: 17, missing_json: 0, missing_markdown: 3, invalid_json: 1, invalid_markdown: 0, mismatch: 2, consistent: 20 },
  reports_considered: 19,
  inconsistencies_total: 11,
  technical_integrity_only: true,
  technical_verdicts: {
    integrity: { passed: 13, failed: 0, inconclusive: 6, unavailable: 0 },
    completeness: { passed: 9, failed: 1, inconclusive: 8, unavailable: 1 },
    conformance: { passed: 7, failed: 3, inconclusive: 0, unavailable: 9 },
    reproducibility: { passed: 0, failed: 0, inconclusive: 0, unavailable: 19 },
  },
  note: "Nota sintética do servidor sobre vereditos técnicos.",
  experimental_evaluation: "not_evaluated",
};

export const overviewEmpty: Overview = {
  ...overviewComplete,
  total_entries: 0,
  valid_entries: 0,
  invalid_entries: 0,
  by_state: { created: 0, recording: 0, stopping: 0, completed: 0, failed: 0, interrupted: 0, invalid: 0 },
  report_pair: { absent: 0, missing_json: 0, missing_markdown: 0, invalid_json: 0, invalid_markdown: 0, mismatch: 0, consistent: 0 },
  reports_considered: 0,
  inconsistencies_total: 0,
  technical_verdicts: {
    integrity: { passed: 0, failed: 0, inconclusive: 0, unavailable: 0 },
    completeness: { passed: 0, failed: 0, inconclusive: 0, unavailable: 0 },
    conformance: { passed: 0, failed: 0, inconclusive: 0, unavailable: 0 },
    reproducibility: { passed: 0, failed: 0, inconclusive: 0, unavailable: 0 },
  },
};

const item = (overrides: Partial<SessionItem> & Pick<SessionItem, "session_id">): SessionItem => ({
  status: "valid",
  state: "completed",
  manifest_schema_version: 3,
  created_at: "2000-01-01T00:00:00Z",
  stop_reason: "duration",
  report_pair_status: "consistent",
  error: null,
  ...overrides,
});

export const catalogItems: SessionItem[] = [
  item({ session_id: SESSION_COMPLETE }),
  item({ session_id: SESSION_FALLBACK, manifest_schema_version: 2, created_at: "2000-01-02T00:00:00Z", report_pair_status: "absent" }),
  item({ session_id: SESSION_V1, manifest_schema_version: 1, state: "created", stop_reason: null, report_pair_status: "absent" }),
  item({ session_id: SESSION_ACTIVE, state: "recording", stop_reason: null, report_pair_status: "absent" }),
  item({
    session_id: SESSION_BROKEN,
    status: "invalid",
    state: null,
    manifest_schema_version: null,
    created_at: null,
    stop_reason: null,
    report_pair_status: null,
    error: "manifesto sintético ilegível",
  }),
  item({
    session_id: NON_UUID_ENTRY,
    status: "invalid",
    state: null,
    manifest_schema_version: null,
    created_at: null,
    stop_reason: null,
    report_pair_status: null,
    error: "nome sintético fora do padrão",
  }),
];

export function catalogPage(overrides: Partial<SessionPage> = {}): SessionPage {
  return {
    items: catalogItems,
    total: catalogItems.length,
    limit: 50,
    offset: 0,
    has_more: false,
    catalog_truncated: false,
    experimental_evaluation: "not_evaluated",
    ...overrides,
  };
}

const metric = (unit: string, stats: Record<string, number | null>, extra: Record<string, unknown> = {}) => ({
  unit,
  valid_samples: 9,
  missing_samples: 0,
  availability: 1,
  effective_coverage: 0.9,
  unavailable_reasons: {},
  stats,
  ...extra,
});

export const reportComplete: ReportProjection = {
  report_schema_version: 1,
  report_digest: DIGEST_C,
  generator_version: "0.0.0-synthetic",
  provenance: {
    manifest: { file: "manifest.json", schema_version: 3, size_bytes: 2048, sha256: DIGEST_A, sha256_role: "identificação sintética" },
    quality: { file: "quality.json", schema_version: 1, size_bytes: 4096, sha256: DIGEST_B, origin_digest: DIGEST_B },
    resources: { file: "resources.jsonl", schema_version: 1, size_bytes: 8192, sha256: DIGEST_C, records_read: 12 },
  },
  artifacts: {
    manifest: { status: "present_valid", reason: null },
    quality: { status: "present_valid", reason: null },
    resources: { status: "present_valid", reason: null },
  },
  quality: {
    origin: {
      file: "quality.json",
      schema_version: 1,
      analysis_digest: DIGEST_B,
      reproduced_without_reinterpretation: true,
      note: "Nota sintética de origem da análise.",
    },
    checks: {
      integrity: { status: "passed", reasons: [] },
      completeness: {
        status: "inconclusive",
        tolerance_seconds: 0.5,
        shortfall_seconds: null,
        reasons: ["motivo sintético de completude"],
        notes: ["nota sintética de completude"],
      },
      conformance: {
        status: "failed",
        reasons: ["motivo sintético de conformidade"],
        items: {
          codec: { status: "passed", expected: "codec_sintetico", observed: "codec_sintetico", reason: null, tolerance_seconds: null },
          resolution: { status: "failed", expected: "640x360", observed: "320x180", reason: "resolução sintética divergente", tolerance_seconds: null },
          duration: { status: "inconclusive", expected: 10, observed: null, reason: "duração sintética indisponível", tolerance_seconds: 0.5 },
        },
      },
      reproducibility: { status: "unavailable", reason: "sem análise anterior sintética", previous_digest: null, source_changed: null },
    },
    summary: {
      source: { name: "video_sintetico.mkv", size_bytes: 1048576, sha256: DIGEST_A },
      container: {
        readable: true,
        unavailable_reason: null,
        format_name: "formato_sintetico",
        duration_seconds: 10,
        duration_source: "format",
        start_seconds: 0,
        stream_count: 1,
        video_stream_count: 1,
      },
      video_stream: {
        codec_name: "codec_sintetico",
        width: 640,
        height: 360,
        pix_fmt: "yuv420p",
        time_base: "1/1000",
        r_frame_rate: "30/1",
        avg_frame_rate: "30/1",
        declared_frames: null,
      },
      packets: {
        status: "ok",
        count: 300,
        keyframes: 10,
        total_bytes: 1000000,
        pts_missing: 0,
        dts_missing: 300,
        pts_out_of_file_order: 0,
        messages_count: 0,
      },
      decode: { status: "ok", returncode: 0, frames: 298, time_base: "1/1000", threads: 1, messages_count: 0 },
      presentation: {
        frames: 298,
        first_pts_seconds: 0,
        end_seconds: 9.93,
        span_seconds: 9.9,
        pts_backwards: 0,
        pts_repeated: 0,
        identical_consecutive_frames: null,
      },
      temporal: {
        nominal_fps: 30,
        nominal_fps_source: "manifest",
        intervals_over_100ms: 0,
        nominal_slots_without_frame: 2,
        mean_presentation_rate_fps: 29.9,
        unavailable_reason: null,
        intervals_ms: { n: 297, min: 33.01, p5: 33.1, p50: 33.33, p95: 33.61, p99: 34.02, max: 66.71, mean: 33.4, stdev: 1.27 },
        histogram: { lt_0_5T: 0, "0_5T_to_1_5T": 295, "1_5T_to_2_5T": 2, ge_2_5T: null, T_ms: 33.333 },
        frames_vs_container_duration: { expected_at_nominal: 300, difference: -2, deviation_percent: -0.67 },
      },
      tools: { ffmpeg: "ferramenta-sintetica-a", ffprobe: "ferramenta-sintetica-b" },
    },
  },
  resources: {
    origin: { manifest_monitoring: true, jsonl_file: "resources.jsonl", jsonl_schema_version: 1 },
    sampling: {
      status: "completed",
      interval_seconds: 1,
      expected_samples: 10,
      attempted_samples: 10,
      written_samples: 9,
      missed: 1,
      temporal_coverage: 0.9,
      collector_errors: 0,
      error: null,
      final_samples: 1,
      errors_by_source: { gpu_sintetica: 2 },
    },
    host: { logical_cpus: 8, host_unavailable: null },
    gpu: { fields: ["campo_a", "campo_b"], unsupported_fields: [], unavailable_reason: null, returncode: 0, start_error: null, stop_error: null },
    metrics: {
      host_global: {
        "cpu.global.percent_total": metric("% da capacidade total da máquina", {
          n: 9, min: 0, p5: 1, p50: 12.5, p95: 40.25, p99: 41, max: 41.5, mean: 15, stdev: 5,
        }),
        "gpu0.temp_c": metric(
          "°C",
          { n: 0, min: null, p5: null, p50: null, p95: null, p99: null, max: null, mean: null, stdev: null },
          { valid_samples: 0, missing_samples: 9, availability: 0, effective_coverage: 0, unavailable_reasons: { "gpu sintética indisponível": 9 } },
        ),
      },
      neuropilot_tree: {
        "mem.tree.rss_bytes": metric("bytes", {
          n: 9, min: 1048576, p5: 1048576, p50: 2097152, p95: 3145728, p99: 4194304, max: 4194304, mean: 2097152, stdev: 1024,
        }),
      },
      video_growth: {},
    },
    final_sample: {
      present: true,
      seq: 10,
      elapsed_s: 10.2,
      metrics: { "video.size_bytes": 1048576 },
      unavailable: { gpu: "gpu sintética indisponível" },
      errors: [{ source: "gpu_sintetica", code: "codigo_sintetico" }],
    },
  },
  storage: {
    configured: { min_free_bytes: 1073741824, reserve_bytes: 536870912, video_budget_bytes: 2147483648 },
    observed: {
      preflight_free_bytes: 10737418240,
      storage_guard: {
        status: "ok",
        degraded: false,
        failed_checks: 0,
        longest_gap_seconds: 1.5,
        min_free_bytes_observed: 9663676416,
        reserve_bytes: 536870912,
        trigger: null,
        last_error: null,
      },
      budget: { video_budget_bytes: 2147483648, final_video_bytes: 1048576, exceeded: false },
    },
  },
  missing_information: [{ area: "resources", field: "gpu0.temp_c", reason: "nenhuma amostra periódica válida (sintético)" }],
  inconsistencies: [{ code: "inconsistencia_sintetica", sources: ["manifest.json", "quality.json"], detail: "detalhe sintético da inconsistência" }],
  warnings_and_limitations: ["advertência sintética do relatório"],
  projection_notes: ["nota sintética de projeção: campo ignorado"],
  execution: {
    generator_version: "0.0.0-synthetic",
    python: "3.x-synthetic",
    started_at: "2000-01-01T00:00:10Z",
    finished_at: "2000-01-01T00:00:11Z",
    elapsed_seconds: 0.5,
  },
  experimental_evaluation: "not_evaluated",
};

const COMPATIBILITY = "Nota sintética de compatibilidade de mídia.";

export const mediaPlayable: MediaInfo = {
  present: true,
  artifact_name: "video_sintetico.mkv",
  size_bytes: 1048576,
  media_type: "video/x-matroska",
  playable_allowed: true,
  blocked_reason: null,
  compatibility_note: COMPATIBILITY,
};

const manifestV3 = {
  session_id: SESSION_COMPLETE,
  manifest_schema_version: 3,
  state: "completed",
  created_at: "2000-01-01T00:00:00Z",
  configuration: {
    display: ":99",
    region: { left: 0, top: 0, width: 640, height: 360 },
    video: { fps: 30, duration_seconds: 10, encoder: "codificador_sintetico", preset: "p1", cq: 23 },
    resources: { sample_interval_seconds: 1 },
    storage: { min_free_bytes: 1073741824, reserve_bytes: 536870912, video_budget_bytes: 2147483648 },
  },
  versions: { application: "0.0.0-synthetic", python: "3.x-synthetic", ffmpeg: "sintetico", ffprobe: "sintetico", git_revision: null },
  recording: {
    started_at: "2000-01-01T00:00:01Z",
    ended_at: "2000-01-01T00:00:11Z",
    elapsed_seconds: 10,
    shutdown_seconds: 0.25,
    stop_reason: "duration",
    returncode: 0,
    forced: false,
    error: null,
    stop_requested: false,
    experimental_evaluation: "not_evaluated",
    inspection: { codec: "codec_sintetico", width: 640, height: 360, duration_seconds: 10, decode_checked: true },
  },
  monitoring: {
    preflight_free_bytes: 10737418240,
    resources: { status: "completed", samples: 9, expected_samples: 10, attempted_samples: 10, written_samples: 9, missed: 1, coverage: 0.9, temporal_coverage: 0.9, collector_errors: 0, error: null },
    storage_guard: { status: "ok", degraded: false, failed_checks: 0, longest_gap_seconds: 1.5, min_free_bytes_observed: 9663676416, reserve_bytes: 536870912, trigger: null, last_error: null },
    budget: { video_budget_bytes: 2147483648, final_video_bytes: 1048576, exceeded: false },
  },
};

const allPresent = {
  manifest: { status: "present" as const, reason: null },
  quality: { status: "present" as const, reason: null },
  resources: { status: "present" as const, reason: null },
  video: { status: "present" as const, reason: null },
};

export const detailComplete: SessionDetail = {
  session_id: SESSION_COMPLETE,
  status: "valid",
  error: null,
  manifest: manifestV3,
  artifacts_availability: allPresent,
  report_pair: { status: "consistent", reason: null },
  report_projection: reportComplete,
  report_unavailable_reason: null,
  fallback_note: null,
  media_info: mediaPlayable,
  experimental_evaluation: "not_evaluated",
};

export const FALLBACK_REASON = "par de relatórios em estado absent; report.json não é apresentado";
export const FALLBACK_NOTE = "Nota sintética de fallback: execute o comando CLI report.";

export const detailFallback: SessionDetail = {
  session_id: SESSION_FALLBACK,
  status: "valid",
  error: null,
  manifest: {
    ...manifestV3,
    session_id: SESSION_FALLBACK,
    manifest_schema_version: 2,
    created_at: "2000-01-02T00:00:00Z",
    monitoring: null,
  },
  artifacts_availability: {
    ...allPresent,
    quality: { status: "absent", reason: null },
    resources: { status: "unknown", reason: "erro sintético de leitura" },
  },
  report_pair: { status: "absent", reason: "nenhum relatório sintético" },
  report_projection: null,
  report_unavailable_reason: FALLBACK_REASON,
  fallback_note: FALLBACK_NOTE,
  media_info: { ...mediaPlayable, artifact_name: "video_sintetico.webm", media_type: "video/webm" },
  experimental_evaluation: "not_evaluated",
};

export const detailV1: SessionDetail = {
  session_id: SESSION_V1,
  status: "valid",
  error: null,
  manifest: {
    session_id: SESSION_V1,
    manifest_schema_version: 1,
    state: "created",
    created_at: "2000-01-03T00:00:00Z",
    configuration: { display: ":99" },
    versions: { application: "0.0.0-synthetic" },
    recording: null,
    monitoring: null,
  },
  artifacts_availability: {
    manifest: { status: "present", reason: null },
    quality: { status: "absent", reason: null },
    resources: { status: "absent", reason: null },
    video: { status: "absent", reason: "não referenciado pelo manifesto" },
  },
  report_pair: { status: "absent", reason: null },
  report_projection: null,
  report_unavailable_reason: FALLBACK_REASON,
  fallback_note: FALLBACK_NOTE,
  media_info: {
    present: false,
    artifact_name: null,
    size_bytes: null,
    media_type: null,
    playable_allowed: false,
    blocked_reason: "sessão sem vídeo registrado",
    compatibility_note: COMPATIBILITY,
  },
  experimental_evaluation: "not_evaluated",
};

export const detailActive: SessionDetail = {
  ...detailFallback,
  session_id: SESSION_ACTIVE,
  manifest: { ...manifestV3, session_id: SESSION_ACTIVE, state: "recording", recording: null },
  media_info: {
    ...mediaPlayable,
    playable_allowed: false,
    blocked_reason: "sessão em estado recording; reprodução apenas após o encerramento",
  },
};

export const detailBroken: SessionDetail = {
  session_id: SESSION_BROKEN,
  status: "invalid",
  error: "manifesto sintético ilegível",
  manifest: null,
  artifacts_availability: null,
  report_pair: null,
  report_projection: null,
  report_unavailable_reason: null,
  fallback_note: null,
  media_info: null,
  experimental_evaluation: "not_evaluated",
};

/** Relatório consistente sem as seções de qualidade e recursos (valores ausentes, nunca zero). */
export const detailReportWithoutSections: SessionDetail = {
  ...detailComplete,
  report_projection: { ...reportComplete, quality: null, resources: null, storage: null },
};

export const sessionDetails: Record<string, SessionDetail> = {
  [SESSION_COMPLETE]: detailComplete,
  [SESSION_FALLBACK]: detailFallback,
  [SESSION_V1]: detailV1,
  [SESSION_ACTIVE]: detailActive,
  [SESSION_BROKEN]: detailBroken,
};

/** Rotas do duplo de `fetch` com catálogo e detalhes sintéticos. */
export function sessionRoutes(details: Record<string, SessionDetail> = sessionDetails, page: SessionPage = catalogPage()) {
  const routes: Record<string, unknown> = { "/api/v1/sessions": page };
  for (const [id, detail] of Object.entries(details)) routes[`/api/v1/sessions/${id}`] = detail;
  return routes;
}
