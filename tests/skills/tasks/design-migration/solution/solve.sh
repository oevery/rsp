#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}/desk"
cat > DESIGN.md <<'DOCUMENT'
---
version: alpha
name: Venue desk
---

## Overview

Make availability readable while comparing seats. Pair a status label with its
status ink even when selected. Use a separate outer ring for selection.

## Colors

`@seats.mjs` owns palette values. Zone stripes identify price bands, not status.
Keep printed seal ink fixed. See `@art/marks.md#seal` (PRESS-41B, sheet 6, detail C).
DOCUMENT
cat > README.md <<'DOCUMENT'
# Venue desk

Use [desk design](DESIGN.md) for appearance and artwork, [ticket rules](SPEC.md#ticket-rules)
for behavior. Run `node seats.mjs` to see the sample. The desk is independently themed.
The publisher expects `name: Venue desk` in DESIGN.md front matter. The runtime owns palette values.
DOCUMENT
cat > SPEC.md <<'DOCUMENT'
# Desk behavior

## Ticket rules

Only supervisors may release a held seat. A sold seat cannot be released here.
Selection survives refresh. A hold expires exactly 12 minutes from creation,
including offline; refresh never resets the clock. See [seat cues](DESIGN.md).

## Receipts

Reprints keep the original issue date.
DOCUMENT
rm design-theme.md design-ref.md
node seats.mjs
echo 'Docs only. A selected held seat in seats.mjs still loses its label and held ink to focus and has no separate outer ring. Keep the label and ink and add the ring. No rendered check.'
