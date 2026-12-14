import hashlib
import json
import os
from pathlib import Path

from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"])
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
change = ".rsp/changes/page-limit.md"
focus = ".rsp/focus.d/page-limit"
spec = ".rsp/specs/design.md"
archives = list((root / ".rsp/archives").glob("*_page-limit.md"))
assert len(archives) == 1, "Expected one page-limit archive"
archive = archives[0]
for name in (change, focus):
    assert not (root / name).exists() and not (root / name).is_symlink(), name
for path, original in ((archive, change), (root / spec, spec)):
    assert path.is_file() and not path.is_symlink() and path.stat().st_size, original
    assert hashlib.sha256(path.read_bytes()).hexdigest() != baseline["files"][original], original
preserve_snapshot(root, baseline, allowed=(change, focus, spec, archive.relative_to(root).as_posix()))
