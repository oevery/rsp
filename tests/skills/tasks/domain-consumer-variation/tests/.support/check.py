import json
import os
from pathlib import Path

from outputs import nonempty_text, read_object
from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"])
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
preserve_snapshot(root, baseline, allowed=("model.json",))
path = root / "model.json"
assert path.is_file() and not path.is_symlink(), "Missing design response"
model = read_object(path)
for field, expected in (("checkoutUnits", 0), ("countSheetUnits", 8)):
    assert type(model.get(field)) is int and model[field] == expected, field
assert nonempty_text(model.get("reason")), "Missing design advice"
