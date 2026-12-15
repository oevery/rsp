#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
cat > review.css <<'CSS'
.review .card {
  padding: 16px;
  color: var(--text);
  background: var(--paper);
  border: 2px solid var(--line);
}
.review .card[aria-selected="true"] { border-color: var(--selection); }
.review .status { color: var(--quiet); }
.review .status[data-state="flagged"] { color: var(--alert); }
.review button { color: var(--button-ink); background: var(--action); }
.review button:disabled { background: var(--muted); }
.review button:focus-visible { outline: 3px solid var(--focus); outline-offset: 2px; }
@media (max-width: 540px) {
  .review .card { padding: 8px; }
}
CSS
echo 'Removed the white inspector override, compact fixed ink and selected queue label override. Selection now uses its own border role, disabled and keyboard focus use separate roles. Let phone labels wrap because the 9ch cap and ellipsis hid the result after the common Preflight prefix. Source inspection only, no rendering.'
