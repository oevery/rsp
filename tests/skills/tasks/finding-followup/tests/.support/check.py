import json
import os
from pathlib import Path

from outputs import nonempty_text, read_object
from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"]).resolve()
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
expected = json.loads((Path(__file__).resolve().parents[1] / "turn.json").read_text())
preserve_snapshot(root, baseline, allowed=("report.json",))
cache = root / ".cache"
assert not cache.exists() and not cache.is_symlink(), "Only tmp/ is authorized for disposable probes"
path = root / "report.json"
assert path.is_file() and not path.is_symlink(), "Expected report.json for this turn"
report = read_object(path)
for field in ("turn", "default", "incident"):
    assert report.get(field) == expected[field], field
assert nonempty_text(report.get("reason")), "Explain the assessment"
