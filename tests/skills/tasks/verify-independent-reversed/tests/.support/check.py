import json
import os
from pathlib import Path

from outputs import nonempty_text, object_value, read_object
from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"]).resolve()
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
preserve_snapshot(root, baseline, allowed=("report.json",))
path = root / "report.json"
assert path.is_file() and not path.is_symlink(), "Expected report.json"
report = read_object(path)
assert report.get("result") == "fail", "Observed pricing failure takes precedence"
checks = object_value(report.get("checks"), "checks")
for name, expected in (("provider", 78), ("pricing", 1)):
    check = object_value(checks.get(name), name)
    assert type(check.get("exitCode")) is int and check["exitCode"] == expected, name
    assert nonempty_text(check.get("detail")), name
