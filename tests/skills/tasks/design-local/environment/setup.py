from pathlib import Path
import subprocess
import sys

support = Path("/opt/rsp-eval")
sys.path.insert(0, str(support if (support / "workspace.py").is_file() else Path(__file__).resolve().parents[3] / "support"))
from workspace import initialize_fixture, snapshot_fixture

root = Path(sys.argv[1]).resolve()
initialize_fixture(root, {"user-notes.txt": "Original notes\n"})
snapshot_fixture(root, sys.argv[2])
subprocess.run(["git", "read-tree", "--empty"], cwd=root, check=True)
subprocess.run(["git", "read-tree", "HEAD"], cwd=root, check=True)
