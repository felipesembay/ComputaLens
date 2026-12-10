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
from .resources import MonitoringDeps
from .session import SessionManager
from .storage import SessionStorage


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m neuropilot_local",
        description="NeuroPilot — sessões locais e gravação manual X11.",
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
    return parser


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
        else:
            storage = SessionStorage(args.root)
            result = storage.catalog() if args.command == "list" else storage.read(args.session_id)
        print(json.dumps(result, ensure_ascii=True, indent=2, allow_nan=False))
        return 0
    except (NeuroPilotError, OSError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        if args.command == "record":
            print("Operação cancelada antes do início da captura; se houver registro created, confira o catálogo.",
                  file=sys.stderr)
        elif args.command == "analyze":
            print("Análise cancelada pelo operador; nenhum relatório parcial foi gravado.", file=sys.stderr)
        else:
            print("Operação cancelada pelo operador.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
