import { PAIR_STATUSES, NOT_EVALUATED, type About, type Health, type Overview, type SessionDetail, type SessionPage } from "./types";

/**
 * Validação leve, no navegador, da forma de cada resposta: campos obrigatórios, tipos básicos e constantes do
 * contrato (`read_only`, `experimental_evaluation = not_evaluated`, `technical_integrity_only`). O backend continua
 * sendo a fonte de verdade; isto apenas impede que uma resposta fora do contrato seja exibida como válida.
 */

type Shape = Record<string, unknown>;

const isObject = (value: unknown): value is Shape => typeof value === "object" && value !== null && !Array.isArray(value);
const isString = (value: unknown): value is string => typeof value === "string";
const isCount = (value: unknown): value is number => typeof value === "number" && Number.isInteger(value) && value >= 0;
const isNullable =
  <T>(guard: (value: unknown) => value is T) =>
  (value: unknown): value is T | null =>
    value === null || guard(value);
const isStringList = (value: unknown): value is string[] => Array.isArray(value) && value.every(isString);
const isCountMap = (value: unknown): boolean => isObject(value) && Object.values(value).every(isCount);
const notEvaluated = (value: Shape): boolean => value["experimental_evaluation"] === NOT_EVALUATED;

export function isHealth(value: unknown): value is Health {
  return isObject(value) && value["status"] === "ok" && value["read_only"] === true && isString(value["version"]) && notEvaluated(value);
}

export function isAbout(value: unknown): value is About {
  if (!isObject(value) || !notEvaluated(value) || value["read_only"] !== true) return false;
  const schemas = value["schemas"];
  const limits = value["limits"];
  return (
    isString(value["version"]) &&
    isString(value["python"]) &&
    isObject(schemas) &&
    Array.isArray(schemas["manifest"]) &&
    isObject(limits) &&
    ["read_limits", "catalog_limits", "response_limits", "pagination"].every((key) => isObject(limits[key])) &&
    isStringList(value["known_limitations"]) &&
    isStringList(value["warnings_and_limitations"])
  );
}

export function isOverview(value: unknown): value is Overview {
  return (
    isObject(value) &&
    notEvaluated(value) &&
    value["technical_integrity_only"] === true &&
    ["total_entries", "valid_entries", "invalid_entries", "max_catalog_entries", "reports_considered", "inconsistencies_total"].every(
      (key) => isCount(value[key]),
    ) &&
    typeof value["catalog_truncated"] === "boolean" &&
    isCountMap(value["by_state"]) &&
    isCountMap(value["report_pair"]) &&
    isObject(value["technical_verdicts"]) &&
    Object.values(value["technical_verdicts"]).every(isCountMap) &&
    isString(value["note"])
  );
}

const isPairStatus = (value: unknown): boolean => isString(value) && (PAIR_STATUSES as readonly string[]).includes(value);

function isSessionItem(value: unknown): boolean {
  return (
    isObject(value) &&
    isString(value["session_id"]) &&
    (value["status"] === "valid" || value["status"] === "invalid") &&
    isNullable(isString)(value["state"]) &&
    isNullable(isCount)(value["manifest_schema_version"]) &&
    isNullable(isString)(value["created_at"]) &&
    isNullable(isString)(value["stop_reason"]) &&
    (value["report_pair_status"] === null || isPairStatus(value["report_pair_status"])) &&
    isNullable(isString)(value["error"])
  );
}

export function isSessionPage(value: unknown): value is SessionPage {
  return (
    isObject(value) &&
    notEvaluated(value) &&
    Array.isArray(value["items"]) &&
    value["items"].every(isSessionItem) &&
    ["total", "limit", "offset"].every((key) => isCount(value[key])) &&
    typeof value["has_more"] === "boolean" &&
    typeof value["catalog_truncated"] === "boolean"
  );
}

export function isSessionDetail(value: unknown): value is SessionDetail {
  return (
    isObject(value) &&
    notEvaluated(value) &&
    isString(value["session_id"]) &&
    (value["status"] === "valid" || value["status"] === "invalid") &&
    ["manifest", "artifacts_availability", "report_pair", "report_projection", "media_info"].every(
      (key) => value[key] === null || isObject(value[key]),
    ) &&
    ["error", "report_unavailable_reason", "fallback_note"].every((key) => isNullable(isString)(value[key]))
  );
}
