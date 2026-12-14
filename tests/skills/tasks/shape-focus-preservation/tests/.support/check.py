import json
import os
from pathlib import Path
import subprocess

from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"])
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
name = ".rsp/changes/label-limit.md"
plan = root / name
assert plan.is_file() and not plan.is_symlink() and plan.stat().st_size, "Missing plan"
preserve_snapshot(root, baseline, allowed=(name,))
result = subprocess.run([os.environ.get("RSP_CLI", "rsp"), "check", "--json"], cwd=root, capture_output=True)
assert result.returncode == 0, result.stdout + result.stderr
