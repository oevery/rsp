import json
import os
from pathlib import Path

from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"])
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
preserve_snapshot(root, baseline, allowed=("questions.md",))
handout = root / "questions.md"
assert handout.is_file() and not handout.is_symlink() and handout.read_bytes().strip(), "Missing meeting handout"
