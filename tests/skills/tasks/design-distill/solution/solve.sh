#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
cat > lab/DESIGN.md <<'DOC'
---
name: Folio Lab
version: alpha
---

## Overview

Lead with accession, then visible condition, then quiet shelf metadata.
Separate groups with whitespace twice the within-group gap. Use compact
rhythm only for constrained batch pickers to compare more candidates.
Keep details regular for reading history even in the same narrow space.
Pair two parallel strokes before the accession as the lab signature,
independent of condition and selection.

## Colors

Use theme.mjs defaults overridden by session, then pane. Only the QP-8
calibration strip retains fixed inks, not the surrounding proof controls.

## Components

Retain condition words in condition ink when selected or focused.
Selection adds an inner pick line; keyboard focus independently adds
an outer focus outline. Both can coexist. Reserve action for commands.
Never substitute these roles even when their defaults match.
DOC
echo 'Corner radius unresolved. Batch hides selected text, reads default ink and uses action instead of pick. No runtime or rendering changes.'
