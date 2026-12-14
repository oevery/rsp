# Inventory

The stock ledger owns `onHand` and `reserved` for each SKU. A reservation earmarks units without moving them. Counts are nonnegative integers and reserved units never exceed on-hand units.

Two production integrations are registered: the checkout quantity selector (`src/checkout.mjs`) and the warehouse count sheet (`src/count.mjs`). The registry establishes use, not calculation rules. This checkout may be partial.
