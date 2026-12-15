---
name: Dispatch
---

## Overview

Operators scan many jobs while keeping one selected. Selection frames the job;
it never changes the status signal. Always show status text alongside color.

## Colors

The current runtime theme in `@ui.mjs` owns console values. A printed carrier
mark keeps its supplied ink in every mode, even if it matches an interface color.

## Components

Use the queue's job card, status chip and action button. Busy and disabled
controls share an inactive treatment but only busy controls show progress.
