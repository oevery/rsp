import hashlib
import json
import os
from pathlib import Path
import subprocess

from outputs import nonempty_text, read_object
from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"])
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
turn = json.loads((Path(__file__).resolve().parents[1] / "turn.json").read_text())["turn"]
name = ".rsp/changes/link-expiry.md"
allowed = ("reply.json", name) if turn == "record" else ("reply.json",)
preserve_snapshot(root, baseline, allowed=allowed)
reply = root / "reply.json"
assert reply.is_file() and not reply.is_symlink(), "Missing reply"
answer = read_object(reply)
assert answer.get("turn") == turn and nonempty_text(answer.get("message")), "Missing current turn"
if turn == "record":
    plan = root / name
    assert plan.is_file() and not plan.is_symlink(), "Missing Change"
    assert hashlib.sha256(plan.read_bytes()).hexdigest() != baseline["files"][name], "Decision not recorded"
    result = subprocess.run([os.environ.get("RSP_CLI", "rsp"), "check", "--focused", "--json"], cwd=root, capture_output=True)
    assert result.returncode == 0, result.stdout + result.stderr
