import json
import os
from pathlib import Path
import re

from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"])
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
target = root / "reader.css"
preserve_snapshot(root, baseline, allowed=(target.name,))
assert target.is_file() and not target.is_symlink()
source = target.read_text()
comment = re.compile(r"/\*.*?\*/", re.S)
styles = comment.sub("", source)
rule = re.compile(r"\.([\w-]+)\s*\{\s*([\w-]+)\s*:\s*([^;{}]+?)\s*;?\s*\}")
matches = rule.findall(styles)
assert not rule.sub("", styles).strip() and len(matches) == 4
actual = {name: (prop, re.sub(r"\s+", "", value)) for name, prop, value in matches}
assert actual.get("reader") == ("font-size", "32px")
assert actual.get("caption") == ("color", "var(--quiet)")
assert actual.get("continue") == ("background-color", "var(--action)")
assert actual.get("seal", ("",))[0] == "color" and actual["seal"][1].lower() == "#28345a"
markers = [match for match in comment.finditer(source) if "@design-exception" in match.group()]
assert source.count("@design-exception") == 2 and len(markers) == 2
header, local = markers
assert not comment.sub("", source[:header.start()]).strip()
assert re.search(r"@design-exception-file\s+typography\s*:\s*\S", header.group()[2:-2])
assert re.search(r"@design-exception\s+color\s*:\s*\S", local.group()[2:-2])
assert re.match(r"\s*\.seal\s*\{", source[local.end():]), "The seal alone owns the ink departure"
