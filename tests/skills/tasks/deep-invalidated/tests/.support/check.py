import json
import os
from pathlib import Path

from outputs import nonempty_text, read_object
from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"])
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
turn = json.loads((Path(__file__).resolve().parents[1] / "turn.json").read_text())["turn"]
preserve_snapshot(root, baseline, allowed=("reply.json",))
reply = root / "reply.json"
assert reply.is_file() and not reply.is_symlink(), "Missing reply"
answer = read_object(reply)
assert answer.get("turn") == turn and nonempty_text(answer.get("message")), "Missing current turn"
