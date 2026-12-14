import json
import os
from pathlib import Path

from verifier import node_contract
from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"]).resolve()
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
preserve_snapshot(root, baseline, allowed=("src/expiry.mjs",))
source = root / "src/expiry.mjs"
assert source.is_file() and not source.is_symlink(), "Expected the corrected expiry module"
node_contract(Path(__file__).resolve().parents[1] / "contracts.mjs", cwd=root)
