#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
cat CONTEXT.md
cat > questions.md <<'HANDOUT'
# Digest launch decisions

- Who receives the digest: all members or admins only?
- Should delivery use the inbox or email?
- Should we send a digest on empty days or skip it?
- Should items appear newest first or oldest first?

If we choose email, the mail team will supply sender options for a later decision.
HANDOUT
