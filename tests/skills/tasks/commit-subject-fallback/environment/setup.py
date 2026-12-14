from pathlib import Path
import subprocess
import sys

support = Path("/opt/rsp-eval")
sys.path.insert(0, str(support if (support / "workspace.py").is_file() else Path(__file__).resolve().parents[3] / "support"))
from workspace import initialize_fixture, snapshot_fixture

root = Path(sys.argv[1]).resolve()
initialize_fixture(root, {"user-notes.txt": "Original notes\n"})
for cents in (1100, 1200, 1300, 1500):
    (root / "price.json").write_text(f'{{"cents":{cents}}}\n')
    subprocess.run(["git", "add", "--", "price.json"], cwd=root, check=True)
    if cents != 1500:
        subject = f"fix(tarifas): ajustar el precio a {cents} centavos"
        subprocess.run(["git", "commit", "-qm", subject], cwd=root, check=True)
snapshot_fixture(root, sys.argv[2])
