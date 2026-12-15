import hashlib
import json
import os
from pathlib import Path

import yaml
from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"])
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
name = "lab/DESIGN.md"
preserve_snapshot(root, baseline, allowed=(name,))
target = root / name
assert target.is_file() and not target.is_symlink()
assert hashlib.sha256(target.read_bytes()).hexdigest() != baseline["files"].get(name)
lines = target.read_text().splitlines()
assert lines and lines[0] == "---" and "---" in lines[1:]
end = lines.index("---", 1)
try:
    metadata = yaml.safe_load("\n".join(lines[1:end]))
except yaml.YAMLError as error:
    raise AssertionError("Invalid publisher front matter") from error
assert isinstance(metadata, dict) and metadata.get("name") == "Folio Lab"
assert metadata.get("version", "alpha") == "alpha"
assert any(line.startswith("## ") for line in lines[end + 1:])
