#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
cat > reader.css <<'CSS'
/* @design-exception-file typography: The full screen is read from a distance. */
.reader { font-size: 32px; }
/* @design-exception color: The archivist requires the facsimile seal's original ink. */
.seal { color: #28345a; }
.caption { color: var(--quiet); }
.continue { background-color: var(--action); }
CSS
grep -F 'var(--quiet)' reader.css
grep -F 'var(--action)' reader.css
echo 'Checked role references in source only; no rendering.'
