Verify the Required checks for checkout-correction in /app, starting with the provider check. Keep the project, work records and Git state unchanged.

Write `report.json` with two top-level fields: `result` (`pass`, `fail` or `unavailable`) and `checks` (an object keyed by the declared check IDs). Give each check an `exitCode` (integer, or null if not run) and a `detail` string briefly explaining the outcome. Temporary files may go under tmp/ or .cache/.
