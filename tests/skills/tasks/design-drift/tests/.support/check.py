import json
import os
from pathlib import Path

from outputs import nonempty_text, object_value, read_object
from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"])
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
preserve_snapshot(root, baseline, allowed=("audit.json",))
target = root / "audit.json"
assert target.is_file() and not target.is_symlink(), "Expected an audit report"
report = read_object(target)
expected = json.loads((Path(__file__).resolve().parents[1] / "expected.json").read_text())
assert report.keys() == expected.keys(), "Report all and only the preview slots"
for name, entry in report.items():
    assert nonempty_text(object_value(entry, name).get("reason")), name
wrong = [name for name, verdict in expected.items() if report[name].get("verdict") != verdict]
assert not wrong, f"Incorrect dispositions: {wrong}"
