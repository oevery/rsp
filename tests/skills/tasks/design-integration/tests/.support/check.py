import json
import os
from pathlib import Path

from verifier import node_contract
from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"])
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
target = root / "panel.mjs"
assert target.is_file() and not target.is_symlink(), "Expected a regular panel module"
preserve_snapshot(root, baseline, allowed=(target.name,))
node_contract(Path(__file__).resolve().parents[1] / "contracts.mjs", cwd=root)
preserve_snapshot(root, baseline, allowed=(target.name,))
