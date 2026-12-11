"""Local administrative commands and explicitly confirmed recording."""

import argparse
import json
import os
import sys
from collections.abc import Sequence
from typing import Any

from .config import load_config, validate_config
from .errors import NeuroPilotError
from .quality import QUALITY_FILE, QualityDeps, analyze_session
from .recorder import display_divergence, validate_capture_config
from .report import REPORT_JSON, REPORT_MD, ReportInterrupted, report_session, sanitize_text
from .resources import MonitoringDeps
from .session import SessionManager
from .storage import SessionStorage


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m neuropilot_local",
        description="ComputaLens — sessões locais e gravação manual X11.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (
        ("validate-config", "Validar JSON e mostrar configuração efetiva."),
        ("create", "Criar somente registro administrativo em estado created."),
    ):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("--config", required=True)
    listing = commands.add_parser("list", help="Listar catálogo, incluindo entradas inválidas.")
    listing.add_argument("--root", required=True)
    show = commands.add_parser("show", help="Detalhar um manifesto válido.")
    show.add_argument("--root", required=True)
    show.add_argument("session_id")
    record = commands.add_parser("record", help="Gravar em primeiro plano; Ctrl+C solicita parada controlada.")
    record.add_argument("--config", required=True)
    record.add_argument("--confirm-capture", action="store_true", required=True,
                        help="Confirmar que a região configurada pode ser gravada.")
    record.add_argument("--duration", type=float, help="Duração em segundos para esta gravação.")
    analyze = commands.add_parser(
        "analyze", help="Analisar offline a integridade técnica do vídeo de uma sessão.",
        description=f"Analisa o vídeo sem modificá-lo e grava {QUALITY_FILE} na pasta da sessão. "
                    f"Códigos de saída: 0 quando {QUALITY_FILE} é gravado, qualquer que seja o veredito; "
                    "1 em erro ou recusa; 2 em sintaxe inválida.")
    analyze.add_argument("--root", required=True)
    analyze.add_argument("session_id")
    analyze.add_argument("--replace", action="store_true", help=f"Refazer a análise e substituir {QUALITY_FILE}.")
    report = commands.add_parser(
        "report", help="Consolidar offline as evidências técnicas de uma sessão em relatório.",
        description=f"Consolida offline manifest.json, {QUALITY_FILE} e resources.jsonl sem modificá-los nem "
                    f"reexecutar análises, e grava {REPORT_JSON} (fonte canônica) e {REPORT_MD} (derivado). "
                    "experimental_evaluation permanece not_evaluated. Códigos de saída: 0 quando o relatório é "
                    "gerado (não aprova integridade, disponibilidade, critérios experimentais ou desempenho); "
                    "1 em erro ou recusa; 2 em sintaxe inválida; 130 em interrupção pelo operador.")
    report.add_argument("--root", required=True)
    report.add_argument("session_id")
    report.add_argument("--replace", action="store_true",
                        help=f"Substituir {REPORT_JSON} e {REPORT_MD} existentes (sem transação conjunta).")
    dashboard = commands.add_parser(
        "dashboard", help="Servir em primeiro plano o dashboard local somente leitura (loopback).",
        description="Serve, somente em loopback e em primeiro plano, uma API local somente leitura sobre a raiz de "
                    "sessões indicada e, somente com --static-dir, uma interface já compilada; não abre navegador, "
                    "não compila, não grava nem altera arquivos. Ctrl+C ou SIGTERM encerram de forma ordenada. "
                    "Requer as dependências opcionais de requirements-dashboard.txt. "
                    "Códigos de saída: 0 após encerramento ordenado; 1 em erro ou recusa; 2 em sintaxe inválida.")
    dashboard.add_argument("--root", required=True, help="Raiz de sessões existente, explicitamente autorizada.")
    dashboard.add_argument("--host", default="127.0.0.1",
                           help="Endereço loopback (127.0.0.0/8, ::1 ou localhost). Padrão: 127.0.0.1.")
    dashboard.add_argument("--port", type=int, default=8765,
                           help="Porta não privilegiada (1024–65535) ou 0 para porta efêmera. Padrão: 8765.")
    dashboard.add_argument("--static-dir",
                           help="Diretório da interface já compilada (index.html e assets/). Opcional e nunca "
                                "descoberto automaticamente; sem ele, somente a página mínima e a API.")
    return parser


DASHBOARD_DEPENDENCIES = ("fastapi", "pydantic", "pydantic_core", "uvicorn", "starlette", "annotated_types",
                          "annotated_doc", "typing_inspection", "click", "h11", "anyio", "opentelemetry")
DASHBOARD_MISSING = ("Erro: dependências opcionais do dashboard ausentes (FastAPI, Pydantic v2, Uvicorn). Instale "
                     "requirements-dashboard.txt no ambiente virtual do projeto; os demais comandos não dependem "
                     "delas.")


def _dashboard_error(exc: Exception, *directories: str | None) -> str:
    """Operator message without host paths, credentials or raw diagnostics."""
    if not isinstance(exc, (NeuroPilotError, OSError)):
        return "Erro: falha inesperada no servidor do dashboard; detalhes não são exibidos."
    detail = exc.strerror if isinstance(exc, OSError) and exc.strerror else str(exc)
    # Each directory as typed and as absolute; "." or "/" alone would redact ordinary punctuation.
    private = tuple(path for typed in directories if typed for path in (typed, os.path.abspath(typed))
                    if os.sep in path and path.strip("./"))
    return f"Erro: {sanitize_text(detail, private)}"


def _dashboard(args: argparse.Namespace) -> int:
    """Imports the optional dependencies only here (A01); blocks in the foreground until stopped."""
    try:
        from .dashboard_server import DashboardServer, validate_server_config
    except ImportError as exc:
        if (exc.name or "").split(".")[0] not in DASHBOARD_DEPENDENCIES:
            raise
        print(DASHBOARD_MISSING, file=sys.stderr)
        return 1
    try:
        server = DashboardServer(validate_server_config(args.root, args.host, args.port, args.static_dir))
    except (NeuroPilotError, OSError) as exc:
        print(_dashboard_error(exc, args.root, args.static_dir), file=sys.stderr)
        return 1
    print(f"Dashboard local somente leitura em {server.url} (Ctrl+C encerra).", flush=True)
    try:
        server.serve()
    except Exception as exc:  # No traceback reaches the operator; KeyboardInterrupt still exits 130.
        print(_dashboard_error(exc, args.root, args.static_dir), file=sys.stderr)
        return 1
    print("Dashboard encerrado.", file=sys.stderr)
    return 0


REPORT_INTERRUPT_MESSAGES = {
    "before_persistence": "Geração de relatório cancelada pelo operador antes de substituir arquivos; relatórios "
                          "anteriores, se existiam, permanecem preservados.",
    "replacing_markdown": "Geração de relatório interrompida durante a substituição de report.md; o estado final do "
                          "par não pode ser determinado (report.json anterior não foi substituído; report.md pode "
                          "estar dessincronizado). Verifique o par e reexecute com --replace.",
    "markdown_replaced": "Geração de relatório interrompida após substituir report.md e antes de report.json: o "
                         "report.json anterior (fonte canônica) foi preservado, mas report.md pode estar "
                         "dessincronizado. Reexecute com --replace.",
    "replacing_json": "Geração de relatório interrompida durante a substituição de report.json; o estado final não "
                      "pode ser determinado e report.md pode estar dessincronizado da fonte canônica. Verifique o par "
                      "e reexecute com --replace.",
    "completed": "Interrupção recebida após gravar report.md e report.json; verifique o par antes de usá-lo.",
}
REPORT_INTERRUPT_UNKNOWN = ("Geração de relatório interrompida; o estado dos relatórios não pode ser determinado. "
                            "Verifique o par e reexecute com --replace se necessário.")


def _report_result(document: dict[str, Any], session_id: str) -> dict[str, Any]:
    """Compact stdout summary; exit code 0 only means the report was generated (A06)."""
    body = document["report"]
    statuses = {name: entry["status"] for name, entry in body["artifacts"].items()}
    flagged = [f"{name}={status}" for name, status in statuses.items() if status != "present_valid"]
    count = len(body["inconsistencies"])
    if flagged or count:
        print(f"Aviso: relatório gerado; artefatos não plenamente válidos: {', '.join(flagged) or 'nenhum'}; "
              f"{count} inconsistência(s) registrada(s). O código 0 indica apenas a geração do relatório.",
              file=sys.stderr)
    return {"session_id": session_id, "report_files": [REPORT_JSON, REPORT_MD],
            "report_digest": document["report_digest"], "artifacts": statuses,
            "inconsistencies_count": count, "experimental_evaluation": body["experimental_evaluation"]}


PROTECTIVE_EXIT = 3


def _record_outcome(result: dict[str, Any], deferred_signal: bool) -> int:
    """0 normal; 3 intact video stopped by storage protection; 1 failure. Criteria are never judged here."""
    recording = result.get("recording") or {}
    guard = (result.get("monitoring") or {}).get("storage_guard") or {}
    if deferred_signal:
        print("Aviso: sinal de interrupção recebido durante a finalização foi adiado; finalização concluída.",
              file=sys.stderr)
    if guard.get("degraded"):
        print("Aviso: proteção de armazenamento degradada durante a gravação; consulte monitoring.storage_guard.",
              file=sys.stderr)
    if result["state"] != "completed":
        print(f"Erro: sessão {result['session_id']} terminou como {result['state']}.", file=sys.stderr)
        return 1
    if recording.get("stop_reason") in ("storage", "guard_unavailable"):
        print(f"Aviso: sessão {result['session_id']} encerrada pela proteção de armazenamento "
              f"({recording['stop_reason']}); vídeo íntegro na inspeção básica, "
              "critérios experimentais permanecem não avaliados (parada antecipada).", file=sys.stderr)
        return PROTECTIVE_EXIT
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command in ("validate-config", "create", "record"):
            config = load_config(args.config)
            if args.command == "record":
                if args.duration is not None:
                    values = config.to_dict()
                    values["video"]["duration_seconds"] = args.duration
                    config = validate_config(values, base_dir=config.sessions_root.parent)
                validate_capture_config(config)  # Reject capture limits before announcing authorization.
                divergence = display_divergence(config.to_dict()["display"], os.environ.get("DISPLAY"))
                if divergence is not None:
                    print(f"Aviso: {divergence}", file=sys.stderr)
                region = config.to_dict()["global_region"]
                print(f"Gravação autorizada da região {region}; Ctrl+C solicita parada.", file=sys.stderr)
                manager = SessionManager(config, monitoring=MonitoringDeps())
                result = manager.record()
                print(json.dumps(result, ensure_ascii=True, indent=2, allow_nan=False))
                return _record_outcome(result, manager.deferred_signal)
            if args.command == "validate-config":
                result = config.to_dict()
            else:
                result = SessionStorage(config.sessions_root).create(config)
        elif args.command == "analyze":
            report = analyze_session(args.root, args.session_id, replace=args.replace, deps=QualityDeps())
            result = {"session_id": args.session_id, "quality_file": QUALITY_FILE,
                      "analysis_digest": report["analysis_digest"],
                      "checks": {name: check["status"] for name, check in report["analysis"]["checks"].items()},
                      "reproducibility": report["reproducibility"]["status"]}
        elif args.command == "report":
            document = report_session(args.root, args.session_id, replace=args.replace)
            result = _report_result(document, args.session_id)
        elif args.command == "dashboard":
            return _dashboard(args)
        else:
            storage = SessionStorage(args.root)
            result = storage.catalog() if args.command == "list" else storage.read(args.session_id)
        print(json.dumps(result, ensure_ascii=True, indent=2, allow_nan=False))
        return 0
    except (NeuroPilotError, OSError) as exc:
        message = sanitize_text(str(exc)) if args.command == "report" else str(exc)  # No host paths (A03).
        print(f"Erro: {message}", file=sys.stderr)
        return 1
    except KeyboardInterrupt as exc:
        if args.command == "report":
            phase = exc.phase if isinstance(exc, ReportInterrupted) else None
            print(REPORT_INTERRUPT_MESSAGES.get(phase, REPORT_INTERRUPT_UNKNOWN), file=sys.stderr)  # type: ignore[arg-type]
        elif args.command == "record":
            print("Operação cancelada antes do início da captura; se houver registro created, confira o catálogo.",
                  file=sys.stderr)
        elif args.command == "analyze":
            print("Análise cancelada pelo operador; nenhum relatório parcial foi gravado.", file=sys.stderr)
        else:
            print("Operação cancelada pelo operador.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
