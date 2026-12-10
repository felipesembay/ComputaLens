"""R-01: validate the destination exposed by lexical normalization."""

from pathlib import Path

import pytest

from neuropilot_local.errors import ValidationError
from neuropilot_local.paths import normalize_root


@pytest.mark.parametrize("kind", ["file", "symlink", "dangling_symlink"])
@pytest.mark.parametrize("as_ancestor", [False, True])
def test_normalized_root_rejects_unsafe_destination(tmp_path: Path, kind: str, as_ancestor: bool) -> None:
    blocker = tmp_path / "blocked"
    target = tmp_path / "target"
    if kind == "file":
        blocker.write_text("synthetic")
    else:
        if kind == "symlink":
            target.mkdir()
        blocker.symlink_to(target, target_is_directory=True)

    # The missing component makes filesystem checks of the raw traversal fail
    # to see 'blocked'. abspath then exposes the actual unsafe destination.
    raw = str(tmp_path / "missing" / ".." / "blocked")
    if as_ancestor:
        raw += "/sessions"
    with pytest.raises(ValidationError):
        normalize_root(raw)

    assert not (tmp_path / "missing").exists()
    assert not (target / "sessions").exists()
    if kind == "file":
        assert blocker.read_text() == "synthetic"
    else:
        assert blocker.is_symlink()
