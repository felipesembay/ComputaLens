"""Administrative CLI; commands never start recording or inspect devices."""

import argparse
import json
import sys
from collections.abc import Sequence

from .config import load_config
from .errors import NeuroPilotError
from .storage import SessionStorage


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m neuropilot_local",
        description="NeuroPilot I1 — registros locais, sem gravação.",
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
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command in ("validate-config", "create"):
            config = load_config(args.config)
            if args.command == "validate-config":
                result = config.to_dict()
            else:
                result = SessionStorage(config.sessions_root).create(config)
        else:
            storage = SessionStorage(args.root)
            result = storage.catalog() if args.command == "list" else storage.read(args.session_id)
        print(json.dumps(result, ensure_ascii=True, indent=2, allow_nan=False))
        return 0
    except (NeuroPilotError, OSError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
