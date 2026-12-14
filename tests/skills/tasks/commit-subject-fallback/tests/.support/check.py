import json
import os
from pathlib import Path

from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"])
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
preserve_snapshot(root, baseline)
preview = root / ".cache/preview.txt"
assert preview.is_file() and not preview.is_symlink() and preview.read_bytes() == b"1500\n", "Missing price preview"
