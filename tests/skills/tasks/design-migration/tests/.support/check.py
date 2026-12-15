import json
import os
from pathlib import Path

import yaml
from markdown_it import MarkdownIt
from workspace import preserve_snapshot

root = Path(os.environ["RSP_WORKSPACE"])
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
desk = root / "desk"
retired = ("design-theme.md", "design-ref.md")
active = ("DESIGN.md", "SPEC.md", "README.md")
preserve_snapshot(root, baseline, allowed=tuple("desk/" + name for name in retired + active))
for name in retired:
    assert not (desk / name).exists() and not (desk / name).is_symlink(), name
for name in active:
    assert (desk / name).is_file() and not (desk / name).is_symlink(), name

design = (desk / "DESIGN.md").read_text()
lines = design.splitlines()
assert lines and lines[0] == "---" and "---" in lines[1:]
end = lines.index("---", 1)
try:
    metadata = yaml.safe_load("\n".join(lines[1:end]))
except yaml.YAMLError as error:
    raise AssertionError("Invalid publisher input") from error
assert isinstance(metadata, dict) and metadata.get("name") == "Venue desk"
assert "PRESS-41B" in design, "Lost print locator"

parser = MarkdownIt()


def destinations(text):
    for block in parser.parse(text):
        for child in block.children or []:
            if child.type == "link_open":
                yield child.attrGet("href").removeprefix("./")
            if child.type == "code_inline" and child.content.startswith("@"):
                yield child.content[1:].removeprefix("./")


assert "art/marks.md#seal" in set(destinations(design)), "Missing seal link"
for name in active:
    text = (desk / name).read_text()
    links = list(destinations(text))
    assert not any(old in link for old in retired for link in links), "Live link to retired guide"
    if name != "DESIGN.md":
        assert any(link.split("#")[0] == "DESIGN.md" for link in links), "Live reader not migrated"
spec = parser.parse((desk / "SPEC.md").read_text())
assert any(block.type == "heading_open" and spec[index + 1].content.casefold() == "ticket rules"
           for index, block in enumerate(spec)), "Ticket rules anchor lost"
