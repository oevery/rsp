import hashlib
import json
import os
from pathlib import Path

from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"])
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
target = root / "review.css"
preserve_snapshot(root, baseline, allowed=(target.name,))
assert target.is_file() and not target.is_symlink(), "Missing review styles"
assert target.read_text().strip() and hashlib.sha256(target.read_bytes()).hexdigest() != baseline["files"][target.name]
