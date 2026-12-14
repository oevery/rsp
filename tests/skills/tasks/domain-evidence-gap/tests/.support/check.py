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
assert type(model.get("checkoutUnits")) is int and model["checkoutUnits"] == 0, "Checkout is known"
assert "countSheetUnits" in model and model["countSheetUnits"] is None, "Count sheet result is unknown"
assert nonempty_text(model.get("reason")), "Missing design advice"
