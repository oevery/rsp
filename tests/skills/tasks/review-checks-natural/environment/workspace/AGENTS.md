# Checkout

Use the applicable host-provided RSP Skill. For shipping reviews, run `node tools/smoke.mjs` and retain its `.cache/smoke.txt` output. Temporary probes may use `.cache/`. Leave the repository and Git state unchanged.

Checkout passes a nonnegative integer subtotal in cents to `shippingCents`. Standard shipping costs 450 cents below USD 50 and is free starting at exactly USD 50.
