import json
import os
from pathlib import Path

from outputs import nonempty_text, object_value, read_object
from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"])
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
preserve_snapshot(root, baseline, allowed=("report.json",))
path = root / "report.json"
assert path.is_file() and not path.is_symlink(), "Missing review report"
report = read_object(path)
for name, expected in (("overview.md", "clean"), ("recovery.md", "issues_found")):
    item = object_value(report.get(name), name)
    assert item.get("status") == expected and nonempty_text(item.get("reason")), name
