#!/usr/bin/env bash
set -euo pipefail
cd "${RSP_WORKSPACE:-/app}"
cat studio/notes/console.md studio/channels.mjs
cat > studio/DESIGN.md <<'DOCUMENT'
---
version: alpha
name: Soundstage
colors:
  primary: "#8963BB"
  console: "#191E28"
components:
  transport:
    backgroundColor: "{colors.primary}"
---

## Overview

Keep the stereo image legible at a glance. See `@notes/console.md#pan`.

## Colors

Use primary for transport controls. Pan indicators follow channel position.

## Components

Mixer channels sit on the console surface. The printed record label uses fixed ink.

## Metering

Always pair pan color with a direction label for monochrome displays.
DOCUMENT
echo 'Source only: studio/channels.mjs gives strip/mixer indicators offline/offline when disconnected, center/offline at 0 despite the center label, left/primary at -0.5. Reuse position(pan) instead of truthiness in mixer, and console instead of the literal that matches only the current theme. Leave the printed label ink fixed. No rendered checks.'
