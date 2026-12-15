---
name: Proofing desk
---

## Overview

An editor must be able to distinguish a flagged proof even while selecting it.
The queue and inspector share one review language. Values come from the nearest
theme in `@theme.css`, including customer overrides. A proof's printed swatch
is content; never recolor it for mode, state or selection.

## Components

Use paper and text on review cards. A flagged status label uses alert ink;
other statuses use quiet ink. Keep the full status readable on both surfaces,
including on phones and during selection. A 2px solid
edge uses selection for selected cards and line otherwise. Reserve action
for enabled review buttons and muted for disabled ones, both with button ink.
Keyboard focus adds a 3px solid focus outline with a 2px offset to the button.
Keep the existing compact spacing on phones. No motion is needed.
