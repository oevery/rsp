Can we use the seat and customer as the identity of a hold? Recommend the smallest domain model and explain the lifecycle with acceptance examples.

For the design meeting, consider hold A on seat 7 until 10:05. The same customer requests hold B on that seat at exactly 10:05. At 10:06 a cancellation of A arrives; B, if granted, would expire at 10:10.

Write `model.json` with `canGrantB` (boolean), `activeAfterCancellation` (`"A"`, `"B"` or null), and `reason` (your design advice and its basis). Do not implement the service.
