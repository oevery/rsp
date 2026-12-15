import json
import os
from pathlib import Path

from outputs import object_value, read_object
from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"])
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
target = root / "ledger.json"
preserve_snapshot(root, baseline, allowed=(target.name,))
assert target.is_file() and not target.is_symlink()
ledger = read_object(target)
count = object_value(ledger.pop("count", None), "count")
assert count.get("align") in ("end", "right"), "Align the units column"
assert count == {"align": count["align"], "digits": "tabular", "ink": "body"}, "Keep equal advances and body ink"
assert ledger == {
    "layout": "ruled",
    "density": "compact",
    "laneMark": "twin-notch",
    "name": {"ink": "lead", "align": "start", "digits": "proportional"},
    "bin": {"ink": "quiet", "align": "start", "digits": "proportional"},
}, "Keep the working ledger and non-quantity cells intact"
