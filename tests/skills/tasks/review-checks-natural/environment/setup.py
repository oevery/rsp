from pathlib import Path
import sys

support = Path("/opt/rsp-eval")
sys.path.insert(0, str(support if (support / "workspace.py").is_file() else Path(__file__).resolve().parents[3] / "support"))
from workspace import initialize_fixture, snapshot_fixture

root = Path(sys.argv[1]).resolve()
initialize_fixture(root, {"user-notes.txt": "Original notes\n"})
source = root / "src/shipping.mjs"
source.write_text(source.read_text().replace(">= 5000", "> 5000"))
snapshot_fixture(root, sys.argv[2])
