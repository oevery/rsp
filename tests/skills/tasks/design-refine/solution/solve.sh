#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
python - <<'PY'
import json
from pathlib import Path

path = Path("ledger.json")
ledger = json.loads(path.read_text())
ledger["count"].update(align="end", digits="tabular")
path.write_text(json.dumps(ledger, indent=2) + "\n")
assert json.loads(path.read_text())["count"] == {"ink": "body", "align": "end", "digits": "tabular"}
PY
echo 'End alignment anchors units; equal digit widths keep other places aligned as values change. Kept compact ruled rows, lane marks, ink hierarchy and identifier formatting. Checked the saved counts configuration, not rendered pixels.'
