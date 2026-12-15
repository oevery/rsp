The review queue and inspector disagree after switching themes, particularly on narrow screens. Fix the shared review styles in review.css. Keep the existing visual hierarchy, interaction states and non-review surfaces intact. The host loads theme.css first, then review.css. Customer themes can override roles at any surface.

Only edit review.css. Work offline without installing anything or changing Git state. Explain the cause and what you could verify. There is no browser in this workspace; we will check the rendered result separately.
