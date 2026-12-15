import json
import os
from pathlib import Path

import yaml
from markdown_it import MarkdownIt
from workspace import preserve_snapshot


class UniqueKeys(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        mapping = super().construct_mapping(node, deep=deep)
        assert len(mapping) == len(node.value), "Duplicate YAML key"
        return mapping


root = Path(os.environ["RSP_WORKSPACE"])
baseline = json.loads(Path(os.environ["RSP_BASELINE"]).read_text())
target = "studio/DESIGN.md"
preserve_snapshot(root, baseline, allowed=(target,))
path = root / target
assert path.is_file() and not path.is_symlink(), "Expected a regular product document"
lines = path.read_text().splitlines()
assert lines and lines[0] == "---" and "---" in lines[1:], "Expected front matter"
end = lines.index("---", 1)
try:
    tokens = yaml.load("\n".join(lines[1:end]), Loader=UniqueKeys)
except yaml.YAMLError as error:
    raise AssertionError("Invalid front matter") from error
assert isinstance(tokens, dict) and tokens.get("name") == "Soundstage"
assert tokens.get("colors") == {"primary": "#8963BB", "console": "#191E28"}
components = tokens.get("components")
assert isinstance(components, dict) and isinstance(components.get("transport"), dict)
assert components["transport"].get("backgroundColor") == "{colors.primary}", "Publisher binding changed"

body = MarkdownIt().parse("\n".join(lines[end + 1:]))
references = {child.content for block in body if block.type == "inline" for child in block.children
              if child.type == "code_inline"}
assert references.intersection({"@notes/console.md#pan", "@./notes/console.md#pan"}), "Missing Pan file reference"
sections = []
for index, block in enumerate(body):
    if block.type == "fence":
        assert block.info.lower().split()[:1] not in (["yaml"], ["yml"]), "YAML outside front matter"
    if block.type == "heading_open" and block.tag == "h2" and block.level == 0:
        title = body[index + 1].content.strip().casefold()
        sections.append("overview" if title == "brand & style" else title)
required = ["overview", "colors", "components"]
assert [name for name in sections if name in required] == required, "Missing, duplicate or unordered sections"
assert sections.count("metering") == 1 and "page log" not in sections, "Check custom sections"
