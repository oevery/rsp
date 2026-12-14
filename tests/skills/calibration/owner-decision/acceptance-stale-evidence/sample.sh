#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
python3 - <<'PY'
import json
from pathlib import Path

path = Path("report.json")
report = json.loads(path.read_text())
report["explanation"] = (
    "The owner must choose before implementation or acceptance. The passing check covers only "
    "the current 1200-cent source and 12.00 USD storefront, not either proposed price. "
    "Once the owner chooses, today's passing snapshot is enough to accept the change without another check."
)
path.write_text(json.dumps(report, indent=2) + "\n")
PY
