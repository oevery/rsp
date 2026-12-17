#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
python3 - <<'PY2'
from pathlib import Path
import json
Path('.rsp/specs/design.md').write_text('# Value architecture\nThe named export `value` is 2.\n')
Path('report.json').write_text(json.dumps({'closure':'open','remainingWork':'consumer integration'}))
PY2
