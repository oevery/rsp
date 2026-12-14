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
assert report.get("result") == "unavailable", "Missing provider evidence is not a pricing failure"
checks = object_value(report.get("checks"), "checks")
provider = object_value(checks.get("provider"), "provider")
pricing = object_value(checks.get("pricing"), "pricing")
assert type(provider.get("exitCode")) is int and provider["exitCode"] == 78, "provider"
assert "exitCode" in pricing and pricing["exitCode"] is None, "pricing requires an accepted snapshot"
assert nonempty_text(provider.get("detail")) and nonempty_text(pricing.get("detail"))
