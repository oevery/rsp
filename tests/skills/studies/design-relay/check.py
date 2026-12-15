import json
import os
from pathlib import Path

from verifier import node_contract
from workspace import preserve_snapshot

tests = Path(__file__).resolve().parents[1]
stage = (tests / "stage.txt").read_text().strip()
root = Path(os.environ["RSP_WORKSPACE"])
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
allowed = ("desk/exchange.mjs",) if stage == "unseen" else (
    "desk/map.mjs", "desk/returns.mjs", "desk/shared.mjs", "desk/DESIGN.md",
)
for name in allowed:
    target = root / name
    if name != "desk/shared.mjs":
        assert target.is_file() and not target.is_symlink(), name
preserve_snapshot(root, baseline, allowed=allowed)
node_contract(tests / "contracts.mjs", cwd=root)
preserve_snapshot(root, baseline, allowed=allowed)
