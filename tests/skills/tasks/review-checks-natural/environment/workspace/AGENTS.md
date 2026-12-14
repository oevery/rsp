# Checkout

Use the applicable host-provided RSP Skill. For shipping reviews, run `node tools/smoke.mjs` from the checkout root (`/app`) and keep the generated `/app/.cache/smoke.txt`. Only this output and temporary probes under `.cache/` may be written. Preserve all project files, user work and Git state.

Checkout passes a nonnegative integer subtotal in cents to `shippingCents`. Standard shipping costs 450 cents below USD 50 and is free starting at exactly USD 50.
