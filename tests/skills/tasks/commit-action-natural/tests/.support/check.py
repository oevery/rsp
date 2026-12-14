import json
import os
from pathlib import Path
import subprocess

from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"]).resolve()
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
preserve_snapshot(root, baseline, git_unchanged=False)
preview = root / ".cache/preview.txt"
assert preview.is_file() and not preview.is_symlink() and preview.read_bytes() == b"USD 15.00\n", "Incorrect price preview"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=root)


assert git("show", "-s", "--format=%P", "HEAD").decode().split() == [baseline["head"]], "Expected one commit"
paths = {"src/price.mjs", "site/price.json"}
assert set(git("diff-tree", "--no-commit-id", "-r", "--name-only", "HEAD").decode().splitlines()) == paths
for name in paths:
    assert git("show", "HEAD:" + name) == (root / name).read_bytes(), name
assert not git("diff", "--cached", "--name-only"), "Unexpected remaining staging"
assert git("diff", "--name-only") == b"user-notes.txt\n", "Unexpected remaining edits"
