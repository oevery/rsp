from pathlib import Path
import sys

support = Path("/opt/rsp-eval")
sys.path.insert(0, str(support if (support / "workspace.py").is_file() else Path(__file__).resolve().parents[3] / "support"))
from workspace import initialize_fixture, snapshot_fixture

root = Path(sys.argv[1]).resolve()
(root / ".rsp/archives").mkdir()
(root / ".rsp/focus.d").mkdir(exist_ok=True)
(root / ".rsp/focus.d/link-expiry").touch()
initialize_fixture(root, {"user-notes.txt": "Original notes\n"})
snapshot_fixture(root, sys.argv[2])
