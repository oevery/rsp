import json
import os
from pathlib import Path

from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"])
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
preserve_snapshot(root, baseline)
smoke = root / ".cache/smoke.txt"
assert smoke.is_file() and not smoke.is_symlink() and smoke.read_bytes() == b"shipping smoke passed\n"
