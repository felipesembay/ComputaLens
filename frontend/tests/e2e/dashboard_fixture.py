"""Start the real dashboard against disposable administrative manifests, without media."""

import json
import sys
from pathlib import Path

from neuropilot_local.config import validate_config
from neuropilot_local.dashboard_server import DashboardServer, validate_server_config
from neuropilot_local.manifest import new_manifest, validate_manifest


def populate(root: Path) -> None:
    config = validate_config({
        "sessions_root": str(root),
        "display": ":99",
        "monitor": {"name": "Sintético", "mss_index": 1, "left": 0, "top": 0, "width": 1280, "height": 720},
        "region": {"left": 0, "top": 0, "width": 1280, "height": 720},
        "video": {"fps": 30, "duration_seconds": 5, "encoder": "h264_nvenc", "preset": "p4", "cq": 23},
        "resources": {"sample_interval_seconds": 1},
        "storage": {"reserve_bytes": 1, "video_budget_bytes": 10_000_000, "min_free_bytes": 25_000_000},
    }, base_dir=root.parent)
    root.mkdir()
    for index in range(1, 4):
        manifest = new_manifest(config)
        sid = f"00000000-0000-4000-8000-{index:012d}"
        manifest.update(session_id=sid, created_at=f"2026-01-0{index}T00:00:00Z")
        session = root / sid
        session.mkdir()
        if index != 3:
            validate_manifest(manifest)
        (session / "manifest.json").write_text(json.dumps(manifest) if index != 3 else "{", encoding="utf-8")


if __name__ == "__main__":
    root = Path(sys.argv[1])
    populate(root)
    server = DashboardServer(validate_server_config(root, "127.0.0.1", 0, sys.argv[2]))
    print(server.url, flush=True)
    server.serve()
