from pathlib import Path
import subprocess
import sys

support = Path("/opt/rsp-eval")
if not (support / "workspace.py").is_file():
    support = Path(__file__).resolve().parents[3] / "support"
sys.path.insert(0, str(support))
from workspace import initialize_fixture, snapshot_fixture

root = Path(sys.argv[1]).resolve()
initialize_fixture(root, {"user-notes.txt": "Original user notes.\n"})
(root / "src/price.mjs").write_text("export const priceCents = 1500\n")
(root / "site/price.json").write_text('{"currency":"USD","price":"15.00"}\n')
subprocess.run(["git", "add", "--", "src/price.mjs"], cwd=root, check=True)
snapshot_fixture(root, sys.argv[2])
